"""Operator-run #34 check with a live local stopwatch and the real Windows picker."""
import ctypes
from pathlib import Path
import sys
import time
import zlib

import psutil
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import QApplication, QLabel, QProgressBar, QVBoxLayout, QWidget

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import AssistantMainWindow
from perception.frames import FrameReader, SLOT
from runtime.ipc import MAP_BYTES, SLOTS, STRIDE

PRESSURE_SECONDS = 60


class MovingClock(QWidget):
    """A separate, nonprivate window. Its only input is the local monotonic clock."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Moving clock")
        self.resize(610, 330)
        self.setMinimumSize(380, 220)
        self.setStyleSheet("""
            QWidget { background: #102723; color: #effffb; font: 13pt 'Segoe UI'; }
            QProgressBar { border: none; background: #24433f; height: 14px; }
            QProgressBar::chunk { background: #6ce8bd; }
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 28)
        layout.addWidget(QLabel("LOCAL STOPWATCH"))
        self.value = QLabel()
        self.value.setStyleSheet("font: bold 34pt 'Consolas'")
        self.value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value, 1)
        self.bar = QProgressBar()
        self.bar.setRange(0, 2000)
        self.bar.setTextVisible(False)
        layout.addWidget(self.bar)
        self.started = time.monotonic_ns()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(25)
        self.refresh()

    def refresh(self):
        ms = (time.monotonic_ns() - self.started) // 1_000_000
        self.value.setText(f"{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}")
        self.bar.setValue(ms % 2000)


def memory(process):
    info = process.memory_info()
    return f"{info.rss / 2**20:.1f}/{info.private / 2**20:.1f}"


class PressureReader(FrameReader):
    """Keep the normal acquisition path and deliberately occupy one leased slot."""

    def __init__(self, channel, maximum_age_ms):
        super().__init__(channel, maximum_age_ms)
        self.start = None
        self.held = self.accepted = self.skips = self.last = self.peak_slots = 0
        self.long_hold = False
        self.used = set()
        self.generation = self.size = None
        self.max_age_ms = 0.0
        self.recovered = False
        self.next_report = 0
        self.ui = psutil.Process()
        self.helper = psutil.Process(channel.process.pid)

    def _copy_pixels(self, address, size):
        data = super()._copy_pixels(address, size)
        now = time.monotonic()
        if self.start is None:
            self.start = now
        elapsed = now - self.start
        if elapsed < PRESSURE_SECONDS:
            index = (address - self.channel.address - 128) // STRIDE
            if not 0 <= index < SLOTS:
                raise RuntimeError("Unexpected capture slot address")
            before = ctypes.string_at(address - 64, SLOT.size)
            # This wait is in the reader thread only. Stop releases it immediately.
            long_hold = elapsed >= 22 and not self.long_hold
            delay = 0.300 if long_hold else 0.120
            if not self.channel.cancel.requested.wait(delay):
                shared = (ctypes.c_ubyte * size).from_address(address)
                if (ctypes.string_at(address - 64, SLOT.size) != before
                        or zlib.crc32(shared) != zlib.crc32(data)):
                    raise RuntimeError("Slot metadata or pixels changed under lease")
                self.used.add(index)
                self.held += 1
                self.long_hold |= long_hold
        return data

    def latest(self):
        previous = self.last_timestamp
        already_held = self.long_hold
        stale = self.stale
        frame = super().latest()
        if self.long_hold and not already_held:
            if frame is not None or self.stale != stale + 1:
                raise RuntimeError("Over-age copy was not rejected at completion")
            print("300 ms hold rejected after copy", flush=True)
        self.peak_slots = max(self.peak_slots, self.occupied)
        if frame is not None:
            size = (frame.width, frame.height)
            if frame.number <= self.last or frame.source_ns <= previous:
                raise RuntimeError("Sequence or source time did not advance")
            if self.generation == frame.generation and self.size != size:
                raise RuntimeError("Dimensions changed without a new generation")
            if self.generation != frame.generation:
                if self.generation is not None and frame.generation < self.generation:
                    raise RuntimeError("Generation regressed")
                self.generation, self.size = frame.generation, size
                print(f"Generation {self.generation} size {size}", flush=True)
            if self.last:
                self.skips += frame.number - self.last - 1
            self.last = frame.number
            self.accepted += 1
            age_ms = (time.perf_counter_ns() - frame.source_ns) / 1_000_000
            self.max_age_ms = max(self.max_age_ms, age_ms)
            if not self.recovered and time.monotonic() - self.start >= PRESSURE_SECONDS:
                # The last slow copy may have straddled the boundary.
                if self.held and age_ms < 120:
                    print(f"Fresh frame after slowdown, age={age_ms:.1f} ms", flush=True)
                    self.recovered = True
        if self.start is not None:
            elapsed = time.monotonic() - self.start
            if elapsed >= self.next_report:
                self.next_report += 10
                try:
                    usage = f"UI {memory(self.ui)} helper {memory(self.helper)} MiB RSS/private"
                except (psutil.NoSuchProcess, psutil.AccessDenied) as exc:
                    usage = f"Memory observation unavailable: {exc}"
                print(f"{elapsed:.1f}s held={self.held} slots={len(self.used)}/{SLOTS} "
                      f"peak populated={self.peak_slots} accepted={self.accepted} "
                      f"number={self.last} source_ns={self.last_timestamp} "
                      f"gaps={self.skips} stale={self.stale} max age={self.max_age_ms:.1f} ms "
                      f"{usage}", flush=True)
        return frame


class PressureWindow(AssistantMainWindow):
    def __init__(self):
        super().__init__()
        self.clock = MovingClock()
        area = self.screen().availableGeometry()
        if area.width() >= 1350 and area.height() >= 720:
            self.setGeometry(area.x() + 12, area.y() + 48, 890, 650)
            self.clock.setGeometry(area.x() + 930, area.y() + 70, 390, 260)
        self.clock.show()
        self.resize_clock = QTimer(self)
        self.resize_clock.setSingleShot(True)
        self.resize_clock.timeout.connect(self.change_clock_size)
        self.windowTitleChanged.connect(self.state_changed)

    def change_clock_size(self):
        if self.status.text() != "Observing" or not self.clock.isVisible():
            return
        if self.enlarged:
            self.clock.resize(self.initial_size)
        else:
            self.clock.resize(self.initial_size.width() + 80, self.initial_size.height() + 90)
            self.enlarged = True
            self.resize_clock.start(20_000)

    def state_changed(self, _title):
        state = self.status.text()
        if state == "Starting":
            # The preview announces Starting before launching the real worker.
            self.session.reader_type = PressureReader
            self.counts = None
        if state == "Observing":
            self.initial_size = self.clock.size()
            self.enlarged = False
            self.resize_clock.start(12_000)
        else:
            self.resize_clock.stop()
        print(state, flush=True)

    def _consume(self, data):
        self.counts = data.status.published, data.status.dropped
        super()._consume(data)

    def _finish(self, message, error):
        session = self.session
        if self.counts is not None:
            print(f"Last native status published={self.counts[0]} dropped={self.counts[1]}", flush=True)
        print(f"Presented={self.preview.timeline.presented}", flush=True)
        super()._finish(message, error)
        print(f"Result={self.detail.text()} preview empty={self.preview.frame is None}", flush=True)
        if session is not None:
            QTimer.singleShot(250, lambda: print("Cleanup confirmed", session.cleanup_confirmed, flush=True))

    def closeEvent(self, event):
        super().closeEvent(event)
        if event.isAccepted():
            self.clock.close()


def main():
    print(f"Mapping {MAP_BYTES} bytes. Choose only Moving clock. The clock resizes itself.", flush=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = PressureWindow()
    app.aboutToQuit.connect(window.stop)
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
