"""Constrained clipboard transfer policy and conditional restore guard (P06-T05 / #57).

Pure-Python contract preferring private in-memory transfer over the shared OS
clipboard, enforcing allowed formats and payload size bounds, blocking password
fields, requiring explicit review grants for cut/paste/cross-window copy,
flagging cut loss risk, and allowing conditional restore only when the OS
clipboard sequence number is unchanged. Adds zero Win32 clipboard mutation or
desktop input authority.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from runtime.policy import Mode
from runtime.windows import OwnerKey

ALLOWED_FORMATS = frozenset({"text/plain", "text/unicode"})
MAX_PAYLOAD_BYTES = 256 * 1024  # 256 KiB


class ClipboardOp(str, Enum):
    COPY = "copy"
    CUT = "cut"
    PASTE = "paste"


class TransferChannel(str, Enum):
    PRIVATE_MEMORY = "private_memory"
    OS_CLIPBOARD = "os_clipboard"


@dataclass(frozen=True, slots=True)
class ClipboardTransferRequest:
    """Immutable transfer specification bound to exact source and destination owners."""

    operation: ClipboardOp
    fmt: str
    source_owner: OwnerKey
    destination_owner: OwnerKey
    payload_bytes: int
    expected_sequence: int
    source_is_password: bool = False
    destination_is_password: bool = False
    private_available: bool = True
    reviewed_grant_valid: bool = False


@dataclass(frozen=True, slots=True)
class ClipboardTransferPlan:
    """Immutable admission decision and channel selection for one transfer."""

    permitted: bool
    channel: TransferChannel | None
    reason: str
    requires_cut_warning: bool
    restore_allowed: bool
    sequence_at_start: int


class ClipboardPort:
    """Constrains clipboard transfers and protects concurrent user clipboard data."""

    @staticmethod
    def plan_transfer(request: ClipboardTransferRequest, *, mode: Mode) -> ClipboardTransferPlan:
        """Evaluate whether a clipboard transfer is allowed and pick the safest channel."""
        if not isinstance(request, ClipboardTransferRequest):
            return ClipboardTransferPlan(False, None, "invalid_request", False, False, -1)
        if not isinstance(mode, Mode):
            return ClipboardTransferPlan(False, None, "invalid_mode", False, False, request.expected_sequence)
        if not isinstance(request.operation, ClipboardOp):
            return ClipboardTransferPlan(False, None, "invalid_operation", False, False, request.expected_sequence)
        if not isinstance(request.source_owner, OwnerKey) or not isinstance(request.destination_owner, OwnerKey):
            return ClipboardTransferPlan(False, None, "invalid_owner", False, False, request.expected_sequence)

        cut_warning = request.operation == ClipboardOp.CUT

        if mode != Mode.ACT:
            return ClipboardTransferPlan(False, None, "mode_forbids_clipboard", cut_warning, False, request.expected_sequence)
        if request.source_is_password is True or request.destination_is_password is True:
            return ClipboardTransferPlan(False, None, "password_field_blocked", cut_warning, False, request.expected_sequence)
        fmt = (request.fmt or "").strip().lower()
        if fmt not in ALLOWED_FORMATS:
            return ClipboardTransferPlan(False, None, "unsupported_format", cut_warning, False, request.expected_sequence)
        if type(request.payload_bytes) is not int or not (0 < request.payload_bytes <= MAX_PAYLOAD_BYTES):
            return ClipboardTransferPlan(False, None, "invalid_payload_size", cut_warning, False, request.expected_sequence)
        if type(request.expected_sequence) is not int or request.expected_sequence < 0:
            return ClipboardTransferPlan(False, None, "invalid_sequence", cut_warning, False, request.expected_sequence)

        cross_window = request.source_owner != request.destination_owner
        needs_grant = request.operation in (ClipboardOp.CUT, ClipboardOp.PASTE) or cross_window
        if needs_grant and request.reviewed_grant_valid is not True:
            return ClipboardTransferPlan(False, None, "review_grant_required", cut_warning, False, request.expected_sequence)

        # Always prefer private in-memory transfer over the shared OS clipboard.
        if request.private_available is True:
            return ClipboardTransferPlan(
                permitted=True,
                channel=TransferChannel.PRIVATE_MEMORY,
                reason="private_transfer_preferred",
                requires_cut_warning=cut_warning,
                restore_allowed=False,
                sequence_at_start=request.expected_sequence,
            )

        return ClipboardTransferPlan(
            permitted=True,
            channel=TransferChannel.OS_CLIPBOARD,
            reason="os_clipboard_fallback",
            requires_cut_warning=cut_warning,
            restore_allowed=True,
            sequence_at_start=request.expected_sequence,
        )

    @staticmethod
    def should_restore(
        *,
        expected_sequence: int,
        current_sequence: int,
        owned_write_completed: bool,
    ) -> tuple[bool, str]:
        """Allow restoring prior clipboard only if no concurrent user copy occurred."""
        if owned_write_completed is not True:
            return False, "write_not_completed"
        if type(expected_sequence) is not int or type(current_sequence) is not int:
            return False, "invalid_sequence"
        if current_sequence != expected_sequence:
            return False, "clipboard_changed_concurrently"
        return True, "restore_safe"

    @classmethod
    def transfer(
        cls,
        request: ClipboardTransferRequest,
        *,
        mode: Mode,
        current_sequence: int,
        write_private: Callable[[], bool] | None = None,
        write_os: Callable[[], bool] | None = None,
    ) -> tuple[bool, str, ClipboardTransferPlan]:
        """Execute a validated transfer through the selected channel without unsafe fallback."""
        plan = cls.plan_transfer(request, mode=mode)
        if not plan.permitted:
            return False, plan.reason, plan

        if plan.channel == TransferChannel.PRIVATE_MEMORY:
            if write_private is None:
                return False, "private_backend_unavailable", plan
            ok = write_private() is True
            return ok, "private_transfer_done" if ok else "private_transfer_failed", plan

        if current_sequence != plan.sequence_at_start:
            return False, "clipboard_sequence_changed", plan
        if write_os is None:
            return False, "os_clipboard_disabled", plan
        ok = write_os() is True
        return ok, "os_transfer_done" if ok else "os_transfer_failed", plan
