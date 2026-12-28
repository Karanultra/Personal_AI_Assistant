"""Offline validation only. Evidence comes from reading the checked-in schema."""

from dataclasses import replace
import json
from threading import Event
from time import perf_counter_ns

import pytest

from runtime.contracts import (
    ActionEnvelope, Evidence, MAX_PROPOSAL_BYTES, PendingRequest, ProposalBuffer, Verdict,
)
from scripts.check_contracts import review, schemas


def test_documented_proposal_and_result_pairs():
    assert review() == 29


def case():
    cancel = Event()
    predicates = {"schema"}
    request = PendingRequest("docs", "read", "audit", "schema",
                             lambda kind, name, ref: ref in predicates,
                             lambda: not cancel.is_set())
    payload = json.dumps(dict(observation_id="read", goal_id="audit",
                              action=dict(kind="verify", arguments=dict(predicate_id="schema")))).encode()
    return request, payload, cancel, predicates


def test_only_clean_final_chunks_emit_once():
    request, wire, cancel, _ = case()
    stream = ProposalBuffer(request, version=2)
    for b in wire:
        assert stream.feed(bytes([b]), complete=False) is None
    assert stream.feed(b"", complete=True).kind == "verify"
    with pytest.raises(ValueError):
        stream.feed(wire, complete=True)
    pending = ProposalBuffer(request, version=2)
    pending.feed(wire, complete=False)
    cancel.set()
    with pytest.raises(ValueError, match="Inactive"):
        pending.feed(b"", complete=True)
    cancel.clear()
    with pytest.raises(ValueError, match="closed"):
        pending.feed(wire, complete=True)


@pytest.mark.parametrize("suffix", [b"{}", b"\xff", b" " * MAX_PROPOSAL_BYTES])
def test_invalid_tail_never_reuses_valid_prefix(suffix):
    request, wire, _, _ = case()
    stream = ProposalBuffer(request, version=2)
    assert stream.feed(wire, complete=False) is None
    with pytest.raises(ValueError):
        stream.feed(suffix, complete=True)
    with pytest.raises(ValueError, match="closed"):
        stream.feed(wire, complete=True)


def read_schema():
    request, wire, cancel, predicates = case()
    proposal = ActionEnvelope.parse(wire, version=2, request=request, complete=True)
    admitted = perf_counter_ns()
    variants, kinds = schemas()
    completed = perf_counter_ns()
    matches = sorted(v["properties"]["kind"]["const"] for v in variants) == sorted(kinds)
    proof = Evidence("docs", "verify", "schema", "document", perf_counter_ns(), matches)
    ledger = {"check": proof}
    record = dict(operation_id="docs", kind="verify", status="VERIFIED",
                  receipt=dict(backend="OBSERVATION", admitted_ns=admitted,
                               completed_ns=completed, events_sent=0),
                  evidence_ids=["check"], error=None)

    def validate(data=None, resolve=ledger.get):
        return Verdict.validate(data if data is not None else json.dumps(record).encode(),
                                proposal=proposal, request=request, resolve=resolve)

    return validate, record, ledger, cancel, predicates


def test_readback_then_invalidation():
    validate, _, _, _, predicates = read_schema()
    assert validate().evidence_ids == ("check",)
    predicates.clear()
    with pytest.raises(ValueError, match="reference"):
        validate()


@pytest.mark.parametrize("change", [
    dict(status="SUCCESS"), dict(kind="stop"), dict(operation_id="different"),
    dict(approved=True), dict(evidence_ids=[]), dict(evidence_ids=[" "]),
    dict(evidence_ids=["absent"]), dict(evidence_ids=["check", "check"]),
    dict(evidence_ids=["check"] * 41), dict(error=dict(stage="read", code="io", raw_message="")),
])
def test_invalid_results(change):
    validate, record, *_ = read_schema()
    record.update(change)
    with pytest.raises(ValueError):
        validate()


@pytest.mark.parametrize("change", [
    dict(backend="unknown"), dict(events_sent=True), dict(events_sent=-1),
    dict(events_sent=8193), dict(approved=True), dict(completed_ns=None),
    dict(completed_ns=0), dict(admitted_ns=0), dict(admitted_ns=2**53),
])
def test_invalid_receipts(change):
    validate, record, *_ = read_schema()
    record["receipt"].update(change)
    with pytest.raises(ValueError):
        validate()


@pytest.mark.parametrize("change", [
    dict(operation_id="other"), dict(kind="stop"), dict(predicate_id="wrong"),
    dict(source_ns=0), dict(source_ns=2**63), dict(channel=""), dict(matched=False),
])
def test_foreign_stale_or_negative_evidence(change):
    validate, _, ledger, *_ = read_schema()
    ledger["check"] = replace(ledger["check"], **change)
    with pytest.raises(ValueError, match="evidence"):
        validate()


def test_revoke_during_evidence_lookup():
    validate, _, ledger, cancel, _ = read_schema()

    def lookup(ref):
        cancel.set()
        return ledger[ref]

    with pytest.raises(ValueError, match="Inactive"):
        validate(resolve=lookup)


def test_no_coercion_or_leakage_in_local_error():
    validate, record, *_ = read_schema()
    record.update(status="FAILED", error=dict(stage="parse", code="bad", raw_message="local detail"))
    result = validate()
    assert result.error.raw_message == "local detail"
    assert "local detail" not in repr(result) + repr(result.error)
    record["error"]["extra"] = 1
    with pytest.raises(ValueError) as exc:
        validate()
    assert "local detail" not in str(exc.value)
    with pytest.raises(ValueError):
        validate(b'{"status":"VERIFIED","status":"BLOCKED"}')


def test_observation_cannot_prove_delivery():
    validate, record, ledger, *_ = read_schema()
    request, _, _, _ = case()
    wire = dict(observation_id="read", goal_id="audit",
                action=dict(kind="click", arguments=dict(target_id="schema")))
    proposal = ActionEnvelope.parse(json.dumps(wire).encode(), version=2, request=request, complete=True)
    record.update(kind="click", receipt=None)
    with pytest.raises(ValueError, match="Missing delivery"):
        Verdict.validate(json.dumps(record).encode(), request=request, proposal=proposal, resolve=ledger.get)
