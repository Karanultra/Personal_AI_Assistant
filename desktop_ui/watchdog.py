"""Deadlines run on the GUI thread independently of capture and IPC."""
from collections.abc import Callable
from PySide6.QtCore import QObject, QTimer, Qt

AUTOMATED_DEADLINE_MAX_MS = 15_000
USER_SELECTION_WAIT_MS = 120_000
USER_SELECTION_WAIT_MAX_MS = 300_000


def validate_automated_deadline(milliseconds: int) -> int:
    if not 0 < milliseconds <= AUTOMATED_DEADLINE_MAX_MS:
        raise ValueError("UI deadline must be within 15 seconds")
    return milliseconds


def validate_user_selection_wait(milliseconds: int) -> int:
    if not 0 < milliseconds <= USER_SELECTION_WAIT_MAX_MS:
        raise ValueError("User source-selection timeout must be within 5 minutes")
    return milliseconds


class UiWatchdog(QObject):
    def __init__(self, owner: QObject, expire: Callable[[], None]) -> None:
        super().__init__(owner)
        self.expire = expire
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.expire)

    def arm(self, milliseconds: int) -> None:
        self.timer.start(validate_automated_deadline(milliseconds))

    def arm_user_selection(self, milliseconds: int = USER_SELECTION_WAIT_MS) -> None:
        """Use a separate longer timeout for interactive OS picker selection."""
        self.timer.start(validate_user_selection_wait(milliseconds))

    def clear(self) -> None:
        self.timer.stop()
