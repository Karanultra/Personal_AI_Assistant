"""Local read-only grounding for one authorized, focused observation (P03-T04)."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from threading import Event
from time import perf_counter_ns
from typing import Literal
import unicodedata

from automation.models import MAX_CONTROLS, MAX_NAME_LEN, ControlDescriptor, Rect, SnapshotResult
from perception.geometry import DisplayLayout
from perception.ocr import OcrReader, TextRegion
from perception.privacy import Frame
from runtime.windows import OwnerKey, WindowIndex


@dataclass(frozen=True, slots=True)
class View:
    owner: OwnerKey
    layout: DisplayLayout
    target_revision: int


@dataclass(frozen=True, slots=True)
class LocalImage:
    """Already masked, authorized pixels in the layout's rendered image grid."""

    view: View
    frame: Frame


@dataclass(frozen=True, slots=True)
class Target:
    """Local evidence only. Neither the label nor the pixels are retained."""

    source: Literal["uia", "ocr"]
    rect: Rect
    view: View
    observation_id: str
    observed_ns: int
    source_ns: int
    control_id: str | None = None
    confidence: float | None = None


@dataclass(frozen=True, slots=True)
class Resolution:
    reason: str
    target: Target | None = None


def _key(label: str) -> str:
    return " ".join(unicodedata.normalize("NFC", label).casefold().split())


def _matches(label: str, names: Iterable[str]) -> list[int]:
    return [i for i, name in enumerate(names) if _key(name) == label]


def _contains(outer: Rect, inner: Rect) -> bool:
    return (outer.left <= inner.left < inner.right <= outer.right
            and outer.top <= inner.top < inner.bottom <= outer.bottom)


def _project(box: Rect, layout: DisplayLayout) -> Rect | None:
    """Map both opposite corners of a half-open OCR box, including quarter turns."""
    if not _contains(layout.content, box):
        return None
    p = layout.unproject(box.left, box.top)
    q = layout.unproject(box.right - 1, box.bottom - 1)
    if p is None or q is None:
        return None
    return Rect(min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]) + 1, max(p[1], q[1]) + 1)


def _fresh(source_ns: int, now: int, budget: int) -> bool:
    return type(source_ns) is int and source_ns > 0 and 0 <= now - source_ns <= budget


@dataclass(frozen=True, slots=True)
class Observation:
    """The binding needed to recheck a candidate without keeping the snapshot."""

    view: View
    observation_id: str
    observed_ns: int
    root_id: str
    cancelled: Event

    def native(self, control: ControlDescriptor) -> Resolution:
        if (not control.enabled or control.offscreen or control.is_password
                or control.rect is None or len(control.name) >= MAX_NAME_LEN):
            return Resolution("unavailable-native")
        return Resolution("unique", Target(
            "uia", control.rect, self.view, self.observation_id, self.observed_ns,
            self.observed_ns, control_id=control.local_id,
        ))

    def visual(self, line: TextRegion, source_ns: int) -> Resolution:
        if not 80 <= line.confidence <= 100:
            return Resolution("uncertain-text")
        box = _project(line.rect, self.view.layout)
        if box is None:
            return Resolution("outside-content")
        return Resolution("unique", Target(
            "ocr", box, self.view, self.observation_id, self.observed_ns,
            source_ns, confidence=line.confidence,
        ))


