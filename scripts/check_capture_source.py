"""Observe #33 in the real preview. Only the operator can choose a source."""
import logging
from pathlib import Path
import sys
import time

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import AssistantMainWindow
from runtime.ipc import Phase
from runtime.session import Snapshot


class SourceCheck(AssistantMainWindow):
    """Report state and counts only. Never retain a frame or inspect its pixels."""

    def __init__(self) -> None:
        super().__init__()
        logging.getLogger("capture.session").setLevel(logging.INFO)
        self.origin = time.monotonic()
        self.trial = 0
        self.windowTitleChanged.connect(self.observe_state)
        self.sample = QTimer(self)
        self.sample.setInterval(100)
        self.sample.timeout.connect(self.observe_paint)
        self.note("Idle. Cancel the first picker. Select only a blank test window on retry.")

    def note(self, message: str) -> None:
        print(f"{time.monotonic() - self.origin:.3f}s  trial {self.trial}  {message}", flush=True)

    def observe_state(self, _title: str) -> None:
        state = self.status.text()
        if state == "Starting":
            self.trial += 1
            self.picking = 0
            self.before_active = False
            self.active_seen = False
            self.sample.start()
        self.note(state)

    def _consume(self, data: Snapshot) -> None:
        # Inspect the status delivered to the UI, not the Windows picker contents.
        if data.status.phase == Phase.PICKING:
            self.picking += 1
            if (data.status.captured or data.status.published or data.received
                    or data.frame is not None or self.preview.frame is not None):
                self.before_active = True
        elif data.status.phase == Phase.ACTIVE:
            self.active_seen = True
        super()._consume(data)

    def observe_paint(self) -> None:
        if self.preview.timeline.presented:
            self.note("First local paint observed")
            self.sample.stop()

    def _finish(self, message: str, error: bool) -> None:
        self.sample.stop()
        trial, session = self.trial, self.session
        presented = self.preview.timeline.presented
        self.note(f"Picking updates={self.picking} media while picking={self.before_active} "
                  f"active={self.active_seen} presented={presented}")
        super()._finish(message, error)
        empty = self.preview.frame is None and self.preview.image.isNull() and self.snapshot is None
        self.note(f"Result={self.detail.text()} empty={empty} detached={self.session is None} "
                  f"retry enabled={self.start_button.isEnabled()}")
        if session is not None:
            def cleanup() -> None:
                try:
                    self.note(f"Cleanup confirmed for trial {trial}={session.cleanup_confirmed}")
                except OSError as exc:
                    self.note(f"Cleanup check failed for trial {trial}: {exc}")
            QTimer.singleShot(250, cleanup)


def main() -> int:
    logging.basicConfig(level=logging.WARNING)
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = SourceCheck()
    app.aboutToQuit.connect(window.stop)
    window.show()
    result = app.exec()
    window.note(f"Qt exit={result}")
    return result


if __name__ == "__main__":
    sys.exit(main())
