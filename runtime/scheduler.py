"""Single-owner priority event scheduler (P07-T02 / #59)."""

from __future__ import annotations

from collections.abc import Callable

from runtime.events import EventManager, RuntimeEvent


class Scheduler:
    """Drains one prioritized current event at a time under a single state owner."""

    def __init__(self, events: EventManager | None = None) -> None:
        self.events = events if events is not None else EventManager()
        self.processed_count = 0
        self.last_event_id = ""

    def advance(self, handler: Callable[[RuntimeEvent], None]) -> RuntimeEvent | None:
        """Pop and handle at most one event (CONTROL always preempts work)."""
        if not callable(handler):
            raise TypeError("handler must be callable")
        event = self.events.pop_next()
        if event is None:
            return None
        handler(event)
        self.processed_count += 1
        self.last_event_id = event.event_id
        return event