class Grounder:
    """Resolve a unique, current UIA name first, then an exact visible text line.

    Call off the GUI thread. current() returns the live authorized foreground
    view or None upon loss of grant, focus or geometry. visible() must recheck
    native hit testing and occlusion in the authorized window. A result is
    bound to that observation only and grants no permission to act or export.
    """

    def __init__(self, index: WindowIndex, *, current: Callable[[], View | None],
                 visible: Callable[[Rect], bool], max_age_ns: int,
                 ocr: OcrReader | None = None) -> None:
        if type(max_age_ns) is not int or max_age_ns <= 0:
            raise ValueError("Expected a positive freshness budget")
        self._index = index
        self._current = current
        self._visible = visible
        self._age = max_age_ns
        self._ocr = ocr

    def bind(self, snapshot: SnapshotResult, view: View, cancelled: Event) -> Observation | None:
        win, controls = snapshot.window, snapshot.controls
        if (snapshot.error or snapshot.truncated or not snapshot.observation_id or not controls
                or len(controls) > MAX_CONTROLS
                or win is None or win != snapshot.focus_identity
                or OwnerKey(win.hwnd, win.pid, win.process_start_ms) != view.owner
                or len({c.local_id for c in controls}) != len(controls)
                or any(c.is_password or OwnerKey(c.hwnd, c.pid, c.process_start_ms) != view.owner
                       for c in controls)):
            return None
        return Observation(view, snapshot.observation_id, snapshot.source_ns,
                           controls[0].local_id, cancelled)

    def current(self, observation: Observation, source_ns: int,
                control_id: str | None = None) -> bool:
        view = observation.view
        if observation.cancelled.is_set() or self._current() != view:
            return False
        now = perf_counter_ns()
        return (_fresh(observation.observed_ns, now, self._age)
                and _fresh(source_ns, now, self._age)
                and self._index.validate_control(
                    control_id or observation.root_id, expected_hwnd=view.owner.hwnd,
                    expected_pid=view.owner.pid, expected_start_ms=view.owner.process_start_ms,
                    expected_observation_id=observation.observation_id,
                    expected_revision=view.target_revision,
                ) and not observation.cancelled.is_set())

    def read_lines(self, observation: Observation, image: LocalImage) -> tuple[TextRegion, ...] | None:
        frame = image.frame
        layout = observation.view.layout
        if (self._ocr is None or image.view != observation.view or frame.generation != layout.generation
                or frame.number <= 0 or frame.width < layout.content.right
                or frame.height < layout.content.bottom
                or not self.current(observation, frame.source_ns)):
            return None
        return self._ocr.regions(frame, cancelled=observation.cancelled)

    def checked(self, observation: Observation, target: Target) -> Resolution:
        layout = observation.view.layout
        if (target.view != observation.view or target.observation_id != observation.observation_id
                or target.observed_ns != observation.observed_ns
                or not self.current(observation, target.source_ns, target.control_id)):
            return Resolution("stale-or-cancelled")
        if (not _contains(layout.source, target.rect)
                or not any(_contains(m, target.rect) for m in layout.monitors)
                or self._visible(target.rect) is not True):
            return Resolution("unverified-visibility")
        if not self.current(observation, target.source_ns, target.control_id):
            return Resolution("stale-or-cancelled")
        return Resolution("unique", target)

    def resolve(self, label: str, snapshot: SnapshotResult, view: View, *,
                cancelled: Event, image: LocalImage | None = None) -> Resolution:
        key = _key(label)
        if not key or len(key) >= MAX_NAME_LEN:
            return Resolution("invalid-label")
        observation = self.bind(snapshot, view, cancelled)
        if observation is None:
            return Resolution("unverified-observation")
        if not self.current(observation, snapshot.source_ns):
            return Resolution("stale-or-cancelled")

        # Keep disabled and hidden names in the ambiguity count. OCR must never
        # turn a duplicate, disabled or inaccessible native match into a target.
        matches = _matches(key, (c.name for c in snapshot.controls))
        if len(matches) > 1:
            return Resolution("ambiguous-native")
        if matches:
            result = observation.native(snapshot.controls[matches[0]])
        else:
            if self._ocr is None or image is None:
                return Resolution("no-local-image-or-reader")
            lines = self.read_lines(observation, image)
            if lines is None:
                return Resolution("unverified-image")
            if not self.current(observation, image.frame.source_ns):
                return Resolution("stale-or-cancelled")
            found = _matches(key, (line.text for line in lines))
            if len(found) != 1:
                return Resolution("ambiguous-text" if found else "no-match")
            result = observation.visual(lines[found[0]], image.frame.source_ns)
        return self.checked(observation, result.target) if result.target else result
