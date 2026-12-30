"""Cross-platform unit tests for P05-T01 mandatory fail-closed Policy gate."""

from types import MappingProxyType

from runtime.contracts import _FIELDS, ActionEnvelope
from runtime.policy import (
    EffectClass,
    Mode,
    Policy,
    PolicyContext,
    PolicyDecisionKind,
    normalize_chord,
)


def _env(kind: str, **args) -> ActionEnvelope:
    return ActionEnvelope(
        observation_id="obs1",
        goal_id="goal1",
        kind=kind,
        arguments=MappingProxyType(args),
        operation_id="op1",
    )


def _act_ctx(**overrides) -> PolicyContext:
    data = {
        "mode": Mode.ACT,
        "live_healthy": True,
        "scope_valid": True,
        "fresh_evidence": True,
        "mutations_used": 0,
        "elapsed_seconds": 1.0,
    }
    data.update(overrides)
    return PolicyContext(**data)


def test_every_contract_action_kind_is_explicitly_classified():
    sample_args = {
        "point": {"target_id": "t1", "message": "Here"},
        "click": {"target_id": "t1"},
        "double_click": {"target_id": "t1"},
        "right_click": {"target_id": "t1"},
        "type_text": {"target_id": "t1", "text": "hi", "mode": "insert"},
        "scroll": {"target_id": "t1", "axis": "vertical", "steps": 1},
        "press_key": {"target_id": "t1", "key": "TAB"},
        "hotkey": {"target_id": "t1", "chord_id": "ctrl+a"},
        "drag_and_drop": {"source_id": "t1", "destination_id": "t2", "duration_ms": 200},
        "open_application": {"application_id": "notepad"},
        "switch_window": {"window_id": "w1"},
        "wait": {"predicate_id": "p1", "maximum_ms": 100},
        "verify": {"predicate_id": "p1"},
        "request_confirmation": {"candidate_id": "c1"},
        "complete_task": {"goal_ids": ("g1",)},
        "stop": {"reason": "user_stop"},
        "move_pointer": {"target_id": "t1"},
        "select_text": {"target_id": "t1", "range_id": "r1"},
        "clipboard": {"operation": "copy", "target_id": "t1", "transfer_id": "tr1"},
        "close_application": {"application_id": "notepad", "window_id": "w1"},
        "manage_window": {"window_id": "w1", "operation": "move", "layout_id": "l1"},
        "manage_tab": {"operation": "switch", "context_id": "c1", "subject_id": "s1"},
        "inspect_screen": {"scope_id": "sc1"},
        "find_element": {"scope_id": "sc1", "query_id": "q1"},
        "clarify": {"question_id": "q1"},
        "manage_file": {"operation": "search", "item_id": "i1", "plan_id": "p1"},
        "navigate": {"tab_id": "tb1", "destination_id": "d1"},
        "transfer_file": {"direction": "upload", "item_id": "i1", "endpoint_id": "e1"},
        "system_control": {"control_id": "c1", "operation": "inspect", "request_id": "r1"},
    }
    assert set(sample_args) == set(_FIELDS)
    ctx = _act_ctx()
    for kind, args in sample_args.items():
        result = Policy.assess(_env(kind, **args), ctx)
        assert result.effect != EffectClass.BLOCKED, f"{kind} unexpectedly blocked: {result}"


def test_non_envelope_and_unknown_actions_are_denied():
    ctx = _act_ctx()
    for bad in ({"tool": "send_whatsapp_message"}, "delete_file", None):
        result = Policy.assess(bad, ctx)
        assert result.decision == PolicyDecisionKind.DENY
        assert result.effect == EffectClass.BLOCKED
        assert result.permitted is False

    unknown = _env("legacy_shell_exec", confirmed=True)
    result = Policy.assess(unknown, ctx)
    assert result.decision == PolicyDecisionKind.DENY
    assert result.effect == EffectClass.BLOCKED
    assert result.permitted is False


def test_guide_and_idle_modes_forbid_mutations():
    for mode in (Mode.IDLE, Mode.GUIDE):
        ctx = PolicyContext(mode=mode, live_healthy=True, scope_valid=True, fresh_evidence=True)
        ro = Policy.assess(_env("point", target_id="t1", message="Look"), ctx)
        assert ro.decision == PolicyDecisionKind.ALLOW_READ_ONLY
        assert ro.permitted is True

        mut = Policy.assess(_env("click", target_id="t1"), ctx)
        assert mut.decision == PolicyDecisionKind.REQUIRE_ACT_MODE
        assert mut.permitted is False


