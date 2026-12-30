"""Trusted local consent review dialog contract and lazy Qt UI (P05-T02 / #49).

Enforces no preselected approval, no auto-approve on timeout, and immediate
invalidation when the proposed target, binding, or session state changes during
review. Zero model/network/input authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from runtime.grants import MAX_GRANT_TTL_NS, EffectBinding

MAX_SUMMARY_LEN = 600
DEFAULT_REVIEW_TIMEOUT_MS = 60_000


class ReviewDecision(str, Enum):
    APPROVED = "approved"
    DECLINED = "declined"
    TIMEOUT = "timeout"
    INVALIDATED = "invalidated"
    REVOKED = "revoked"


@dataclass(frozen=True, slots=True)
class ReviewRequest:
    """Immutable plain-data payload shown in the trusted local review dialog."""

    binding: EffectBinding
    title: str
    summary: str
    timeout_ms: int = DEFAULT_REVIEW_TIMEOUT_MS

    def __post_init__(self) -> None:
        if not isinstance(self.binding, EffectBinding):
            raise TypeError("ReviewRequest requires an EffectBinding")
        if type(self.title) is not str or not self.title.strip():
            raise ValueError("ReviewRequest requires a non-empty title")
        if type(self.summary) is not str or not self.summary.strip():
            raise ValueError("ReviewRequest requires a non-empty summary")
        max_ms = MAX_GRANT_TTL_NS // 1_000_000
        if type(self.timeout_ms) is not int or not (1_000 <= self.timeout_ms <= max_ms):
            raise ValueError(f"ReviewRequest timeout_ms must be in [1000, {max_ms}]")
        if len(self.summary) > MAX_SUMMARY_LEN:
            object.__setattr__(self, "summary", self.summary[:MAX_SUMMARY_LEN])


@dataclass(frozen=True, slots=True)
class ReviewOutcome:
    """Result returned from a trusted local review interaction."""

    decision: ReviewDecision
    binding: EffectBinding
    reason: str

    @property
    def approved(self) -> bool:
        return self.decision == ReviewDecision.APPROVED


def evaluate_review_response(
    request: ReviewRequest,
    *,
    clicked_approve: bool,
    timed_out: bool = False,
    revoked: bool = False,
    current_binding: EffectBinding | None = None,
) -> ReviewOutcome:
    """Resolve user dialog action fail-closed; never auto-approves."""
    if revoked is True:
        return ReviewOutcome(ReviewDecision.REVOKED, request.binding, "session_revoked")
    if timed_out is True:
        return ReviewOutcome(ReviewDecision.TIMEOUT, request.binding, "review_timed_out")
    if current_binding is not None and current_binding != request.binding:
        return ReviewOutcome(ReviewDecision.INVALIDATED, request.binding, "target_changed_during_review")
    if clicked_approve is not True:
        return ReviewOutcome(ReviewDecision.DECLINED, request.binding, "user_declined")
    return ReviewOutcome(ReviewDecision.APPROVED, request.binding, "user_approved")


def build_qt_review_dialog_class():
    """Lazily construct the PySide6 trusted consent ReviewDialog."""
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtWidgets import (
        QDialog,
        QHBoxLayout,
        QLabel,
        QPushButton,
        QVBoxLayout,
    )

    class ReviewDialog(QDialog):
        """Trusted local consent dialog with explicit Decline default and timeout."""

        def __init__(self, request: ReviewRequest, parent=None) -> None:
            super().__init__(parent)
            self.request = request
            self._clicked_approve = False
            self._timed_out = False
            self._revoked = False

            self.setWindowTitle(request.title)
            self.setWindowModality(Qt.WindowModality.ApplicationModal)
            self.setAccessibleName("Trusted consent review dialog")

            layout = QVBoxLayout(self)

            heading = QLabel(f"Review action: {request.binding.kind}")
            heading.setWordWrap(True)
            layout.addWidget(heading)

            detail = QLabel(request.summary)
            detail.setWordWrap(True)
            detail.setTextFormat(Qt.TextFormat.PlainText)
            layout.addWidget(detail)

            binding_text = (
                f"Destination: {request.binding.destination}\n"
                f"Window: hwnd={request.binding.owner.hwnd}, pid={request.binding.owner.pid}\n"
                f"Revision: {request.binding.target_revision} · Observation: {request.binding.observation_id}"
            )
            meta = QLabel(binding_text)
            meta.setWordWrap(True)
            meta.setTextFormat(Qt.TextFormat.PlainText)
            layout.addWidget(meta)

            self._note = QLabel(
                f"Expires in {request.timeout_ms // 1000} s (automatically declines on timeout)."
            )
            layout.addWidget(self._note)

            buttons = QHBoxLayout()
            self.decline_button = QPushButton("Decline")
            self.decline_button.setDefault(True)
            self.decline_button.setAutoDefault(True)
            self.decline_button.clicked.connect(self.reject)

            # Never preselect Approve or allow accidental Enter auto-approval.
            self.approve_button = QPushButton("Approve once")
            self.approve_button.setDefault(False)
            self.approve_button.setAutoDefault(False)
            self.approve_button.clicked.connect(self._on_approve)

            buttons.addWidget(self.decline_button)
            buttons.addWidget(self.approve_button)
            layout.addLayout(buttons)

            self._timer = QTimer(self)
            self._timer.setSingleShot(True)
            self._timer.timeout.connect(self._on_timeout)

        def _on_approve(self) -> None:
            self._clicked_approve = True
            self.accept()

        def _on_timeout(self) -> None:
            self._timed_out = True
            self.reject()

        def revoke(self) -> None:
            self._revoked = True
            self._timer.stop()
            self.reject()

        def present(self, *, get_current_binding=None) -> ReviewOutcome:
            """Show the dialog modally and return a fail-closed ReviewOutcome."""
            self._timer.start(self.request.timeout_ms)
            try:
                self.exec()
            finally:
                self._timer.stop()
            current = get_current_binding() if callable(get_current_binding) else None
            return evaluate_review_response(
                self.request,
                clicked_approve=self._clicked_approve,
                timed_out=self._timed_out,
                revoked=self._revoked,
                current_binding=current,
            )

    return ReviewDialog
