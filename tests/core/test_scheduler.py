"""Cross-platform unit tests for P07-T02 EventManager and Scheduler."""

from runtime.events import EventManager, EventPriority, RuntimeEvent
from runtime.scheduler import Scheduler


def _evt(
    eid: str,
    priority: EventPriority = EventPriority.NORMAL,
    *,
    revision: int = 1,
    epoch: int = 0,
    source_ns: int = 100,
) -> RuntimeEvent:
    return RuntimeEvent(eid, "test", priority, revision, epoch, source_ns)


def test_orders_control_then_priority_and_revision():
    em = EventManager(initial_epoch=1, initial_revision=1)
    assert em.publish(_evt("low", EventPriority.LOW, revision=5, epoch=1, source_ns=10))[0] is True
    assert em.publish(_evt("norm-old", EventPriority.NORMAL, revision=2, epoch=1, source_ns=20))[0] is True
    assert em.publish(_evt("norm-new", EventPriority.NORMAL, revision=4, epoch=1, source_ns=30))[0] is True
    assert em.publish(_evt("high", EventPriority.HIGH, revision=1, epoch=1, source_ns=40))[0] is True
    assert em.publish(_evt("ctrl", EventPriority.CONTROL, revision=0, epoch=0, source_ns=50))[0] is True

    sched = Scheduler(em)
    order = []
    while sched.advance(lambda e: order.append(e.event_id)) is not None:
        pass
    assert order == ["ctrl", "high", "norm-new", "norm-old", "low"]
    assert sched.processed_count == 5
    assert sched.last_event_id == "low"


def test_reserved_control_capacity_survives_full_work_queue():
    em = EventManager(max_control=2, max_work=2, initial_epoch=0, initial_revision=0)
    assert em.publish(_evt("w1", EventPriority.NORMAL, revision=1, source_ns=1))[0] is True
    assert em.publish(_evt("w2", EventPriority.NORMAL, revision=1, source_ns=2))[0] is True
    assert em.publish(_evt("w3", EventPriority.NORMAL, revision=1, source_ns=3)) == (False, "work_queue_full")

    # Reserved CONTROL lane still accepts Stop even when normal work queue is full.
    assert em.publish(_evt("stop", EventPriority.CONTROL, revision=1, source_ns=4)) == (True, "accepted_control")
    assert em.pop_next().event_id == "stop"


def test_stale_epoch_and_revision_rejected_and_purged():
    em = EventManager(initial_epoch=1, initial_revision=5)
    assert em.publish(_evt("old-ep", epoch=0, revision=10)) == (False, "stale_epoch")
    assert em.publish(_evt("old-rev", epoch=1, revision=4)) == (False, "stale_revision")
    assert em.publish(_evt("ok", epoch=1, revision=5)) == (True, "accepted")
    assert em.publish(_evt("ctrl", EventPriority.CONTROL, epoch=0, revision=0)) == (True, "accepted_control")

    purged = em.advance_revision(6)
    assert purged == 1
    assert em.pending_counts() == (1, 0)
    assert em.pop_next().event_id == "ctrl"
    assert em.pop_next() is None
