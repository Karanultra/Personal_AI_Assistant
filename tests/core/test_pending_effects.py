"""Windows DPAPI unit tests for P05-T05 pending-effect reservation and quarantine."""

import os
from pathlib import Path
from types import MappingProxyType

import pytest

from runtime.contracts import ActionEnvelope
from runtime.grants import EffectBinding, bind_effect
from runtime.windows import OwnerKey
from storage.pending import EffectStatus, PendingEffects, PendingStorageError

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Uses real Windows DPAPI storage")


def _binding(op_id: str, *, destination: str = "test@example.com", text: str = "Hi") -> EffectBinding:
    env = ActionEnvelope(
        observation_id="obs1",
        goal_id="g1",
        kind="type_text",
        arguments=MappingProxyType({"target_id": "t1", "text": text, "mode": "insert"}),
        operation_id=op_id,
    )
    return bind_effect(
        env,
        destination=destination,
        owner=OwnerKey(hwnd=50, pid=500, process_start_ms=100),
        target_revision=1,
    )


def test_storage_consent_is_mandatory(tmp_path: Path):
    with pytest.raises(PendingStorageError) as exc:
        PendingEffects(tmp_path / "ledger", storage_consent=False)
    assert exc.value.code == "storage-consent-required"

    ledger = PendingEffects(tmp_path / "ledger", storage_consent=True)
    with pytest.raises(PendingStorageError) as exc2:
        ledger.reserve(_binding("op1"), storage_consent=False)
    assert exc2.value.code == "storage-consent-required"


def test_interrupt_and_reopen_quarantines_and_blocks_replay(tmp_path: Path):
    root = tmp_path / "ledger"
    b1 = _binding("op1", destination="draft-room", text="hello world")
    ledger = PendingEffects(root, storage_consent=True)

    rec = ledger.reserve(b1, storage_consent=True, now_ns=100)
    assert rec.status == EffectStatus.RESERVED
    assert ledger.mark_admitted("op1", now_ns=110).status == EffectStatus.ADMITTED

    # Raw secret/text content must not appear in plaintext in the DPAPI blob.
    blob = ledger.ledger_path.read_bytes()
    assert b"hello world" not in blob
    assert b"draft-room" not in blob

    # Simulate restart / reopen on a brand new PendingEffects instance.
    reopened = PendingEffects(root, storage_consent=True)
    quarantined = reopened.quarantine_interrupted(now_ns=200)
    assert len(quarantined) == 1
    assert quarantined[0].status == EffectStatus.UNKNOWN
    assert quarantined[0].error_code == "interrupted-before-reconciliation"

    # Replaying the exact same effect with a brand new operation_id is blocked.
    b2 = _binding("op2", destination="draft-room", text="hello world")
    assert reopened.has_unresolved(b2) is True
    with pytest.raises(PendingStorageError) as exc:
        reopened.reserve(b2, storage_consent=True, now_ns=210)
    assert exc.value.code == "unresolved-effect-blocks-replay"


def test_reconcile_requires_proof_for_verified_and_blocks_reopen(tmp_path: Path):
    root = tmp_path / "ledger"
    ledger = PendingEffects(root, storage_consent=True)
    b1 = _binding("op1")
    ledger.reserve(b1, storage_consent=True, now_ns=100)

    with pytest.raises(PendingStorageError) as exc:
        ledger.reconcile("op1", status=EffectStatus.VERIFIED, external_ref="", now_ns=120)
    assert exc.value.code == "external-ref-required"

    verified = ledger.reconcile("op1", status=EffectStatus.VERIFIED, external_ref="msg-123", now_ns=130)
    assert verified.status == EffectStatus.VERIFIED
    assert verified.external_ref == "msg-123"

    with pytest.raises(PendingStorageError) as exc2:
        ledger.reconcile("op1", status=EffectStatus.CANCELLED, now_ns=140)
    assert exc2.value.code == "already-terminal"


def test_corrupt_ledger_fails_closed(tmp_path: Path):
    root = tmp_path / "ledger"
    root.mkdir(parents=True, exist_ok=True)
    (root / "pending_effects.v1.bin").write_bytes(b"corrupt-bytes")

    ledger = PendingEffects(root, storage_consent=True)
    with pytest.raises(PendingStorageError):
        ledger.reserve(_binding("op1"), storage_consent=True, now_ns=100)
