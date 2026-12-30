"""Single-use trusted consent grant store (P05-T02 / #49).

Issues short-lived, single-use grants (maximum 60 s monotonic expiry) bound to
one exact ActionEnvelope payload, destination, window identity, observation, and
target revision. Contains zero Qt, COM, network, legacy, or input dependencies.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from time import perf_counter_ns

from runtime.contracts import ActionEnvelope
from runtime.windows import OwnerKey

MAX_GRANT_TTL_NS = 60_000_000_000  # 60 seconds hard cap


def canonical_payload_digest(arguments: object) -> str:
    """Compute a deterministic SHA-256 hex digest of an ActionEnvelope's arguments."""
    normalized: object = dict(arguments.items()) if isinstance(arguments, Mapping) else arguments
    encoded = json.dumps(
        normalized,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class EffectBinding:
    """Immutable identity of the single consequential effect being reviewed."""

    operation_id: str
    kind: str
    payload_digest: str
    destination: str
    owner: OwnerKey
    observation_id: str
    target_revision: int


def bind_effect(
    envelope: ActionEnvelope,
    *,
    destination: str,
    owner: OwnerKey,
    target_revision: int,
) -> EffectBinding:
    """Build an EffectBinding from a validated ActionEnvelope and local owner state."""
    if not isinstance(envelope, ActionEnvelope):
        raise TypeError("EffectBinding requires an ActionEnvelope")
    if not isinstance(owner, OwnerKey):
        raise TypeError("EffectBinding requires an OwnerKey")
    if type(destination) is not str or not destination.strip():
        raise ValueError("EffectBinding requires a non-empty destination")
    if type(target_revision) is not int or target_revision <= 0:
        raise ValueError("EffectBinding requires a positive integer target_revision")
    return EffectBinding(
        operation_id=envelope.operation_id,
        kind=envelope.kind,
        payload_digest=canonical_payload_digest(envelope.arguments),
        destination=destination.strip(),
        owner=owner,
        observation_id=envelope.observation_id,
        target_revision=target_revision,
    )


@dataclass(frozen=True, slots=True)
class _GrantRecord:
    binding: EffectBinding
    issued_ns: int
    expires_ns: int


class GrantStore:
    """Thread-safe, in-memory store of single-use trusted-UI review grants."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._grants: dict[str, _GrantRecord] = {}

    def active_count(self) -> int:
        with self._lock:
            return len(self._grants)

    def issue(
        self,
        binding: EffectBinding,
        *,
        user_confirmed: bool,
        ttl_ns: int = MAX_GRANT_TTL_NS,
        now_ns: int | None = None,
    ) -> str:
        """Issue one single-use token after explicit local user approval."""
        if user_confirmed is not True:
            raise PermissionError("Cannot issue grant without explicit local user confirmation")
        if not isinstance(binding, EffectBinding):
            raise TypeError("Grant requires a valid EffectBinding")
        if type(ttl_ns) is not int or ttl_ns <= 0 or ttl_ns > MAX_GRANT_TTL_NS:
            raise ValueError(f"Grant TTL must be in (0, {MAX_GRANT_TTL_NS}] ns")
        now = perf_counter_ns() if now_ns is None else now_ns
        if type(now) is not int or now <= 0:
            raise ValueError("Invalid monotonic timestamp")

        token = secrets.token_urlsafe(32)
        record = _GrantRecord(binding=binding, issued_ns=now, expires_ns=now + ttl_ns)
        with self._lock:
            self._grants[token] = record
        return token

    def consume(
        self,
        token: str | None,
        expected: EffectBinding,
        *,
        now_ns: int | None = None,
    ) -> tuple[bool, str]:
        """Consume a grant once if fresh and matching expected; always burn token."""
        if type(token) is not str or not token:
            return False, "grant_missing"
        if not isinstance(expected, EffectBinding):
            with self._lock:
                self._grants.pop(token, None)
            return False, "invalid_binding"

        with self._lock:
            record = self._grants.pop(token, None)

        if record is None:
            return False, "grant_missing_or_replayed"

        now = perf_counter_ns() if now_ns is None else now_ns
        if type(now) is not int or now < record.issued_ns:
            return False, "invalid_timing"
        if now > record.expires_ns:
            return False, "grant_expired"
        if record.binding != expected:
            return False, "binding_mismatch"
        return True, "grant_consumed"

    def revoke(self, token: str) -> bool:
        """Withdraw one pending grant token if present."""
        with self._lock:
            return self._grants.pop(token, None) is not None

    def revoke_for_owner(self, owner: OwnerKey) -> int:
        """Withdraw all pending grants bound to the given window OwnerKey."""
        with self._lock:
            stale = [tok for tok, rec in self._grants.items() if rec.binding.owner == owner]
            for tok in stale:
                del self._grants[tok]
            return len(stale)

    def revoke_all(self) -> int:
        """Immediately withdraw every pending grant."""
        with self._lock:
            count = len(self._grants)
            self._grants.clear()
            return count
