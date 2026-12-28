"""Bounded, local capability discovery. There is no action or export interface."""

from __future__ import annotations

from dataclasses import dataclass, field
from threading import Event

from automation.models import MAX_CONTROLS, MAX_NAME_LEN, SnapshotResult
from perception.fusion import (
    Grounder, LocalImage, Observation, Resolution, Target, View, _contains, _key,
)

# These are evidence about interfaces exposed by UIA, never authorization to use them.
KNOWN_PATTERNS = frozenset({"Invoke", "Value", "Text", "Toggle", "SelectionItem"})


def _patterns(reported: tuple[str, ...], allowed: frozenset[str]) -> tuple[str, ...]:
    return tuple(sorted(KNOWN_PATTERNS.intersection(reported, allowed)))


@dataclass(frozen=True, slots=True)
class Capability:
    """Only visible, enabled elements enter discovery. No control values or pixels."""

    label: str = field(repr=False)
    role: str
    patterns: tuple[str, ...]
    source: str

    def matches(self, label: str, role: str | None, pattern: str | None) -> bool:
        return ((not label or _key(self.label) == label)
                and (role is None or self.role == role)
                and (pattern is None or pattern in self.patterns))


@dataclass(frozen=True, slots=True)
class _Entry:
    capability: Capability
    target: Target


class AffordanceIndex:
    """One scene, queried on a worker. Rebuild after any invalidation.

    Build returns None on incomplete, stale or oversized input. Discovery
    exposes descriptions only. Resolve rechecks visibility before giving a
    unique local target. A missing target means ask or obtain fresh evidence.
    """

    def __init__(self, grounder: Grounder, observation: Observation, source_ns: int,
                 entries: tuple[_Entry, ...], blocked: frozenset[str]) -> None:
        self._grounder = grounder
        self._observation = observation
        self._source_ns = source_ns
        self._entries = entries
        self._blocked = blocked
        self._withdrawn = Event()

    @classmethod
    def build(cls, grounder: Grounder, snapshot: SnapshotResult, view: View, *,
              cancelled: Event, image: LocalImage | None = None,
              allowed_patterns: frozenset[str] = KNOWN_PATTERNS) -> AffordanceIndex | None:
        obs = grounder.bind(snapshot, view, cancelled)
        if obs is None or not grounder.current(obs, obs.observed_ns):
            return None
        lines = ()
        source_ns = obs.observed_ns
        if image is not None:
            source_ns = image.frame.source_ns
            lines = grounder.read_lines(obs, image)
            if lines is None or not grounder.current(obs, source_ns):
                return None
        # Never truncate the evidence. A discarded tail could hide a duplicate.
        controls = snapshot.controls[1:]  # The window root anchors the observation.
        if len(controls) + len(lines) > MAX_CONTROLS:
            return None

        entries: list[_Entry] = []
        blocked: set[str] = set()
        for control in controls:
            if cancelled.is_set():
                return None
            result = obs.native(control)
            if result.target:
                result = grounder.checked(obs, result.target)
            if result.reason == "stale-or-cancelled":
                return None
            label = control.name
            if control.value and control.value == label:
                label = ""  # An edit value must not become its visible label.
            if result.target is None:
                if label:
                    blocked.add(_key(label))
                continue
            patterns = _patterns(control.patterns, allowed_patterns)
            entries.append(_Entry(Capability(label, control.control_type, patterns, "uia"), result.target))

        for line in lines:
            if cancelled.is_set():
                return None
            key = _key(line.text)
            candidate = obs.visual(line, source_ns).target
            if not key or len(key) >= MAX_NAME_LEN or candidate is None:
                blocked.add(key)
                continue
            result = grounder.checked(obs, candidate)
            if result.reason == "stale-or-cancelled":
                return None
            if result.target is None:
                blocked.add(key)
                continue
            # A caption drawn inside its matching native control is corroboration.
            # A separate occurrence remains a distinct candidate, even with the same text.
            if any(e.target.source == "uia" and _key(e.capability.label) == key
                   and _contains(e.target.rect, candidate.rect) for e in entries):
                continue
            entries.append(_Entry(Capability(line.text, "Text", (), "ocr"), candidate))

        if not grounder.current(obs, source_ns):
            return None
        return cls(grounder, obs, source_ns, tuple(entries), frozenset(blocked))

    def _current(self) -> bool:
        if self._withdrawn.is_set():
            return False
        if not self._grounder.current(self._observation, self._source_ns):
            self._withdrawn.set()
            return False
        return True

    @property
    def capabilities(self) -> tuple[Capability, ...]:
        if not self._current():
            return ()
        return tuple(e.capability for e in self._entries)

    def resolve(self, label: str = "", *, role: str | None = None,
                pattern: str | None = None) -> Resolution:
        """Return no coordinates for ambiguous, unknown or stale requests."""
        key = _key(label)
        if not self._current():
            return Resolution("stale-or-cancelled")
        if (not key and (label or not role)) or len(key) >= MAX_NAME_LEN:
            return Resolution("ask-for-label-or-role")
        if key and key in self._blocked:
            return Resolution("ask-unverified")
        matches = [e for e in self._entries if e.capability.matches(key, role, pattern)]
        if len(matches) != 1:
            return Resolution("ask-ambiguous" if matches else "ask-no-match")
        result = self._grounder.checked(self._observation, matches[0].target)
        if result.reason == "stale-or-cancelled":
            self._withdrawn.set()
        if not self._current():
            return Resolution("stale-or-cancelled")
        return result
