"""Cross-platform unit tests for P06-T05 constrained ClipboardPort."""

from runtime.clipboard import (
    MAX_PAYLOAD_BYTES,
    ClipboardOp,
    ClipboardPort,
    ClipboardTransferRequest,
    TransferChannel,
)
from runtime.policy import Mode
from runtime.windows import OwnerKey


def _owner(hwnd: int) -> OwnerKey:
    return OwnerKey(hwnd=hwnd, pid=hwnd * 10, process_start_ms=100)


def _req(**overrides) -> ClipboardTransferRequest:
    data = {
        "operation": ClipboardOp.COPY,
        "fmt": "text/plain",
        "source_owner": _owner(1),
        "destination_owner": _owner(1),
        "payload_bytes": 128,
        "expected_sequence": 42,
        "source_is_password": False,
        "destination_is_password": False,
        "private_available": True,
        "reviewed_grant_valid": False,
    }
    data.update(overrides)
    return ClipboardTransferRequest(**data)


def test_prefers_private_transfer_and_flags_cut_warning():
    plan = ClipboardPort.plan_transfer(_req(operation=ClipboardOp.COPY), mode=Mode.ACT)
    assert plan.permitted is True
    assert plan.channel == TransferChannel.PRIVATE_MEMORY
    assert plan.restore_allowed is False
    assert plan.requires_cut_warning is False

    cut_plan = ClipboardPort.plan_transfer(
        _req(operation=ClipboardOp.CUT, reviewed_grant_valid=True),
        mode=Mode.ACT,
    )
    assert cut_plan.permitted is True
    assert cut_plan.requires_cut_warning is True


def test_blocks_mode_password_format_size_and_missing_grants():
    assert ClipboardPort.plan_transfer(_req(), mode=Mode.GUIDE).reason == "mode_forbids_clipboard"
    assert ClipboardPort.plan_transfer(_req(source_is_password=True), mode=Mode.ACT).reason == "password_field_blocked"
    assert (
        ClipboardPort.plan_transfer(_req(destination_is_password=True), mode=Mode.ACT).reason
        == "password_field_blocked"
    )
    assert ClipboardPort.plan_transfer(_req(fmt="text/html"), mode=Mode.ACT).reason == "unsupported_format"
    assert ClipboardPort.plan_transfer(_req(payload_bytes=0), mode=Mode.ACT).reason == "invalid_payload_size"
    assert (
        ClipboardPort.plan_transfer(_req(payload_bytes=MAX_PAYLOAD_BYTES + 1), mode=Mode.ACT).reason
        == "invalid_payload_size"
    )

    # Cross-window copy, cut, and paste all require reviewed grant.
    cross = _req(source_owner=_owner(1), destination_owner=_owner(2), reviewed_grant_valid=False)
    assert ClipboardPort.plan_transfer(cross, mode=Mode.ACT).reason == "review_grant_required"
    assert ClipboardPort.plan_transfer(_req(operation=ClipboardOp.CUT), mode=Mode.ACT).reason == "review_grant_required"
    assert (
        ClipboardPort.plan_transfer(_req(operation=ClipboardOp.PASTE), mode=Mode.ACT).reason == "review_grant_required"
    )


def test_os_clipboard_sequence_check_and_conditional_restore():
    req = _req(private_available=False)
    calls: list[str] = []

    ok, reason, plan = ClipboardPort.transfer(
        req,
        mode=Mode.ACT,
        current_sequence=43,
        write_os=lambda: calls.append("os") or True,
    )
    assert ok is False
    assert reason == "clipboard_sequence_changed"
    assert plan.channel == TransferChannel.OS_CLIPBOARD
    assert calls == []

    ok2, reason2, plan2 = ClipboardPort.transfer(
        req,
        mode=Mode.ACT,
        current_sequence=42,
        write_os=lambda: calls.append("os") or True,
    )
    assert ok2 is True
    assert reason2 == "os_transfer_done"
    assert plan2.restore_allowed is True
    assert calls == ["os"]

    # Conditional restore refuses if user copied concurrently or write did not finish.
    assert ClipboardPort.should_restore(
        expected_sequence=42, current_sequence=42, owned_write_completed=True
    ) == (True, "restore_safe")
    assert ClipboardPort.should_restore(
        expected_sequence=42, current_sequence=43, owned_write_completed=True
    ) == (False, "clipboard_changed_concurrently")
    assert ClipboardPort.should_restore(
        expected_sequence=42, current_sequence=42, owned_write_completed=False
    ) == (False, "write_not_completed")
