"""Cross-platform unit tests for P06-T03 EvidenceLedger and Verifier."""

import json
from time import perf_counter_ns
from types import MappingProxyType

import pytest

from runtime.contracts import ActionEnvelope, Evidence, PendingRequest, Verdict
from runtime.evidence import EvidenceLedger
from runtime.verify import ReadbackSnapshot, Verifier
from runtime.windows import OwnerKey


def _owner(hwnd: int = 10) -> OwnerKey:
    return OwnerKey(hwnd=hwnd, pid=200, process_start_ms=50)


def test_evidence_ledger_rejects_duplicates_and_bounds_size():
    ledger = EvidenceLedger(max_entries=2)
    e1 = Evidence("op1", "type_text", "pred1", "uia", 100, True)
    e2 = Evidence("op2", "type_text", "pred1", "uia", 110, True)
    e3 = Evidence("op3", "type_text", "pred1", "uia", 120, True)

    assert ledger.record("ev1", e1) == "ev1"
    with pytest.raises(ValueError):
        ledger.record("ev1", e1)
    ledger.record("ev2", e2)
    ledger.record("ev3", e3)
    assert len(ledger) == 2
    assert ledger.resolve("ev1") is None
    assert ledger.resolve("ev3") == e3


def test_verifier_matches_fresh_readback_and_integrates_with_verdict():
    req = PendingRequest(
        operation_id="op1",
        observation_id="obs1",
        goal_id="g1",
        predicate_id="pred1",
        known=lambda kind, name, ref: True,
        current=lambda: True,
    )
    env = ActionEnvelope(
        observation_id="obs1",
        goal_id="g1",
        kind="type_text",
        arguments=MappingProxyType({"target_id": "t1", "text": "hello", "mode": "insert"}),
        operation_id="op1",
    )
    admitted = req.issued_ns + 10
    now = perf_counter_ns() + 100
    readback_ns = admitted + 5
    if readback_ns > now:
        now = readback_ns + 5

    ledger = EvidenceLedger()
    verifier = Verifier(ledger)
    result = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="pred1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(
            owner=_owner(),
            document_id="doc-1",
            content="hello",
            source_ns=readback_ns,
            channel="uia_value_pattern",
        ),
        mode="exact",
        now_ns=now,
    )
    assert result.matched is True
    assert result.reason == "matched"
    assert ledger.resolve(result.evidence_id) == result.evidence

    # Confirm direct Verdict.validate compatibility using a real controller record.
    completed = admitted + 2
    payload = json.dumps({
        "operation_id": "op1",
        "kind": "type_text",
        "status": "VERIFIED",
        "receipt": {
            "backend": "UIA",
            "admitted_ns": admitted,
            "completed_ns": completed,
            "events_sent": 1,
        },
        "evidence_ids": [result.evidence_id],
        "error": None,
    }).encode("utf-8")
    verdict = Verdict.validate(payload, request=req, proposal=env, resolve=ledger.resolve)
    assert verdict.status == "VERIFIED"
    assert verdict.evidence_ids == (result.evidence_id,)


def test_verifier_rejects_stale_ack_password_and_mismatches():
    verifier = Verifier()
    admitted = 1_000
    now = 2_000

    # Stale readback taken at or before admission.
    stale = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(), "doc-1", "hello", admitted, "uia"),
        now_ns=now,
    )
    assert stale.matched is False
    assert stale.reason == "stale_or_invalid_readback"
    assert stale.evidence is None

    # Transport acknowledgement cannot substitute for readback.
    ack = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(), "doc-1", "hello", admitted + 10, "sendinput"),
        now_ns=now,
    )
    assert ack.matched is False
    assert ack.reason == "invalid_readback_channel"

    # Password field readback is always blocked.
    pw = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="secret",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(), "doc-1", "secret", admitted + 10, "uia", is_password=True),
        now_ns=now,
    )
    assert pw.matched is False
    assert pw.reason == "password_readback_blocked"

    # Wrong owner / document / content recorded with matched=False.
    wrong_owner = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(10),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(99), "doc-1", "hello", admitted + 10, "uia"),
        now_ns=now,
    )
    assert wrong_owner.matched is False
    assert wrong_owner.reason == "owner_mismatch"
    assert wrong_owner.evidence is not None and wrong_owner.evidence.matched is False

    wrong_doc = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(), "doc-2", "hello", admitted + 10, "uia"),
        now_ns=now,
    )
    assert wrong_doc.reason == "document_mismatch"

    contains = verifier.check(
        operation_id="op1",
        kind="type_text",
        predicate_id="p1",
        expected_owner=_owner(),
        expected_document_id="doc-1",
        expected_content="hello",
        admitted_ns=admitted,
        readback=ReadbackSnapshot(_owner(), "doc-1", "prefix hello suffix", admitted + 10, "uia"),
        mode="contains",
        now_ns=now,
    )
    assert contains.matched is True
