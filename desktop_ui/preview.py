"""Paint only the most recent authorized immutable copy, without saving or encoding."""
import time
from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QWidget

from perception.privacy import Frame
from runtime.metrics import Timelines


class Preview(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setMinimumSize(380, 260)
        self.setAccessibleName("Selected capture source preview")
        self.frame: Frame | None = None
        self.image = QImage()
        self.hint = "Choose a window or display to begin"
        self.timeline = Timelines()
        self.last_attempt = 0

    def clear(self, hint: str) -> None:
        self.image = QImage()
        self.frame = None
        self.hint = hint
        self.update()

    def present(self, frame: Frame, age_limit_ms: int) -> None:
        if frame.number <= self.last_attempt:
            return
        self.last_attempt = frame.number
        if time.perf_counter_ns() - frame.source_ns > age_limit_ms * 1_000_000:
            return
        # Frame owns the BGRA buffer for the entire QImage lifetime.
        image = QImage(frame.pixels, frame.width, frame.height, 4 * frame.width,
                       QImage.Format.Format_RGB32)
        if image.isNull():
            raise ValueError("Could not create the preview image")
        self.image = image
        self.frame = frame
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        try:
            painter.fillRect(self.rect(), QColor("#0a101b"))
            if self.frame is None:
                painter.setPen(QColor("#a8b8ce"))
                painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.hint)
                return
            size = self.image.size().scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio)
            target = QRect(0, 0, size.width(), size.height())
            target.moveCenter(self.rect().center())
            painter.drawImage(target, self.image)
            self.timeline.record(self.frame, time.perf_counter_ns())
        finally:
            painter.end()
