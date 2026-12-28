"""Local read-only grounding for one authorized, focused observation (P03-T04)."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from threading import Event
from time import perf_counter_ns
from typing import Literal
import unicodedata

from automation.models import MAX_NAME_LEN, Rect, SnapshotResult
from perception.geometry import DisplayLayout
from perception.ocr import OcrReader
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

    def resolve(self, label: str, snapshot: SnapshotResult, view: View, *,
                cancelled: Event, image: LocalImage | None = None) -> Resolution:
        key = _key(label)
        if not key or len(key) >= MAX_NAME_LEN:
            return Resolution("invalid-label")
        win, controls = snapshot.window, snapshot.controls
        if (snapshot.error or snapshot.truncated or not snapshot.observation_id or not controls
                or win is None or win != snapshot.focus_identity
                or OwnerKey(win.hwnd, win.pid, win.process_start_ms) != view.owner
                or len({c.local_id for c in controls}) != len(controls)
                or any(c.is_password or OwnerKey(c.hwnd, c.pid, c.process_start_ms) != view.owner
                       for c in controls)):
            return Resolution("unverified-observation")

        def current(source_ns: int, control_id: str) -> bool:
            if cancelled.is_set() or self._current() != view:
                return False
            now = perf_counter_ns()
            return (_fresh(snapshot.source_ns, now, self._age)
                    and _fresh(source_ns, now, self._age)
                    and self._index.validate_control(
                        control_id, expected_hwnd=win.hwnd, expected_pid=win.pid,
                        expected_start_ms=win.process_start_ms,
                        expected_observation_id=snapshot.observation_id,
                        expected_revision=view.target_revision,
                    ) and not cancelled.is_set())

        layout = view.layout
        root = controls[0].local_id
        if not current(snapshot.source_ns, root):
            return Resolution("stale-or-cancelled")

        # Keep disabled and hidden names in the ambiguity count. OCR must never
        # turn a duplicate, disabled or inaccessible native match into a target.
        matches = _matches(key, (c.name for c in controls))
        if len(matches) > 1:
            return Resolution("ambiguous-native")
        if matches:
            control = controls[matches[0]]
            if (not control.enabled or control.offscreen or control.rect is None
                    or len(control.name) >= MAX_NAME_LEN):
                return Resolution("unavailable-native")
            target = Target("uia", control.rect, view, snapshot.observation_id,
                            snapshot.source_ns, snapshot.source_ns, control_id=control.local_id)
        else:
            if self._ocr is None or image is None:
                return Resolution("no-local-image-or-reader")
            frame = image.frame
            if (image.view != view or frame.generation != layout.generation
                    or frame.number <= 0 or frame.width < layout.content.right
                    or frame.height < layout.content.bottom
                    or not current(frame.source_ns, root)):
                return Resolution("unverified-image")
            lines = self._ocr.regions(frame, cancelled=cancelled)
            if not current(frame.source_ns, root):
                return Resolution("stale-or-cancelled")
            found = _matches(key, (line.text for line in lines))
            if len(found) != 1:
                return Resolution("ambiguous-text" if found else "no-match")
            line = lines[found[0]]
            # Confidence is a conservative filter, never a tie-breaker.
            if not 80 <= line.confidence <= 100:
                return Resolution("uncertain-text")
            box = _project(line.rect, layout)
            if box is None:
                return Resolution("outside-content")
            target = Target("ocr", box, view, snapshot.observation_id,
                            snapshot.source_ns, frame.source_ns, confidence=line.confidence)

        if (not _contains(layout.source, target.rect)
                or not any(_contains(m, target.rect) for m in layout.monitors)
                or self._visible(target.rect) is not True):
            return Resolution("unverified-visibility")
        if not current(target.source_ns, target.control_id or root):
            return Resolution("stale-or-cancelled")
        return Resolution("unique", target)