def test_stop_protected_desktop_and_password_block_actions():
    stop_env = _env("stop", reason="cancel")
    assert Policy.assess(stop_env, _act_ctx(stop_active=True, protected_desktop=True)).permitted is True

    click = _env("click", target_id="t1")
    assert Policy.assess(click, _act_ctx(stop_active=True)).reason == "stop_active"
    assert Policy.assess(click, _act_ctx(protected_desktop=True)).reason == "protected_desktop"
    assert Policy.assess(click, _act_ctx(target_is_password=True)).reason == "password_field_blocked"

    clip = _env("clipboard", operation="copy", target_id="t1", transfer_id="tr1")
    assert Policy.assess(clip, _act_ctx(target_is_password=True)).decision == PolicyDecisionKind.DENY


def test_preconditions_and_budgets_are_enforced():
    click = _env("click", target_id="t1")
    assert Policy.assess(click, _act_ctx(live_healthy=False)).reason == "live_route_unhealthy"
    assert Policy.assess(click, _act_ctx(scope_valid=False)).reason == "scope_invalid"
    assert Policy.assess(click, _act_ctx(fresh_evidence=False)).reason == "stale_evidence"
    assert Policy.assess(click, _act_ctx(mutations_used=40)).reason == "mutation_budget_exhausted"
    assert Policy.assess(click, _act_ctx(elapsed_seconds=600.0)).reason == "task_budget_exhausted"
    assert Policy.assess(click, _act_ctx(elapsed_seconds=float("nan"))).reason == "task_budget_exhausted"
    assert Policy.assess(click, _act_ctx(mutations_used=True)).reason == "mutation_budget_exhausted"


def test_shortcut_equivalents_and_consequential_grants():
    assert normalize_chord("Shift + Ctrl + Delete") == "ctrl+shift+delete"

    # Unknown and dangerous chords are unconditionally blocked.
    for chord in ("win+r", "ctrl+alt+del", "shift+delete", "ctrl+shift+esc", "win+l", "ctrl+alt+mystery"):
        res = Policy.assess(_env("hotkey", target_id="t1", chord_id=chord), _act_ctx(reviewed_grant_valid=True))
        assert res.decision == PolicyDecisionKind.DENY
        assert res.effect == EffectClass.BLOCKED

    # Consequential shortcut equivalents and keys require explicit local review grant.
    for env in (
        _env("hotkey", target_id="t1", chord_id="alt+f4"),
        _env("hotkey", target_id="t1", chord_id="ctrl+w"),
        _env("hotkey", target_id="t1", chord_id="ctrl+enter"),
        _env("hotkey", target_id="t1", chord_id="ctrl+s"),
        _env("hotkey", target_id="t1", chord_id="ctrl+v"),
        _env("press_key", target_id="t1", key="ENTER"),
        _env("press_key", target_id="t1", key="DELETE"),
        _env("transfer_file", direction="upload", item_id="i1", endpoint_id="e1"),
        _env("manage_file", operation="recycle", item_id="i1", plan_id="p1"),
        _env("manage_tab", operation="close", context_id="c1", subject_id="s1"),
        _env("close_application", application_id="notepad", window_id="w1"),
    ):
        denied = Policy.assess(env, _act_ctx(reviewed_grant_valid=False))
        assert denied.decision == PolicyDecisionKind.REQUIRE_REVIEW
        assert denied.permitted is False

        allowed = Policy.assess(env, _act_ctx(reviewed_grant_valid=True))
        assert allowed.decision == PolicyDecisionKind.ALLOW_WITH_GRANT
        assert allowed.permitted is True


def test_target_consequence_elevation_is_monotonic():
    click = _env("click", target_id="send_btn")
    elevated = Policy.assess(click, _act_ctx(target_consequence=EffectClass.CONSEQUENTIAL))
    assert elevated.decision == PolicyDecisionKind.REQUIRE_REVIEW
    assert elevated.permitted is False

    # Caller cannot downgrade a consequential action to reversible.
    delete_key = _env("press_key", target_id="item1", key="DELETE")
    still_review = Policy.assess(delete_key, _act_ctx(target_consequence=EffectClass.REVERSIBLE))
    assert still_review.decision == PolicyDecisionKind.REQUIRE_REVIEW
    assert still_review.effect == EffectClass.CONSEQUENTIAL
