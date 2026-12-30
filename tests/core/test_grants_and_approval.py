"""Cross-platform unit tests for P05-T02 trusted consent grants and review dialog."""

import os
from time import perf_counter_ns
from types import MappingProxyType

import pytest

from desktop_ui.approval import (
    ReviewDecision,
    ReviewRequest,
    build_qt_review_dialog_class,
    evaluate_review_response,
)
from runtime.contracts import ActionEnvelope
from runtime.grants import (
    MAX_GRANT_TTL_NS,
    EffectBinding,
    GrantStore,
    bind_effect,
)
from runtime.windows import OwnerKey


def _binding(*, destination: str = "notepad.exe", revision: int = 1, text: str = "hello") -> EffectBinding:
    env = ActionEnvelope(
        observation_id="obs1",
        goal_id="g1",
        kind="type_text",
        arguments=MappingProxyType({"target_id": "t1", "text": text, "mode": "insert"}),
        operation_id="op1",
    )
    return bind_effect(
        env,
        destination=destination,
        owner=OwnerKey(hwnd=100, pid=200, process_start_ms=10),
        target_revision=revision,
    )


def test_grant_is_single_use_and_rejects_replay():
    store = GrantStore()
    now = perf_counter_ns()
    binding = _binding()

    with pytest.raises(PermissionError):
        store.issue(binding, user_confirmed=False, now_ns=now)

    token = store.issue(binding, user_confirmed=True, ttl_ns=5_000_000_000, now_ns=now)
    assert store.active_count() == 1

    ok, reason = store.consume(token, binding, now_ns=now + 1_000_000)
    assert ok is True
    assert reason == "grant_consumed"
    assert store.active_count() == 0

    replayed, replay_reason = store.consume(token, binding, now_ns=now + 2_000_000)
    assert replayed is False
    assert replay_reason == "grant_missing_or_replayed"


def test_binding_drift_and_expiry_burn_grant():
    store = GrantStore()
    now = perf_counter_ns()
    binding = _binding(destination="draft.txt", revision=1, text="hello")

    with pytest.raises(ValueError):
        store.issue(binding, user_confirmed=True, ttl_ns=MAX_GRANT_TTL_NS + 1, now_ns=now)

    # Altered destination burns the token on first failed consume.
    tok_dest = store.issue(binding, user_confirmed=True, now_ns=now)
    ok, reason = store.consume(tok_dest, _binding(destination="other.txt", revision=1, text="hello"), now_ns=now)
    assert ok is False
    assert reason == "binding_mismatch"
    assert store.active_count() == 0

    # Altered payload text burns the token.
    tok_payload = store.issue(binding, user_confirmed=True, now_ns=now)
    ok, reason = store.consume(tok_payload, _binding(destination="draft.txt", revision=1, text="changed"), now_ns=now)
    assert ok is False
    assert reason == "binding_mismatch"

    # Altered target revision burns the token.
    tok_rev = store.issue(binding, user_confirmed=True, now_ns=now)
    ok, reason = store.consume(tok_rev, _binding(destination="draft.txt", revision=2, text="hello"), now_ns=now)
    assert ok is False
    assert reason == "binding_mismatch"

    # Expired grant is rejected and removed.
    tok_exp = store.issue(binding, user_confirmed=True, ttl_ns=1_000, now_ns=now)
    ok, reason = store.consume(tok_exp, binding, now_ns=now + 1_001)
    assert ok is False
    assert reason == "grant_expired"
    assert store.active_count() == 0


def test_revoke_helpers_clear_pending_grants():
    store = GrantStore()
    now = perf_counter_ns()
    b1 = _binding(destination="a.txt")
    t1 = store.issue(b1, user_confirmed=True, now_ns=now)
    assert store.revoke_for_owner(b1.owner) == 1
    assert store.consume(t1, b1, now_ns=now)[0] is False

    t2 = store.issue(b1, user_confirmed=True, now_ns=now)
    assert store.revoke_all() == 1
    assert store.consume(t2, b1, now_ns=now)[0] is False


def test_review_response_never_auto_approves():
    binding = _binding()
    changed = _binding(revision=2)
    req = ReviewRequest(binding=binding, title="Confirm action", summary="Type text once")

    assert evaluate_review_response(req, clicked_approve=False).decision == ReviewDecision.DECLINED
    assert evaluate_review_response(req, clicked_approve=True, timed_out=True).approved is False
    assert evaluate_review_response(req, clicked_approve=True, revoked=True).decision == ReviewDecision.REVOKED
    assert (
        evaluate_review_response(req, clicked_approve=True, current_binding=changed).decision
        == ReviewDecision.INVALIDATED
    )
    assert evaluate_review_response(req, clicked_approve=True, current_binding=binding).approved is True


def test_qt_review_dialog_defaults_to_decline_not_approve():
    pytest.importorskip("PySide6")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    dialog_cls = build_qt_review_dialog_class()
    req = ReviewRequest(binding=_binding(), title="Confirm", summary="Send test text", timeout_ms=5_000)
    dialog = dialog_cls(req)

    assert dialog.decline_button.isDefault() is True
    assert dialog.approve_button.isDefault() is False
    assert dialog.approve_button.autoDefault() is False

    # Simulate timeout without user approval.
    dialog._on_timeout()
    outcome = evaluate_review_response(
        req,
        clicked_approve=dialog._clicked_approve,
        timed_out=dialog._timed_out,
        revoked=dialog._revoked,
    )
    assert outcome.decision == ReviewDecision.TIMEOUT
    assert outcome.approved is False
    assert app is not None
