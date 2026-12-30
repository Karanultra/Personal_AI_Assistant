"""Agent-owned held modifier and mouse button tracker (P06-T02 / #54).

Pure-Python ownership ledger for the Python automation/ worker chosen in
docs/MASTER_PLAN.md. Tracks only modifiers and mouse buttons acquired by the
agent per interruptible segment so Stop/Pause cleanup releases strictly
agent-owned inputs and never touches user-held keys. Adds zero SendInput or
desktop input authority.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from time import perf_counter_ns

MAX_SEGMENT_DURATION_NS = 2_000_000_000  # 2.0 s hard cap per interruptible segment

ALLOWED_MODIFIERS = frozenset({"CTRL", "ALT", "SHIFT", "WIN"})
ALLOWED_MOUSE_BUTTONS = frozenset({"LEFT", "RIGHT", "MIDDLE"})


class HeldKind(str, Enum):
    MODIFIER = "modifier"
    MOUSE_BUTTON = "mouse_button"


@dataclass(frozen=True, slots=True)
class HeldToken:
    """One modifier or mouse button currently held by the agent."""

    kind: HeldKind
    name: str
    segment_id: str
    acquired_ns: int


class HeldInput:
    """Thread-safe tracker releasing strictly agent-owned held inputs."""

    def __init__(
        self,
        *,
        on_release: Callable[[HeldToken], None] | None = None,
        max_segment_ns: int = MAX_SEGMENT_DURATION_NS,
    ) -> None:
        if type(max_segment_ns) is not int or max_segment_ns <= 0 or max_segment_ns > MAX_SEGMENT_DURATION_NS:
            raise ValueError(f"max_segment_ns must be in (0, {MAX_SEGMENT_DURATION_NS}]")
        self._lock = threading.Lock()
        self._on_release = on_release
        self._max_segment_ns = max_segment_ns
        self._held: dict[tuple[HeldKind, str], HeldToken] = {}
        self._release_errors: list[str] = []

    def snapshot(self) -> tuple[HeldToken, ...]:
        with self._lock:
            return tuple(self._held.values())

    @property
    def release_errors(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(self._release_errors)

    def acquire(
        self,
        kind: HeldKind,
        name: str,
        *,
        segment_id: str,
        now_ns: int | None = None,
    ) -> HeldToken:
        """Record ownership of one allowed modifier or mouse button."""
        if not isinstance(kind, HeldKind):
            raise TypeError("kind must be a HeldKind")
        normalized = (name or "").strip().upper()
        allowed = ALLOWED_MODIFIERS if kind == HeldKind.MODIFIER else ALLOWED_MOUSE_BUTTONS
        if normalized not in allowed:
            raise ValueError(f"Unsupported {kind.value}: {normalized!r}")
        if type(segment_id) is not str or not segment_id.strip():
            raise ValueError("segment_id must be a non-empty string")
        now = perf_counter_ns() if now_ns is None else now_ns
        if type(now) is not int or now <= 0:
            raise ValueError("now_ns must be a positive int")

        key = (kind, normalized)
        token = HeldToken(kind=kind, name=normalized, segment_id=segment_id.strip(), acquired_ns=now)
        with self._lock:
            if key in self._held:
                raise RuntimeError(f"Agent already owns {kind.value}:{normalized}")
            self._held[key] = token
        return token

    def step(
        self,
        segment_id: str,
        *,
        epoch_current: bool,
        now_ns: int | None = None,
    ) -> tuple[bool, str]:
        """Validate whether an interruptible segment may continue holding inputs.

        Immediately releases only agent-owned inputs when the epoch is revoked,
        timing is invalid, or the segment exceeds max_segment_ns.
        """
        if epoch_current is not True:
            self.release_owned()
            return False, "epoch_revoked"
        now = perf_counter_ns() if now_ns is None else now_ns
        with self._lock:
            tokens = [tok for tok in self._held.values() if tok.segment_id == segment_id]
        for tok in tokens:
            if type(now) is not int or now < tok.acquired_ns:
                self.release_owned()
                return False, "invalid_timing"
            if (now - tok.acquired_ns) > self._max_segment_ns:
                self.release_owned()
                return False, "segment_timeout"
        return True, "segment_ok"

    def release_one(self, kind: HeldKind, name: str) -> bool:
        """Release one input ONLY if currently recorded as agent-owned."""
        normalized = (name or "").strip().upper()
        key = (kind, normalized)
        with self._lock:
            token = self._held.pop(key, None)
        if token is None:
            return False
        self._invoke_release(token)
        return True

    def release_owned(self) -> tuple[HeldToken, ...]:
        """Release every currently agent-owned modifier/button (never user-held)."""
        with self._lock:
            # Release mouse buttons before modifiers so drag operations end cleanly.
            tokens = sorted(
                self._held.values(),
                key=lambda t: (0 if t.kind == HeldKind.MOUSE_BUTTON else 1, t.name),
            )
            self._held.clear()
        for tok in tokens:
            self._invoke_release(tok)
        return tuple(tokens)

    def _invoke_release(self, token: HeldToken) -> None:
        if self._on_release is None:
            return
        try:
            self._on_release(token)
        except Exception as exc:  # noqa: BLE001 - every owned input must be attempted
            with self._lock:
                self._release_errors.append(f"{token.kind.value}:{token.name}: {type(exc).__name__}: {exc}")
