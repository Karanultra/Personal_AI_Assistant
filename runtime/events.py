"""Priority-ordered event manager with reserved control capacity (P07-T02 / #59).

Pure-Python bounded event queues separating CONTROL (Stop/Pause/takeover) from
regular work so queue saturation never starves or evicts emergency control.
Rejects stale epochs and revisions fail-closed. Zero provider or input authority.
"""

from __future__ import annotations

import threading
from collections import deque
from dataclasses import dataclass
from enum import IntEnum


class EventPriority(IntEnum):
    CONTROL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3


@dataclass(frozen=True, slots=True)
class RuntimeEvent:
    """Immutable ordered event entering the single-owner scheduler."""

    event_id: str
    topic: str
    priority: EventPriority
    revision: int
    epoch: int
    source_ns: int
    payload: object = None

    def __post_init__(self) -> None:
        if type(self.event_id) is not str or not self.event_id.strip():
            raise ValueError("event_id must be a non-empty string")
        if type(self.topic) is not str or not self.topic.strip():
            raise ValueError("topic must be a non-empty string")
        if not isinstance(self.priority, EventPriority):
            raise TypeError("priority must be an EventPriority")
        if type(self.revision) is not int or self.revision < 0:
            raise ValueError("revision must be a non-negative int")
        if type(self.epoch) is not int or self.epoch < 0:
            raise ValueError("epoch must be a non-negative int")
        if type(self.source_ns) is not int or self.source_ns <= 0:
            raise ValueError("source_ns must be a positive int")


class EventManager:
    """Thread-safe queues preserving reserved capacity for CONTROL events."""

    def __init__(
        self,
        *,
        max_control: int = 64,
        max_work: int = 256,
        initial_epoch: int = 0,
        initial_revision: int = 0,
    ) -> None:
        if type(max_control) is not int or max_control <= 0:
            raise ValueError("max_control must be a positive int")
        if type(max_work) is not int or max_work <= 0:
            raise ValueError("max_work must be a positive int")
        self._lock = threading.Lock()
        self._max_control = max_control
        self._max_work = max_work
        self._epoch = initial_epoch
        self._min_revision = initial_revision
        self._control: deque[RuntimeEvent] = deque()
        self._work: list[RuntimeEvent] = []
        self._rejected = 0

    @property
    def current_epoch(self) -> int:
        with self._lock:
            return self._epoch

    @property
    def min_revision(self) -> int:
        with self._lock:
            return self._min_revision

    @property
    def rejected_count(self) -> int:
        with self._lock:
            return self._rejected

    def pending_counts(self) -> tuple[int, int]:
        with self._lock:
            return len(self._control), len(self._work)

    def publish(self, event: RuntimeEvent) -> tuple[bool, str]:
        """Enqueue one event, rejecting stale non-control work and overflow."""
        if not isinstance(event, RuntimeEvent):
            with self._lock:
                self._rejected += 1
            return False, "invalid_event"

        with self._lock:
            if event.priority == EventPriority.CONTROL:
                if len(self._control) >= self._max_control:
                    self._rejected += 1
                    return False, "control_queue_full"
                self._control.append(event)
                return True, "accepted_control"

            if event.epoch != self._epoch:
                self._rejected += 1
                return False, "stale_epoch"
            if event.revision < self._min_revision:
                self._rejected += 1
                return False, "stale_revision"
            if len(self._work) >= self._max_work:
                self._rejected += 1
                return False, "work_queue_full"

            self._work.append(event)
            self._work.sort(key=lambda e: (int(e.priority), -e.revision, e.source_ns))
            return True, "accepted"

    def pop_next(self) -> RuntimeEvent | None:
        """Pop the next CONTROL event first, else highest-priority current work event."""
        with self._lock:
            if self._control:
                return self._control.popleft()
            while self._work:
                candidate = self._work.pop(0)
                if candidate.epoch != self._epoch or candidate.revision < self._min_revision:
                    self._rejected += 1
                    continue
                return candidate
            return None

    def advance_epoch(self, new_epoch: int) -> int:
        """Move epoch forward and purge all older work events; keep CONTROL lane."""
        with self._lock:
            if type(new_epoch) is not int or new_epoch < self._epoch:
                raise ValueError("Epoch must advance monotonically")
            self._epoch = new_epoch
            before = len(self._work)
            self._work = [e for e in self._work if e.epoch == self._epoch]
            purged = before - len(self._work)
            self._rejected += purged
            return purged

    def advance_revision(self, new_revision: int) -> int:
        """Advance minimum accepted revision and purge older work events."""
        with self._lock:
            if type(new_revision) is not int or new_revision < self._min_revision:
                raise ValueError("Revision must advance monotonically")
            self._min_revision = new_revision
            before = len(self._work)
            self._work = [e for e in self._work if e.revision >= self._min_revision]
            purged = before - len(self._work)
            self._rejected += purged
            return purged
