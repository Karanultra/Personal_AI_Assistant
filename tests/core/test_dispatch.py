"""Cross-platform unit tests for P06-T01 Dispatcher admission gate."""

import os
from pathlib import Path
from time import perf_counter_ns
from types import MappingProxyType

import pytest

from automation.models import ControlDescriptor, Rect, SnapshotResult, WindowIdentity
from runtime.contracts import ActionEnvelope
from runtime.dispatch import (
    Dispatcher,
    DispatchStatus,
    InputOutcome,
    TargetCheck,
)
from runtime.grants import GrantStore, bind_effect
from runtime.interrupt import HotkeyStatus, InterruptManager
from runtime.policy import Mode, PolicyContext
from runtime.windows import OwnerKey, WindowIndex
from storage.pending import EffectStatus, PendingEffects


class _RecordingPort:
    def __init__(self, outcome: InputOutcome | None = None, *, raise_err: bool = False) -> None:
        self.calls: list[tuple[ActionEnvelope, object]] = []
        self.outcome = outcome or InputOutcome(applied=True, external_ref="ref-1")
        self.raise_err = raise_err

    def apply(self, envelope, binding):
        self.calls.append((envelope, binding))
        if self.raise_err:
            raise RuntimeError("transport dropped")
        return self.outcome


def _setup(tmp_path: Path, *, kind: str = "type_text", op_id: str = "op1", with_pending: bool = False):
    win = WindowIdentity(hwnd=101, pid=202, process_start_ms=50, title="Notepad")
    ctrl = ControlDescriptor(
        local_id="obs1:0",
        hwnd=win.hwnd,
        pid=win.pid,
        process_start_ms=win.process_start_ms,
        control_type="Edit",
        name="Editor",
        automation_id="ed",
        class_name="Edit",
        rect=Rect(10, 10, 300, 200),
        enabled=True,
        offscreen=False,
        is_password=False,
    )
    snap = SnapshotResult("obs1", perf_counter_ns(), win, win, (ctrl,))
    index = WindowIndex()
    rev = index.register_snapshot(snap)
    owner = OwnerKey(win.hwnd, win.pid, win.process_start_ms)

    args = (
        {"target_id": "t1", "text": "hello", "mode": "insert"}
        if kind == "type_text"
        else {"direction": "upload", "item_id": "i1", "endpoint_id": "e1"}
    )
    env = ActionEnvelope(
        observation_id="obs1",
        goal_id="g1",
        kind=kind,
        arguments=MappingProxyType(args),
        operation_id=op_id,
    )
    binding = bind_effect(env, destination="notepad.exe", owner=owner, target_revision=rev)
    interrupts = InterruptManager(
        hotkeys=HotkeyStatus(activation_registered=True, emergency_registered=True, visible_stop_available=True)
    )
    grants = GrantStore()
    pending = PendingEffects(tmp_path / "ledger", storage_consent=True) if with_pending else None
    ctx = PolicyContext(mode=Mode.ACT, live_healthy=True, scope_valid=True, fresh_evidence=True)
    return index, interrupts, grants, pending, env, binding, ctrl.local_id, owner, ctx


def test_default_input_port_blocks_with_zero_authority(tmp_path: Path):
    index, interrupts, grants, _, env, binding, cid, owner, ctx = _setup(tmp_path)
    dispatcher = Dispatcher(index=index, interrupts=interrupts, grants=grants)
    res = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=interrupts.gate.epoch,
        context=ctx,
        check_target=lambda: TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
    )
    assert res.status == DispatchStatus.BLOCKED
    assert res.reason == "input_authority_disabled"
    assert res.admitted is False


def test_mismatched_focus_occlusion_and_integrity_block_dispatch(tmp_path: Path):
    index, interrupts, grants, _, env, binding, cid, owner, ctx = _setup(tmp_path)
    port = _RecordingPort()
    dispatcher = Dispatcher(index=index, interrupts=interrupts, grants=grants, input_port=port)
    other = OwnerKey(999, 888, 1)

    for check, expected_reason in (
        (TargetCheck(focus_owner=other, occluded=False, integrity_allowed=True), "focus_mismatch"),
        (TargetCheck(focus_owner=owner, occluded=True, integrity_allowed=True), "target_occluded"),
        (TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=False), "integrity_blocked"),
        (TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True, is_password=True), "password_field_blocked"),
    ):
        res = dispatcher.commit(
            env,
            binding=binding,
            control_id=cid,
            issued_epoch=interrupts.gate.epoch,
            context=ctx,
            check_target=lambda c=check: c,
        )
        assert res.status == DispatchStatus.BLOCKED
        assert res.reason == expected_reason
    assert port.calls == []


