"""Cross-platform unit tests for P05-T03 emergency StopGate and InterruptManager."""

from types import MappingProxyType

from runtime.contracts import ActionEnvelope
from runtime.grants import GrantStore, bind_effect
from runtime.interrupt import (
    HotkeyStatus,
    InputOrigin,
    InterruptManager,
    InterruptState,
    StopGate,
)
from runtime.windows import OwnerKey


def _sample_binding():
    env = ActionEnvelope(
        observation_id="obs1",
        goal_id="g1",
        kind="click",
        arguments=MappingProxyType({"target_id": "t1"}),
        operation_id="op1",
    )
    return bind_effect(
        env,
        destination="notepad.exe",
        owner=OwnerKey(hwnd=10, pid=20, process_start_ms=100),
        target_revision=1,
    )


def test_stop_gate_revokes_epoch_before_hooks_and_preserves_first_reason():
    gate = StopGate()
    observed = []
    grants = GrantStore()
    binding = _sample_binding()
    token = grants.issue(binding, user_confirmed=True)

    gate.on_revoke(lambda: observed.append(("stopped", gate.stopped, gate.epoch)))
    gate.on_revoke(lambda: (_ for _ in ()).throw(RuntimeError("hook boom")))
    gate.on_revoke(grants.revoke_all)

    start_epoch = gate.epoch
    assert gate.is_current(start_epoch) is True

    new_epoch = gate.revoke("emergency_hotkey", now_ns=500)
    assert new_epoch > start_epoch
    assert gate.is_current(start_epoch) is False
    assert gate.is_current(new_epoch) is False
    assert observed == [("stopped", True, new_epoch)]
    assert grants.consume(token, binding)[0] is False
    assert len(gate.hook_errors) == 1

    # Repeated revoke keeps the original reason and timestamp.
    gate.revoke("second_call", now_ns=999)
    assert gate.stop_reason == "emergency_hotkey"
    assert gate.stopped_at_ns == 500


def test_pause_resume_and_terminal_stop_lifecycle():
    mgr = InterruptManager(
        hotkeys=HotkeyStatus(activation_registered=True, emergency_registered=True, visible_stop_available=True)
    )
    issued = mgr.gate.epoch
    assert mgr.act_permitted() is True
    assert mgr.check_reply_epoch(issued) is True

    mgr.pause("user_pause")
    assert mgr.state == InterruptState.PAUSED
    assert mgr.act_permitted() is False
    assert mgr.check_reply_epoch(issued) is False

    # Resume requires both explicit request and fresh evidence.
    assert mgr.resume(explicit_user_request=False, fresh_evidence=True) == (False, "explicit_resume_required")
    assert mgr.resume(explicit_user_request=True, fresh_evidence=False) == (False, "fresh_evidence_required")
    assert mgr.resume(explicit_user_request=True, fresh_evidence=True) == (True, "resumed")
    assert mgr.state == InterruptState.ACTIVE

    # Stop is terminal; cannot resume.
    old_epoch = mgr.gate.epoch
    mgr.stop("visible_stop")
    assert mgr.state == InterruptState.STOPPED
    assert mgr.check_reply_epoch(old_epoch) is False
    assert mgr.resume(explicit_user_request=True, fresh_evidence=True) == (False, "stopped_is_terminal")


def test_own_vs_physical_and_unknown_input_separation():
    mgr = InterruptManager()
    mgr.mark_agent_event("evt-1")
    paused, reason = mgr.record_input(InputOrigin.AGENT_OWNED, event_id="evt-1")
    assert paused is False
    assert reason == "agent_owned_ignored"
    assert mgr.state == InterruptState.ACTIVE

    # Untracked "agent" event pauses fail-closed.
    paused, reason = mgr.record_input(InputOrigin.AGENT_OWNED, event_id="untracked")
    assert paused is True
    assert reason == "paused_untracked_input"
    assert mgr.state == InterruptState.PAUSED

    mgr.resume(explicit_user_request=True, fresh_evidence=True)
    paused, reason = mgr.record_input(InputOrigin.PHYSICAL_USER)
    assert paused is True
    assert reason == "paused_for_takeover"
    assert mgr.state == InterruptState.PAUSED

    mgr.resume(explicit_user_request=True, fresh_evidence=True)
    paused, reason = mgr.record_input(InputOrigin.UNKNOWN)
    assert paused is True
    assert reason == "paused_unknown_origin"


def test_hotkey_conflict_disables_act_per_d09():
    conflict = HotkeyStatus(
        activation_registered=False,
        emergency_registered=False,
        visible_stop_available=True,
        conflict_detail="Ctrl+Alt+Q already registered",
    )
    mgr = InterruptManager(hotkeys=conflict)
    assert conflict.act_allowed is False
    assert conflict.guide_warning_required is True
    assert conflict.guide_allowed is True
    assert conflict.taskbar_fallback_required is True
    assert mgr.act_permitted() is False

    # Even with emergency hotkey registered, missing visible Stop blocks Act and Guide.
    no_stop = HotkeyStatus(emergency_registered=True, visible_stop_available=False)
    mgr.update_hotkeys(no_stop)
    assert no_stop.act_allowed is False
    assert no_stop.guide_allowed is False
    assert mgr.act_permitted() is False
