"""User-run #31 timing check. No input injection, source selection or media logging."""
from __future__ import annotations

from collections import deque
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QEvent, QObject, QTimer
from PySide6.QtWidgets import QApplication

from main import AssistantMainWindow


class RecoveryLog(QObject):
    """Observe actual signals. Keep console I/O out of the measured UI path."""

    def __init__(self, window: AssistantMainWindow) -> None:
        super().__init__(window)
        self.window = window
        self.started = time.perf_counter()
        self.lines: deque[str] = deque(maxlen=120)
        self.selecting: float | None = None
        self.stop_release: float | None = None
        self.stop_time: float | None = None
        self.session = None
        self.trial = 0
        window.installEventFilter(self)
        window.start_button.installEventFilter(self)
        window.stop_button.released.connect(self.on_release)
        window.stop_button.clicked.connect(self.on_stop)
        window.windowTitleChanged.connect(self.on_state)

    def record(self, text: str) -> None:
        elapsed = time.perf_counter() - self.started
        self.lines.append(f"{elapsed:8.3f}s  trial {self.trial}  {text}")

    def on_release(self) -> None:
        # Qt emits released before clicked invokes the application's Stop handler.
        self.stop_release = None if self.window.stopping else time.perf_counter()

    def on_stop(self) -> None:
        # A release without a click (dragging away) must not count as Stop.
        if self.stop_release is None or not self.window.stopping:
            return
        self.stop_time = self.stop_release
        if self.selecting is not None:
            self.record(f"Stop after {self.stop_time - self.selecting:.3f}s in Selecting")

    def on_state(self, _title: str) -> None:
        now = time.perf_counter()
        state = self.window.status.text()
        if state == "Starting":
            self.trial += 1
            self.session = self.window.session
            self.selecting = self.stop_release = self.stop_time = None
        elif state == "Selecting":
            self.selecting = now
        elif state == "Observing":
            self.selecting = None
        elif state in ("Idle", "Error") and self.session is not None:
            trial, session = self.trial, self.session
            QTimer.singleShot(250, lambda: self.check_cleanup(trial, session))
        self.record(state)

    def check_cleanup(self, trial: int, session) -> None:
        try:
            confirmed = session.cleanup_confirmed
        except OSError as exc:
            self.record(f"Cleanup check for trial {trial} failed: {exc}")
            return
        self.record(f"Cleanup confirmed for trial {trial}: {confirmed}")

    def eventFilter(self, watched, event) -> bool:
        if watched is self.window and event.type() == QEvent.Type.Close:
            self.record(f"Close requested during {self.window.status.text()}")
        elif (
            watched is self.window.start_button
            and event.type() == QEvent.Type.EnabledChange
            and watched.isEnabled()
        ):
            if self.stop_time is not None:
                elapsed = time.perf_counter() - self.stop_time
                self.record(f"Stop to Choose source enabled: {elapsed:.3f}s")
                self.stop_time = None
            self.record(f"Choose source enabled, preview empty: {self.window.preview.frame is None}")
        return False

    def finish(self, exit_code: int) -> None:
        self.record(f"Qt event loop exited with code {exit_code}")
        if self.session is not None:
            self.check_cleanup(self.trial, self.session)
        print(*self.lines, sep="\n")


def main() -> int:
    print("Leave the source unselected. Wait over 20 seconds, press Stop, then try again.")
    print("Close the preview to print the timing report. No results are saved.", flush=True)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = AssistantMainWindow()
    log = RecoveryLog(window)
    app.aboutToQuit.connect(window.stop)
    window.show()
    result = app.exec()
    log.finish(result)
    return result


if __name__ == "__main__":
    sys.exit(main())
