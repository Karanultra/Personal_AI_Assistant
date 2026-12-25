"""Deadlines run on the GUI thread independently of capture and IPC."""
from collections.abc import Callable
import time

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
        self._deadline_ns: int | None = None
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._timeout)

    def arm(self, milliseconds: int, *, keep_earlier: bool = False) -> None:
        self._schedule(validate_automated_deadline(milliseconds), keep_earlier)

    def arm_user_selection(self, milliseconds: int = USER_SELECTION_WAIT_MS) -> None:
        """Use a separate longer timeout for interactive OS picker selection."""
        self._schedule(validate_user_selection_wait(milliseconds), False)

    def _schedule(self, milliseconds: int, keep_earlier: bool) -> None:
        deadline = time.perf_counter_ns() + milliseconds * 1_000_000
        if keep_earlier and self._deadline_ns is not None and self._deadline_ns <= deadline:
            return
        self._deadline_ns = deadline
        self.timer.start(milliseconds)

    def clear(self) -> None:
        self._deadline_ns = None
        self.timer.stop()

    def expire_if_due(self) -> bool:
        """Check before consuming a reply, even if Qt has not delivered the timer yet."""
        if self._deadline_ns is None or time.perf_counter_ns() < self._deadline_ns:
            return False
        self.clear()
        self.expire()
        return True

    def _timeout(self) -> None:
        # A queued timeout from an earlier arm cannot expire a newer session.
        if self.expire_if_due() or self._deadline_ns is None or self.timer.isActive():
            return
        remaining_ns = self._deadline_ns - time.perf_counter_ns()
        self.timer.start(max(1, (remaining_ns + 999_999) // 1_000_000))
