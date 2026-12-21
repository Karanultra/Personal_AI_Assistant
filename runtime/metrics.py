"""Measured monotonic rates and bounded first-paint timing samples."""
from collections import deque
from math import ceil

from perception.privacy import Frame


class Rate:
    def __init__(self) -> None:
        self.last: tuple[int, int] | None = None
        self.fps: float | None = None

    def record(self, ns: int, count: int) -> None:
        if self.last is None:
            self.last = ns, count
            return
        then, old = self.last
        if ns - then >= 1_000_000_000:
            self.fps = (count - old) * 1_000_000_000 / (ns - then)
            self.last = ns, count


class Timelines:
    def __init__(self) -> None:
        self.capture = Rate()
        self.preview = Rate()
        self.presented = 0
        self.last_frame = 0
        self.last_paint: int | None = None
        self.max_paint_gap_ms: float | None = None
        self.latencies: deque[float] = deque(maxlen=36000)

    def record(self, frame: Frame, now: int) -> None:
        if frame.number <= self.last_frame:
            return
        self.last_frame = frame.number
        self.presented += 1
        if self.last_paint is not None:
            self.max_paint_gap_ms = max(self.max_paint_gap_ms or 0.0,
                                        (now - self.last_paint) / 1_000_000)
        self.last_paint = now
        self.latencies.append((now - frame.source_ns) / 1_000_000)

    @property
    def p95(self) -> float | None:
        if not self.latencies:
            return None
        return sorted(self.latencies)[ceil(0.95 * len(self.latencies)) - 1]