def test_last_moment_focus_drift_cancels_after_first_check(tmp_path: Path):
    index, interrupts, grants, _, env, binding, cid, owner, ctx = _setup(tmp_path)
    port = _RecordingPort()
    dispatcher = Dispatcher(index=index, interrupts=interrupts, grants=grants, input_port=port)
    other = OwnerKey(777, 888, 1)
    checks = iter([
        TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
        TargetCheck(focus_owner=other, occluded=False, integrity_allowed=True),
    ])
    res = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=interrupts.gate.epoch,
        context=ctx,
        check_target=lambda: next(checks),
    )
    assert res.status == DispatchStatus.BLOCKED
    assert res.reason == "focus_mismatch"
    assert port.calls == []


def test_stale_epoch_and_guide_mode_block_dispatch(tmp_path: Path):
    index, interrupts, grants, _, env, binding, cid, owner, ctx = _setup(tmp_path)
    port = _RecordingPort()
    dispatcher = Dispatcher(index=index, interrupts=interrupts, grants=grants, input_port=port)

    guide_ctx = PolicyContext(mode=Mode.GUIDE, live_healthy=True, scope_valid=True, fresh_evidence=True)
    res_guide = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=interrupts.gate.epoch,
        context=guide_ctx,
        check_target=lambda: TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
    )
    assert res_guide.reason == "mode_guide_forbids_mutation"

    old_epoch = interrupts.gate.epoch
    interrupts.stop("user_stop")
    res_stop = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=old_epoch,
        context=ctx,
        check_target=lambda: TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
    )
    assert res_stop.status == DispatchStatus.CANCELLED
    assert res_stop.reason == "stale_epoch"
    assert port.calls == []


@pytest.mark.skipif(os.name != "nt", reason="Uses real Windows DPAPI PendingEffects ledger")
def test_consequential_exception_quarantines_and_blocks_replay(tmp_path: Path):
    index, interrupts, grants, pending, env, binding, cid, owner, _ = _setup(
        tmp_path, kind="transfer_file", op_id="op-upload-1", with_pending=True
    )
    assert pending is not None
    port = _RecordingPort(raise_err=True)
    dispatcher = Dispatcher(
        index=index,
        interrupts=interrupts,
        grants=grants,
        pending=pending,
        input_port=port,
    )
    now = perf_counter_ns()
    token = grants.issue(binding, user_confirmed=True, now_ns=now)
    ctx = PolicyContext(
        mode=Mode.ACT,
        live_healthy=True,
        scope_valid=True,
        fresh_evidence=True,
        reviewed_grant_valid=True,
    )
    res = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=interrupts.gate.epoch,
        context=ctx,
        check_target=lambda: TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
        grant_token=token,
        storage_consent=True,
        now_ns=now,
    )
    assert res.status == DispatchStatus.UNKNOWN
    assert res.admitted is True
    assert len(port.calls) == 1
    rec = pending.get("op-upload-1")
    assert rec is not None
    assert rec.status == EffectStatus.UNKNOWN

    # Replay with a fresh grant must stay blocked by the quarantined ledger entry.
    tok2 = grants.issue(binding, user_confirmed=True, now_ns=now + 10)
    res2 = dispatcher.commit(
        env,
        binding=binding,
        control_id=cid,
        issued_epoch=interrupts.gate.epoch,
        context=ctx,
        check_target=lambda: TargetCheck(focus_owner=owner, occluded=False, integrity_allowed=True),
        grant_token=tok2,
        storage_consent=True,
        now_ns=now + 10,
    )
    assert res2.status == DispatchStatus.BLOCKED
    assert len(port.calls) == 1
