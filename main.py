"""Read-only Windows capture shell. No legacy imports, devices or cloud startup."""
from __future__ import annotations

import logging
import sys
import time

if sys.platform != "win32" or sys.maxsize <= 2**32:
    raise SystemExit("Windows x64 and a 64-bit Python interpreter are required.")

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QPushButton, QVBoxLayout, QWidget,
)

from desktop_ui.preview import (
    DETAIL_CAPTURE_ACTIVE,
    HINT_PICKER_OPEN,
    HINT_WAITING_DIMENSIONS,
    HINT_WAITING_FIRST_FRAME,
    Preview,
    observing_detail_text,
)
from desktop_ui.watchdog import USER_SELECTION_WAIT_MS, UiWatchdog
from providers.catalog import ModelCatalog
from runtime.ipc import Phase
from runtime.metrics import Timelines
from runtime.session import SessionController, Snapshot
from runtime.settings import Settings


def label(text: str, name: str = "") -> QLabel:
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setObjectName(name)
    return widget


def measured(value: float | None, unit: str = "") -> str:
    return "—" if value is None else f"{value:.1f}{unit}"


class AssistantMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = Settings()
        self.session: SessionController | None = None
        self._retired: SessionController | None = None
        self.snapshot: Snapshot | None = None
        self.switching = self.closing = self.stopping = False
        self.last_status_ns = 0
        self.last_metrics = 0
        self.last_preview_ns = 0
        self.local_failure = ""
        self.setMinimumSize(850, 630)
        self.resize(1120, 760)
        self._setup_ui()
        self.watchdog = UiWatchdog(self, self._expire)
        self.poll = QTimer(self)
        self.poll.setInterval(self.settings.refresh_ms)
        self.poll.setTimerType(Qt.TimerType.PreciseTimer)
        self.poll.timeout.connect(self._tick)
        self._state("Idle")

    def _setup_ui(self) -> None:
        shell = QWidget()
        self.setCentralWidget(shell)
        stack = QVBoxLayout(shell)
        stack.setContentsMargins(24, 20, 24, 18)
        stack.setSpacing(14)
        top = QHBoxLayout()
        top.addWidget(label("Screen observation", "heading"))
        top.addStretch()
        self.status = label("", "badge")
        top.addWidget(self.status)
        stack.addLayout(top)
        stack.addWidget(label("Local preview   /   Read only   /   Microphone off   /   No cloud sharing", "meta"))
        body = QHBoxLayout()
        body.setSpacing(18)
        self.preview = Preview()
        body.addWidget(self.preview, 1)
        side = QFrame()
        side.setObjectName("panel")
        grid = QGridLayout(side)
        grid.setContentsMargins(16, 12, 16, 12)
        grid.setHorizontalSpacing(20)
        self.values = {}
        for row, title in enumerate((
            "Capture FPS", "Preview FPS", "Resolution", "Frame / generation",
            "Source QPC (100 ns)", "Frame age", "First paint p95", "Paint samples",
            "Max source gap", "Max paint gap", "Capture drops", "Reader stale",
            "Preview skips", "Slots populated", "Ring capacity", "Presented",
            "UI working set", "Helper working set",
        )):
            grid.addWidget(label(title, "meta"), row, 0)
            value = label("—", "value")
            value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(value, row, 1)
            self.values[title] = value
        body.addWidget(side)
        stack.addLayout(body, 1)
        self.detail = label("Screen access begins only after you confirm a source in Windows.", "meta")
        self.detail.setWordWrap(True)
        self.detail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        stack.addWidget(self.detail)
        controls = QHBoxLayout()
        self.start_button = QPushButton("Choose source")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self.start)
        self.change_button = QPushButton("Change source")
        self.change_button.clicked.connect(self._change)
        self.stop_button = QPushButton("Stop")
        self.stop_button.setObjectName("stop")
        self.stop_button.clicked.connect(self.stop)
        for button in (self.start_button, self.change_button, self.stop_button):
            controls.addWidget(button)
        controls.addStretch()
        self.throttle = QCheckBox("Slow preview")
        self.throttle.setToolTip("Limit painting to 5 new frames/s without slowing acquisition.")
        controls.addWidget(self.throttle)
        controls.addSpacing(10)
        info = label("Live AI monitoring unavailable", "meta")
        info.setToolTip(ModelCatalog.summary())
        controls.addWidget(info)
        stack.addLayout(controls)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #0b0f19; color: #e7edf8; font: 10pt 'Segoe UI'; }
            #heading { font-size: 20pt; font-weight: 600; }
            #meta { color: #a9b8cd; background: transparent; }
            #panel, #badge { background: #141f30; border-radius: 9px; }
            #badge { padding: 7px 14px; color: #7de4d1; font-weight: 600; }
            #value { background: transparent; font: 10pt 'Consolas'; }
            QPushButton { background: #23334d; border: 1px solid transparent;
                          border-radius: 7px; padding: 10px 18px; font-weight: 600; }
            QPushButton#primary:enabled { background: #71dac8; color: #081823; }
            QPushButton#stop:enabled { background: #92384e; }
            QPushButton:disabled { color: #718199; background: #172030; }
            QPushButton:focus, QPushButton:hover { border-color: #ffffff; }
        """)

    def _state(self, state: str) -> None:
        self.status.setText(state)
        self.setWindowTitle(f"{state} · Windows Agent · Local preview")
        self.start_button.setEnabled(self.session is None and not self.closing)
        self.change_button.setEnabled(state == "Observing" and not self.stopping)
        self.stop_button.setEnabled(self.session is not None)

    def start(self) -> None:
        if self.session or self.closing:
            return
        if self._retired is not None:
            # Only an explicit retry can inspect a timed-out session. It cannot
            # restore frames, change the active session or trigger a restart.
            try:
                ready = self._retired.cleanup_confirmed
            except OSError as exc:
                self.detail.setText(f"Check previous helper exit\n{exc}")
                return
            if not ready:
                self.detail.setText("Previous session cleanup is unconfirmed. Retry after the helper exits.")
                return
            final = self._retired.take()
            self._retired = None
            if final and final.error:
                self.detail.setText(f"Previous session cleanup\n{final.terminal}\nChoose a source again to retry.")
                return
        self.stopping = self.switching = False
        self.last_status_ns = self.last_metrics = self.last_preview_ns = 0
        self.local_failure = ""
        self.snapshot = None
        self.preview.timeline = Timelines()
        self.preview.last_attempt = 0
        self.preview.clear(HINT_PICKER_OPEN)
        for widget in self.values.values():
            widget.setText("—")
        self.detail.setText("Choose one source. A display shares everything visible on that display locally.")
        self.session = SessionController.create(self.settings)
        self._state("Starting")
        launch_ms = max(1, int(self.settings.launch_seconds * 1000))
        self.watchdog.arm(min(self.settings.gui_watchdog_ms, launch_ms))
        try:
            self.session.start()
            self.poll.start()
        except Exception as exc:
            self._finish(f"Start worker\n{exc}", True)

    def _change(self) -> None:
        if not self.session or self.closing or self.stopping:
            return
        self.switching = True
        self._cancel()

    def stop(self) -> None:
        self.switching = False
        self._cancel()

    def _cancel(self) -> None:
        if not self.session or self.stopping:
            return
        self.stopping = True
        try:
            self.session.stop()
        except Exception as exc:
            self.local_failure = f"Signal cancellation\n{exc}"
            self.detail.setText(self.local_failure)
        self.watchdog.arm(3000, keep_earlier=True)
        self.snapshot = None
        self.preview.clear("Stopping observation")
        self._state("Stopping")

    def _expire(self) -> None:
        if self.session:
            stage = {
                "Selecting": "Windows source selection",
                "Stopping": "native helper shutdown",
            }.get(self.status.text(), self.session.stage)
            self.switching = False
            self._cancel()
            self._finish(f"Deadline expired during {stage}. Preview cleared. Helper exit unconfirmed.", True)

    def _finish(self, message: str, error: bool) -> None:
        self.watchdog.clear()
        self.poll.stop()
        if self.local_failure:
            message = self.local_failure + "\n" + message
            error = True
        if error:
            self._retired = self.session
        self.session = None
        self.snapshot = None
        self.preview.clear("No source selected")
        self.detail.setText(message)
        self._state("Error" if error else "Idle")
        if self.closing:
            self.close()
        elif self.switching and not error:
            self.start()

    def _tick(self) -> None:
        if not self.session or self.watchdog.expire_if_due():
            return
        try:
            data = self.session.take()
            if data and data.terminal:
                self._finish(data.terminal, data.error)
                return
            if self.stopping:
                return
            if data and data.status:
                self._consume(data)
            now = time.perf_counter_ns()
            if self.snapshot and self.snapshot.frame:
                frame = self.snapshot.frame
                if (frame.generation == self.snapshot.generation and
                        (not self.throttle.isChecked() or now - self.last_preview_ns >= 200_000_000)
                        and (not self.preview.frame or frame.number > self.preview.frame.number)):
                    if self.preview.present(frame, self.settings.maximum_age_ms):
                        self.last_preview_ns = now
                        if (self.preview.frame is not None
                                and self.status.text() == "Observing"
                                and self.detail.text() != DETAIL_CAPTURE_ACTIVE):
                            self.detail.setText(observing_detail_text(True))
            if self.snapshot and now - self.last_metrics >= 250_000_000:
                self._metrics(self.snapshot, now)
                self.last_metrics = now
        except Exception as exc:
            self.stop()
            self.local_failure = f"Present preview\n{exc}"
            self.detail.setText(self.local_failure)

    def _consume(self, data: Snapshot) -> None:
        status = data.status
        if status.phase == Phase.PICKING:
            if self.status.text() != "Selecting":
                self._state("Selecting")
                self.detail.setText(
                    "Choose one source in the Windows picker (up to 2 minutes), or click Stop to cancel."
                )
                # Human picker selection uses its own budget; Stop stays enabled throughout.
                self.watchdog.arm_user_selection(USER_SELECTION_WAIT_MS)
            return
        if self.status.text() != "Observing":
            self._state("Observing")
            self.preview.clear(HINT_WAITING_FIRST_FRAME)
            self.detail.setText(observing_detail_text(False))
        if data.received_ns != self.last_status_ns:
            self.watchdog.arm(2500)
            self.last_status_ns = data.received_ns
            self.preview.timeline.capture.record(data.received_ns, status.captured)
        if self.snapshot and data.generation != self.snapshot.generation:
            self.preview.clear(HINT_WAITING_DIMENSIONS)
            self.detail.setText(observing_detail_text(False))
        self.snapshot = data

    def _metrics(self, data: Snapshot, now: int) -> None:
        from runtime.ipc import MAP_BYTES

        t, status, frame = self.preview.timeline, data.status, self.preview.frame
        t.preview.record(now, t.presented)
        fields = {
            "Capture FPS": measured(t.capture.fps),
            "Preview FPS": measured(t.preview.fps),
            "Resolution": f"{status.width} × {status.height}",
            "Frame / generation": f"{frame.number} / {frame.generation}" if frame else "—",
            "Source QPC (100 ns)": str(frame.source_ns // 100) if frame else "—",
            "Frame age": measured((now - frame.source_ns) / 1e6, " ms") if frame else "—",
            "First paint p95": measured(t.p95, " ms"),
            "Paint samples": str(len(t.latencies)),
            "Max source gap": measured(status.max_gap_100ns / 10000, " ms") if status.max_gap_100ns else "—",
            "Max paint gap": measured(t.max_paint_gap_ms, " ms"),
            "Capture drops": str(status.dropped),
            "Reader stale": str(data.stale),
            "Preview skips": str(max(0, data.received - t.presented - int(bool(frame and frame.number > t.last_frame)))),
            "Slots populated": f"{data.occupied} / 3",
            "Ring capacity": measured(MAP_BYTES / 2**20, " MiB"),
            "Presented": str(t.presented),
            "UI working set": measured(data.working_set[0] / 2**20, " MiB") if data.working_set else "—",
            "Helper working set": measured(data.working_set[1] / 2**20, " MiB") if data.working_set else "—",
        }
        for title, value in fields.items():
            self.values[title].setText(value)

    def closeEvent(self, event) -> None:
        if self.session:
            self.closing = True
            self.stop()
            event.ignore()
        else:
            event.accept()


def main() -> int:
    logging.basicConfig(level=logging.WARNING, format="%(name)s %(levelname)s %(message)s")
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = AssistantMainWindow()
    window.show()
    app.aboutToQuit.connect(window.stop)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
