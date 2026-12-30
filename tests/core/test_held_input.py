"""Cross-platform unit tests for P06-T02 HeldInput ownership tracker."""

import pytest

from automation.held import (
    MAX_SEGMENT_DURATION_NS,
    HeldInput,
    HeldKind,
)
from runtime.interrupt import StopGate


def test_releases_only_agent_owned_inputs_and_orders_mouse_first():
    released: list[tuple[HeldKind, str]] = []
    held = HeldInput(on_release=lambda tok: released.append((tok.kind, tok.name)))

    # Releasing an input the agent never acquired must be a no-op.
    assert held.release_one(HeldKind.MODIFIER, "SHIFT") is False
    assert released == []

    held.acquire(HeldKind.MODIFIER, "ctrl", segment_id="seg1", now_ns=100)
    held.acquire(HeldKind.MOUSE_BUTTON, "left", segment_id="seg1", now_ns=100)

    # Duplicate ownership is rejected instead of clobbering tracking.
    with pytest.raises(RuntimeError):
        held.acquire(HeldKind.MODIFIER, "CTRL", segment_id="seg1", now_ns=105)

    # Unsupported key/button rejected.
    with pytest.raises(ValueError):
        held.acquire(HeldKind.MODIFIER, "ESCAPE", segment_id="seg1", now_ns=105)

    out = held.release_owned()
    assert len(out) == 2
    assert released == [(HeldKind.MOUSE_BUTTON, "LEFT"), (HeldKind.MODIFIER, "CTRL")]
    assert held.snapshot() == ()


def test_step_releases_on_revocation_or_segment_timeout():
    released: list[str] = []
    held = HeldInput(
        on_release=lambda tok: released.append(tok.name),
        max_segment_ns=1_000_000,
    )
    with pytest.raises(ValueError):
        HeldInput(max_segment_ns=MAX_SEGMENT_DURATION_NS + 1)

    held.acquire(HeldKind.MODIFIER, "ALT", segment_id="seg1", now_ns=1000)
    assert held.step("seg1", epoch_current=True, now_ns=1500) == (True, "segment_ok")
    assert held.step("seg1", epoch_current=True, now_ns=1000 + 1_000_001) == (False, "segment_timeout")
    assert released == ["ALT"]

    held.acquire(HeldKind.MOUSE_BUTTON, "LEFT", segment_id="seg2", now_ns=2000)
    gate = StopGate()
    gate.on_revoke(held.release_owned)
    epoch = gate.epoch
    gate.revoke("user_stop", now_ns=2100)
    assert gate.is_current(epoch) is False
    assert held.snapshot() == ()
    assert released == ["ALT", "LEFT"]


def test_release_error_does_not_block_remaining_owned_inputs():
    calls: list[str] = []

    def flaky(tok):
        calls.append(tok.name)
        if tok.name == "LEFT":
            raise RuntimeError("backend failed")

    held = HeldInput(on_release=flaky)
    held.acquire(HeldKind.MOUSE_BUTTON, "LEFT", segment_id="s1", now_ns=10)
    held.acquire(HeldKind.MODIFIER, "SHIFT", segment_id="s1", now_ns=10)
    held.release_owned()

    assert calls == ["LEFT", "SHIFT"]
    assert len(held.release_errors) == 1
