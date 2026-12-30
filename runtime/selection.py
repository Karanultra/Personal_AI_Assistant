"""Pointer/annotation separation and exact text-range selection binding (P06-T04 / #56).

Pure-Python contract keeping read-only Guide annotations strictly separate from
physical pointer hover, and binding text selections to exact offsets, SHA-256
content digest, OwnerKey, observation_id, and target_revision. Adds zero desktop
input authority.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from hmac import compare_digest
from time import perf_counter_ns

from runtime.policy import Mode
from runtime.windows import OwnerKey, WindowIndex

DEFAULT_MAX_AGE_NS = 2_000_000_000  # 2.0 s


class PointerPurpose(str, Enum):
    """Distinguishes non-mutating visual annotations from physical OS pointer hover."""

    ANNOTATION = "annotation"
    PHYSICAL_HOVER = "physical_hover"


def text_digest(text: str) -> str:
    if type(text) is not str:
        raise TypeError("text must be a string")
    return sha256(text.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class TextRange:
    """Immutable selection offsets bound to the SHA-256 digest of expected text."""

    start: int
    end: int
    expected_digest: str

    def __post_init__(self) -> None:
        if type(self.start) is not int or type(self.end) is not int or self.start < 0 or self.end < self.start:
            raise ValueError("TextRange requires 0 <= start <= end integers")
        if type(self.expected_digest) is not str or len(self.expected_digest) != 64:
            raise ValueError("TextRange requires a 64-char SHA-256 hex digest")


@dataclass(frozen=True, slots=True)
class SelectionBinding:
    """Exact identity, revision, purpose, and source range for a selection request."""

    owner: OwnerKey
    control_id: str
    observation_id: str
    target_revision: int
    source_range: TextRange
    purpose: PointerPurpose = PointerPurpose.ANNOTATION


@dataclass(frozen=True, slots=True)
class SelectionObservation:
    """Fresh independent selection readback from the target control."""

    owner: OwnerKey
    control_id: str
    observation_id: str
    target_revision: int
    selected_start: int
    selected_end: int
    selected_text: str
    source_ns: int
    is_password: bool = False


class SelectionPort:
    """Resolves and verifies pointer/selection bindings fail-closed."""

    @staticmethod
    def resolve(
        binding: SelectionBinding,
        *,
        index: WindowIndex,
        mode: Mode,
        source_ns: int,
        max_age_ns: int = DEFAULT_MAX_AGE_NS,
        now_ns: int | None = None,
    ) -> tuple[bool, str]:
        """Authorize resolving a binding against current mode, freshness, and WindowIndex."""
        if not isinstance(binding, SelectionBinding):
            return False, "invalid_binding"
        if not isinstance(mode, Mode):
            return False, "invalid_mode"
        if binding.purpose == PointerPurpose.PHYSICAL_HOVER and mode != Mode.ACT:
            return False, "mode_forbids_physical_hover"
        if type(source_ns) is not int or source_ns <= 0 or type(max_age_ns) is not int or max_age_ns <= 0:
            return False, "invalid_timing"
        now = perf_counter_ns() if now_ns is None else now_ns
        if now < source_ns or (now - source_ns) > max_age_ns:
            return False, "stale_evidence"
        if not index.validate_control(
            binding.control_id,
            expected_hwnd=binding.owner.hwnd,
            expected_pid=binding.owner.pid,
            expected_start_ms=binding.owner.process_start_ms,
            expected_observation_id=binding.observation_id,
            expected_revision=binding.target_revision,
        ):
            return False, "control_invalidated"
        return True, "resolved"

    @staticmethod
    def verify(
        binding: SelectionBinding,
        observation: SelectionObservation,
        *,
        admitted_ns: int,
        now_ns: int | None = None,
    ) -> tuple[bool, str]:
        """Verify fresh post-action selection matches exact identity, revision, offsets, and text."""
        if not isinstance(binding, SelectionBinding) or not isinstance(observation, SelectionObservation):
            return False, "invalid_selection_record"
        if observation.is_password is True:
            return False, "password_field_blocked"
        if type(admitted_ns) is not int or admitted_ns <= 0:
            return False, "invalid_timing"
        now = perf_counter_ns() if now_ns is None else now_ns
        if type(observation.source_ns) is not int or observation.source_ns <= admitted_ns or observation.source_ns > now:
            return False, "stale_or_invalid_observation"
        if (
            observation.owner != binding.owner
            or observation.control_id != binding.control_id
            or observation.observation_id != binding.observation_id
            or observation.target_revision != binding.target_revision
        ):
            return False, "identity_or_revision_mismatch"
        if (
            observation.selected_start != binding.source_range.start
            or observation.selected_end != binding.source_range.end
        ):
            return False, "range_mismatch"
        if not compare_digest(text_digest(observation.selected_text), binding.source_range.expected_digest):
            return False, "text_digest_mismatch"
        return True, "selection_verified"
