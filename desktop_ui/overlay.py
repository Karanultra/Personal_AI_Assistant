"""Read-only, click-through Guide highlight overlay (P04-T03 / #45).

Strictly non-mutating: draws only a locally verified control rectangle and
plain-text label, never accepts focus or clicks, and clears immediately when
evidence becomes stale, invalid, password-masked, or revoked.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns

from automation.models import Rect
from runtime.windows import OwnerKey, WindowIndex

MAX_LABEL_LEN = 120
DEFAULT_MAX_AGE_NS = 2_000_000_000  # 2.0 s
MUTATION_ALLOWED = False


def _valid_rect(rect: Rect | None) -> bool:
    return (
        isinstance(rect, Rect)
        and all(type(v) is int for v in (rect.left, rect.top, rect.right, rect.bottom))
        and rect.left < rect.right
        and rect.top < rect.bottom
    )


def _bound_label(label: str) -> str:
    clean = (label or "").strip()
    return clean if len(clean) <= MAX_LABEL_LEN else clean[:MAX_LABEL_LEN]


@dataclass(frozen=True, slots=True)
class OverlayMark:
    """Immutable mark bound to one verified control, observation, and revision."""

    rect: Rect
    label: str
    owner: OwnerKey
    control_id: str
    observation_id: str
    target_revision: int
    source_ns: int


class GuideOverlayState:
    """Pure-Python freshness and authorization gate for GuideOverlay.

    Contains zero Qt/COM/input dependencies so all withdrawal rules are testable
    cross-platform.
    """

    mutation_allowed = MUTATION_ALLOWED

    def __init__(self) -> None:
        self._mark: OverlayMark | None = None
        self._last_clear_reason: str = ""

    @property
    def current_mark(self) -> OverlayMark | None:
        return self._mark

    @property
    def last_clear_reason(self) -> str:
        return self._last_clear_reason

    def mark(
        self,
        rect: Rect | None,
        label: str,
        *,
        owner: OwnerKey,
        control_id: str,
        observation_id: str,
        target_revision: int,
        source_ns: int,
        index: WindowIndex,
        is_password: bool = False,
        revoked: bool = False,
        max_age_ns: int = DEFAULT_MAX_AGE_NS,
        now_ns: int | None = None,
    ) -> bool:
        """Accept and store a verified read-only mark, or clear any existing mark."""
        if self.mutation_allowed:
            raise PermissionError("GuideOverlay cannot authorize or perform mutations")
        if revoked:
            self.clear("revoked")
            return False
        if is_password:
            self.clear("password_field")
            return False
        if not _valid_rect(rect):
            self.clear("invalid_rect")
            return False
        bounded = _bound_label(label)
        if not bounded or not control_id or not observation_id:
            self.clear("incomplete_mark")
            return False
        if type(max_age_ns) is not int or max_age_ns <= 0 or type(source_ns) is not int or source_ns <= 0:
            self.clear("invalid_timing")
            return False
        now = perf_counter_ns() if now_ns is None else now_ns
        if now < source_ns or (now - source_ns) > max_age_ns:
            self.clear("stale_evidence")
            return False
        if not index.validate_control(
            control_id,
            expected_hwnd=owner.hwnd,
            expected_pid=owner.pid,
            expected_start_ms=owner.process_start_ms,
            expected_observation_id=observation_id,
            expected_revision=target_revision,
        ):
            self.clear("control_invalidated")
            return False

        self._mark = OverlayMark(
            rect=rect,
            label=bounded,
            owner=owner,
            control_id=control_id,
            observation_id=observation_id,
            target_revision=target_revision,
            source_ns=source_ns,
        )
        self._last_clear_reason = ""
        return True

    def is_current(
        self,
        *,
        index: WindowIndex,
        current_owner: OwnerKey | None,
        current_revision: int | None,
        max_age_ns: int = DEFAULT_MAX_AGE_NS,
        now_ns: int | None = None,
    ) -> bool:
        """Return True only while the active mark remains fresh and valid; else clear."""
        active = self._mark
        if active is None:
            return False
        if current_owner != active.owner or current_revision != active.target_revision:
            self.clear("owner_or_revision_changed")
            return False
        now = perf_counter_ns() if now_ns is None else now_ns
        if now < active.source_ns or (now - active.source_ns) > max_age_ns:
            self.clear("expired")
            return False
        if not index.validate_control(
            active.control_id,
            expected_hwnd=active.owner.hwnd,
            expected_pid=active.owner.pid,
            expected_start_ms=active.owner.process_start_ms,
            expected_observation_id=active.observation_id,
            expected_revision=active.target_revision,
        ):
            self.clear("control_invalidated")
            return False
        return True

    def clear(self, reason: str = "cleared") -> None:
        """Immediately withdraw any active highlight."""
        self._mark = None
        self._last_clear_reason = reason


def build_qt_overlay_class():
    """Lazily construct the PySide6 click-through GuideOverlay widget."""
    from PySide6.QtCore import QRect, Qt
    from PySide6.QtGui import QColor, QFont, QPainter, QPen
    from PySide6.QtWidgets import QWidget

    class GuideOverlay(QWidget):
        """Frameless, translucent, click-through, non-activating highlight window."""

        mutation_allowed = MUTATION_ALLOWED

        def __init__(self, parent=None) -> None:
            super().__init__(parent)
            self.state = GuideOverlayState()
            self.setWindowFlags(
                Qt.WindowType.FramelessWindowHint
                | Qt.WindowType.Tool
                | Qt.WindowType.WindowStaysOnTopHint
                | Qt.WindowType.WindowDoesNotAcceptFocus
                | Qt.WindowType.WindowTransparentForInput
            )
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
            self.setAccessibleName("Read-only guide highlight overlay")
            self.hide()

        def mark(
            self,
            rect: Rect | None,
            label: str,
            *,
            owner: OwnerKey,
            control_id: str,
            observation_id: str,
            target_revision: int,
            source_ns: int,
            index: WindowIndex,
            is_password: bool = False,
            revoked: bool = False,
            max_age_ns: int = DEFAULT_MAX_AGE_NS,
            now_ns: int | None = None,
        ) -> bool:
            accepted = self.state.mark(
                rect,
                label,
                owner=owner,
                control_id=control_id,
                observation_id=observation_id,
                target_revision=target_revision,
                source_ns=source_ns,
                index=index,
                is_password=is_password,
                revoked=revoked,
                max_age_ns=max_age_ns,
                now_ns=now_ns,
            )
            if not accepted or self.state.current_mark is None:
                self.hide()
                self.update()
                return False

            active = self.state.current_mark
            pad_top = 28
            pad_side = 8
            box_w = active.rect.right - active.rect.left
            box_h = active.rect.bottom - active.rect.top
            badge_w = min(360, max(80, len(active.label) * 7 + 16))
            self.setGeometry(
                active.rect.left - pad_side,
                active.rect.top - pad_top,
                max(box_w, badge_w) + pad_side * 2,
                box_h + pad_top + pad_side,
            )
            self.show()
            self.update()
            return True

        def clear(self, reason: str = "cleared") -> None:
            self.state.clear(reason)
            self.hide()
            self.update()

        def paintEvent(self, event) -> None:
            active = self.state.current_mark
            if active is None:
                return
            painter = QPainter(self)
            try:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
                box = QRect(
                    8,
                    28,
                    active.rect.right - active.rect.left,
                    active.rect.bottom - active.rect.top,
                )
                painter.setPen(QPen(QColor("#0a101b"), 5))
                painter.drawRoundedRect(box, 6, 6)
                painter.setPen(QPen(QColor("#71dac8"), 2.5))
                painter.drawRoundedRect(box, 6, 6)

                font = QFont("Segoe UI", 9, QFont.Weight.DemiBold)
                painter.setFont(font)
                badge_w = min(self.width() - 16, max(1, min(360, len(active.label) * 7 + 16)))
                badge = QRect(8, 2, badge_w, 22)
                painter.fillRect(badge, QColor("#0a101b"))
                painter.setPen(QColor("#e7edf8"))
                elided = painter.fontMetrics().elidedText(
                    active.label,
                    Qt.TextElideMode.ElideRight,
                    max(1, badge_w - 12),
                )
                painter.drawText(badge, Qt.AlignmentFlag.AlignCenter, elided)
            finally:
                painter.end()

    return GuideOverlay
