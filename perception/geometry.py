"""Read-only model pixels to signed physical desktop coordinates (P03-T03).

The caller supplies the actual drawn content rectangle, excluding padding, in
the same pixel grid as the query. DPI is a layout dependency, not a multiplier.
The source must be registered to physical pixels before constructing a map.
This module neither acquires pixels nor authorizes disclosure or input.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from threading import Event
from time import perf_counter_ns

from automation.models import Rect, SnapshotResult
from runtime.windows import OwnerKey, WindowIndex


def _valid(rect: Rect) -> bool:
    return (isinstance(rect, Rect)
            and all(type(v) is int for v in (rect.left, rect.top, rect.right, rect.bottom))
            and rect.left < rect.right and rect.top < rect.bottom)


def _inside(rect: Rect, x: int, y: int) -> bool:
    return rect.left <= x < rect.right and rect.top <= y < rect.bottom


def _sample(offset: int, drawn: int, original: int) -> int:
    # Sample the pixel center with integer arithmetic. Never clamp a bar to an edge.
    return ((2 * offset + 1) * original) // (2 * drawn)


@dataclass(frozen=True, slots=True)
class DisplayLayout:
    """Immutable evidence for one view. Rectangles are half-open.

    source and monitors use signed desktop pixels. The forward path rotates
    the physical source clockwise, crops in that rotated grid, then resizes
    into content. Use rotation=0 for already desktop-oriented images.
    Advance revision for any intervening move or topology change, even if
    bounds return to their original values and generation stays the same.
    """

    source: Rect
    monitors: tuple[Rect, ...]
    crop: Rect
    content: Rect
    dpi: int
    generation: int
    revision: int
    rotation: int = 0

    def __post_init__(self) -> None:
        if (not isinstance(self.monitors, tuple) or not self.monitors
                or not all(_valid(r) for r in (self.source, self.crop, self.content, *self.monitors))):
            raise ValueError("Expected nonempty pixel rectangles and known monitor bounds")
        if any(type(v) is not int or v <= 0 for v in (self.dpi, self.generation, self.revision)):
            raise ValueError("DPI, generation and layout revision must be positive integers")
        if type(self.rotation) is not int or self.rotation not in (0, 90, 180, 270):
            raise ValueError("Unknown source rotation")
        width = self.source.right - self.source.left
        height = self.source.bottom - self.source.top
        if self.rotation in (90, 270):
            width, height = height, width
        if (self.crop.left < 0 or self.crop.top < 0 or self.crop.right > width
                or self.crop.bottom > height or self.content.left < 0 or self.content.top < 0):
            raise ValueError("Crop or content outside its pixel grid")

    def unproject(self, x: int, y: int) -> tuple[int, int] | None:
        """Geometry only. A result here has no target or freshness guarantee."""
        c, s, r = self.content, self.source, self.crop
        if type(x) is not int or type(y) is not int or not _inside(c, x, y):
            return None
        u = r.left + _sample(x - c.left, c.right - c.left, r.right - r.left)
        v = r.top + _sample(y - c.top, c.bottom - c.top, r.bottom - r.top)
        if self.rotation == 90:
            point = (s.left + v, s.bottom - 1 - u)
        elif self.rotation == 180:
            point = (s.right - 1 - u, s.bottom - 1 - v)
        elif self.rotation == 270:
            point = (s.right - 1 - v, s.top + u)
        else:
            point = (s.left + u, s.top + v)
        # The bounding box of the virtual desktop can include gaps between screens.
        return point if any(_inside(m, *point) for m in self.monitors) else None


class DisplayMap:
    """One local mark bound to one registered control and its original evidence.

    Pass the original frame time, never the time of processing. For UIA-only
    observations use the read's source time. Recheck the current owner, layout
    and native hit at use. Stop or grant loss can invalidate independently.
    """

    def __init__(self, layout: DisplayLayout, *, source_ns: int, snapshot: SnapshotResult,
                 control_id: str, index: WindowIndex, target_revision: int) -> None:
        win = snapshot.window
        if (snapshot.error or snapshot.truncated or win is None or snapshot.focus_identity != win
                or any(type(n) is not int or n <= 0
                       for n in (source_ns, snapshot.source_ns, target_revision))):
            raise ValueError("Incomplete or unfocused target evidence")
        matches = [c for c in snapshot.controls if c.local_id == control_id]
        if len(matches) != 1:
            raise ValueError("Expected a unique target in this observation")
        control = matches[0]
        self._owner = OwnerKey(win.hwnd, win.pid, win.process_start_ms)
        if (OwnerKey(control.hwnd, control.pid, control.process_start_ms) != self._owner
                or not control.enabled or control.offscreen or control.is_password
                or control.rect is None or not _valid(control.rect)):
            raise ValueError("Unverified control state, bounds or owner")
        self._layout = layout
        self._source_ns = source_ns
        self._observed_ns = snapshot.source_ns
        self._bounds = control.rect
        self._index = index
        self._observation_id = snapshot.observation_id
        self._control_id = control_id
        self._target_revision = target_revision
        self._withdrawn = Event()

    @property
    def source_ns(self) -> int:
        return self._source_ns

    def invalidate(self) -> None:
        """Permanently withdraw this mark. A refresh requires new evidence."""
        self._withdrawn.set()

    def _current(self, max_age_ns: int) -> bool:
        now = perf_counter_ns()
        return (not self._withdrawn.is_set()
                and type(max_age_ns) is int and max_age_ns > 0
                and 0 <= now - self._source_ns <= max_age_ns
                and 0 <= now - self._observed_ns <= max_age_ns
                and self._index.validate_control(
                    self._control_id, expected_hwnd=self._owner.hwnd,
                    expected_pid=self._owner.pid, expected_start_ms=self._owner.process_start_ms,
                    expected_observation_id=self._observation_id,
                    expected_revision=self._target_revision,
                ))

    def to_desktop(self, x: int, y: int, *, current: DisplayLayout | None,
                   owner: OwnerKey | None, max_age_ns: int,
                   hit_test: Callable[[int, int], bool]) -> tuple[int, int] | None:
        """Return a physical mark or abstain. hit_test checks live focus and occlusion."""
        if current != self._layout or owner != self._owner or not self._current(max_age_ns):
            self.invalidate()
            return None
        point = self._layout.unproject(x, y)
        if point is None or not _inside(self._bounds, *point):
            return None
        if hit_test(*point) is not True or not self._current(max_age_ns):
            self.invalidate()
            return None
        return point
