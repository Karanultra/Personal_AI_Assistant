"""Deadlines run on the GUI thread independently of capture and IPC."""
from collections.abc import Callable
from PySide6.QtCore import QObject, QTimer, Qt


class UiWatchdog(QObject):
    def __init__(self, owner: QObject, expire: Callable[[], None]) -> None:
        super().__init__(owner)
        self.expire = expire
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.expire)

    def arm(self, milliseconds: int) -> None:
        if not 0 < milliseconds <= 15_000:
            raise ValueError("UI deadline must be within 15 seconds")
        self.timer.start(milliseconds)

    def clear(self) -> None:
        self.timer.stop()
