"""Post-delivery editor content and identity verifier (P06-T03 / #55).

Compares fresh independent readback against expected owner identity, active
document ID, and target content after input delivery. Rejects stale readback,
wrong windows, password-masked fields, and transport acknowledgements. Records
immutable runtime.contracts.Evidence entries in EvidenceLedger.
"""

from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter_ns
from typing import Literal
from uuid import uuid4

from runtime.contracts import Evidence
from runtime.evidence import EvidenceLedger
from runtime.windows import OwnerKey

MatchMode = Literal["exact", "contains", "replace_selection"]

# Transport acknowledgements can never substitute for independent readback.
_FORBIDDEN_CHANNELS = frozenset({"ack", "transport", "sendinput", "dispatch", "model"})


@dataclass(frozen=True, slots=True)
class ReadbackSnapshot:
    """Fresh independent state read from the target control after delivery."""

    owner: OwnerKey
    document_id: str
    content: str
    source_ns: int
    channel: str
    is_password: bool = False


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """Outcome of one Verifier.check evaluation."""

    matched: bool
    reason: str
    evidence_id: str
    evidence: Evidence | None


class Verifier:
    """Verifies post-delivery editor content and records immutable Evidence."""

    def __init__(self, ledger: EvidenceLedger | None = None) -> None:
        self.ledger = ledger if ledger is not None else EvidenceLedger()

    def check(
        self,
        *,
        operation_id: str,
        kind: str,
        predicate_id: str,
        expected_owner: OwnerKey,
        expected_document_id: str,
        expected_content: str,
        admitted_ns: int,
        readback: ReadbackSnapshot,
        mode: MatchMode = "exact",
        evidence_id: str | None = None,
        now_ns: int | None = None,
    ) -> VerificationResult:
        """Compare fresh readback against expectation and record an Evidence entry."""
        if not isinstance(expected_owner, OwnerKey):
            raise TypeError("expected_owner must be an OwnerKey")
        if not isinstance(readback, ReadbackSnapshot):
            raise TypeError("readback must be a ReadbackSnapshot")
        if type(expected_document_id) is not str or not expected_document_id.strip():
            raise ValueError("expected_document_id must be a non-empty string")
        if type(expected_content) is not str:
            raise TypeError("expected_content must be a string")
        if type(admitted_ns) is not int or admitted_ns <= 0:
            raise ValueError("admitted_ns must be a positive integer")
        if mode not in ("exact", "contains", "replace_selection"):
            raise ValueError(f"Unsupported match mode: {mode!r}")

        now = perf_counter_ns() if now_ns is None else now_ns
        channel = (readback.channel or "").strip()
        ev_id = evidence_id.strip() if type(evidence_id) is str and evidence_id.strip() else f"ev-{uuid4().hex}"

        def _finish(matched: bool, reason: str, *, record_evidence: bool) -> VerificationResult:
            if not record_evidence:
                return VerificationResult(matched=False, reason=reason, evidence_id="", evidence=None)
            ev = Evidence(
                operation_id=operation_id,
                kind=kind,
                predicate_id=predicate_id,
                channel=channel,
                source_ns=readback.source_ns,
                matched=matched,
            )
            self.ledger.record(ev_id, ev)
            return VerificationResult(matched=matched, reason=reason, evidence_id=ev_id, evidence=ev)

        if not channel or channel.lower() in _FORBIDDEN_CHANNELS:
            return _finish(False, "invalid_readback_channel", record_evidence=False)
        if readback.is_password is True:
            return _finish(False, "password_readback_blocked", record_evidence=False)
        if type(readback.source_ns) is not int or readback.source_ns <= admitted_ns or readback.source_ns > now:
            return _finish(False, "stale_or_invalid_readback", record_evidence=False)
        if readback.owner != expected_owner:
            return _finish(False, "owner_mismatch", record_evidence=True)
        if readback.document_id != expected_document_id:
            return _finish(False, "document_mismatch", record_evidence=True)

        if mode in ("exact", "replace_selection"):
            matched = readback.content == expected_content
        else:
            matched = expected_content in readback.content
        return _finish(matched, "matched" if matched else "content_mismatch", record_evidence=True)
