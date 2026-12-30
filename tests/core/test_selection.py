"""Cross-platform unit tests for P06-T04 SelectionPort."""

from time import perf_counter_ns

import pytest

from automation.models import ControlDescriptor, Rect, SnapshotResult, WindowIdentity
from runtime.policy import Mode
from runtime.selection import (
    PointerPurpose,
    SelectionBinding,
    SelectionObservation,
    SelectionPort,
    TextRange,
    text_digest,
)
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex


def _setup(text: str = "hello world", *, purpose: PointerPurpose = PointerPurpose.ANNOTATION):
    win = WindowIdentity(hwnd=301, pid=402, process_start_ms=25, title="Editor")
    ctrl = ControlDescriptor(
        local_id="obs1:0",
        hwnd=win.hwnd,
        pid=win.pid,
        process_start_ms=win.process_start_ms,
        control_type="Document",
        name="Doc",
        automation_id="doc",
        class_name="Edit",
        rect=Rect(0, 0, 400, 300),
        enabled=True,
        offscreen=False,
        is_password=False,
    )
    snap = SnapshotResult("obs1", perf_counter_ns(), win, win, (ctrl,))
    index = WindowIndex()
    rev = index.register_snapshot(snap)
    owner = OwnerKey(win.hwnd, win.pid, win.process_start_ms)
    binding = SelectionBinding(
        owner=owner,
        control_id=ctrl.local_id,
        observation_id=snap.observation_id,
        target_revision=rev,
        source_range=TextRange(start=0, end=len(text), expected_digest=text_digest(text)),
        purpose=purpose,
    )
    return index, binding


def test_annotation_vs_physical_hover_mode_separation():
    index, ann_binding = _setup(purpose=PointerPurpose.ANNOTATION)
    now = perf_counter_ns()
    assert SelectionPort.resolve(ann_binding, index=index, mode=Mode.GUIDE, source_ns=now, now_ns=now) == (
        True,
        "resolved",
    )

    _, hover_binding = _setup(purpose=PointerPurpose.PHYSICAL_HOVER)
    assert SelectionPort.resolve(hover_binding, index=index, mode=Mode.GUIDE, source_ns=now, now_ns=now) == (
        False,
        "mode_forbids_physical_hover",
    )
    assert SelectionPort.resolve(hover_binding, index=index, mode=Mode.ACT, source_ns=now, now_ns=now) == (
        True,
        "resolved",
    )

    # Window layout change immediately invalidates resolution.
    index.invalidate(hover_binding.owner.hwnd, InvalidationReason.LAYOUT)
    assert SelectionPort.resolve(hover_binding, index=index, mode=Mode.ACT, source_ns=now, now_ns=now) == (
        False,
        "control_invalidated",
    )


def test_verify_enforces_freshness_identity_offsets_digest_and_password():
    with pytest.raises(ValueError):
        TextRange(start=5, end=2, expected_digest=text_digest("abc"))

    _, binding = _setup("target text")
    admitted = 1_000
    now = 2_000

    good = SelectionObservation(
        owner=binding.owner,
        control_id=binding.control_id,
        observation_id=binding.observation_id,
        target_revision=binding.target_revision,
        selected_start=0,
        selected_end=len("target text"),
        selected_text="target text",
        source_ns=1_200,
    )
    assert SelectionPort.verify(binding, good, admitted_ns=admitted, now_ns=now) == (True, "selection_verified")

    stale = SelectionObservation(
        binding.owner, binding.control_id, binding.observation_id, binding.target_revision,
        0, len("target text"), "target text", admitted,
    )
    assert SelectionPort.verify(binding, stale, admitted_ns=admitted, now_ns=now) == (
        False,
        "stale_or_invalid_observation",
    )

    pw = SelectionObservation(
        binding.owner, binding.control_id, binding.observation_id, binding.target_revision,
        0, len("target text"), "target text", 1_200, is_password=True,
    )
    assert SelectionPort.verify(binding, pw, admitted_ns=admitted, now_ns=now) == (
        False,
        "password_field_blocked",
    )

    moved_rev = SelectionObservation(
        binding.owner, binding.control_id, binding.observation_id, binding.target_revision + 1,
        0, len("target text"), "target text", 1_200,
    )
    assert SelectionPort.verify(binding, moved_rev, admitted_ns=admitted, now_ns=now) == (
        False,
        "identity_or_revision_mismatch",
    )

    wrong_range = SelectionObservation(
        binding.owner, binding.control_id, binding.observation_id, binding.target_revision,
        1, len("target text"), "target text", 1_200,
    )
    assert SelectionPort.verify(binding, wrong_range, admitted_ns=admitted, now_ns=now) == (
        False,
        "range_mismatch",
    )

    wrong_text = SelectionObservation(
        binding.owner, binding.control_id, binding.observation_id, binding.target_revision,
        0, len("target text"), "other  text", 1_200,
    )
    assert SelectionPort.verify(binding, wrong_text, admitted_ns=admitted, now_ns=now) == (
        False,
        "text_digest_mismatch",
    )
