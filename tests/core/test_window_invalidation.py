"""Pure-logic tests for WindowIndex invalidation and WinEvent mapping (P03-T02)."""

import pytest

from automation.events import reason_for_winevent
from automation.models import ControlDescriptor, Rect, SnapshotResult, WindowIdentity
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex


def _make_snapshot(
    *,
    obs_id: str,
    hwnd: int = 555,
    pid: int = 1001,
    start_ms: int = 100,
    title: str = "Notepad",
    is_password: bool = False,
) -> SnapshotResult:
    win = WindowIdentity(hwnd=hwnd, pid=pid, process_start_ms=start_ms, title=title)
    ctrl = ControlDescriptor(
        local_id=f"{obs_id}:0",
        hwnd=hwnd,
        pid=pid,
        process_start_ms=start_ms,
        control_type="Edit",
        name="Field",
        automation_id="f0",
        class_name="Edit",
        rect=Rect(0, 0, 100, 24),
        enabled=True,
        offscreen=False,
        is_password=is_password,
    )
    return SnapshotResult(
        observation_id=obs_id,
        source_ns=1234,
        window=win,
        focus_identity=win,
        controls=(ctrl,),
    )


def test_invalidation_rejects_stale_ids_and_bumps_revisions():
    released: list[tuple[OwnerKey, InvalidationReason]] = []
    index = WindowIndex(on_release=lambda owner, reason: released.append((owner, reason)))

    snap = _make_snapshot(obs_id="obs1")
    rev1 = index.register_snapshot(snap)
    assert index.validate_control(
        "obs1:0",
        expected_hwnd=555,
        expected_pid=1001,
        expected_start_ms=100,
        expected_observation_id="obs1",
        expected_revision=rev1,
    )

    rev2 = index.invalidate(555, InvalidationReason.LAYOUT)
    assert rev2 == rev1 + 1
    with pytest.raises(ValueError, match="changed during snapshot read"):
        index.register_snapshot(snap, expected_revision=rev1)
    assert index.current_revision(555) == rev2
    assert not index.validate_control(
        "obs1:0",
        expected_hwnd=555,
        expected_pid=1001,
        expected_start_ms=100,
        expected_observation_id="obs1",
        expected_revision=rev1,
    )

    rev3 = index.invalidate(555, InvalidationReason.CLOSE)
    assert rev3 == rev2 + 1
    assert index.tracked_hwnds() == ()
    assert released == [(OwnerKey(555, 1001, 100), InvalidationReason.CLOSE)]
    with pytest.raises(ValueError, match="changed during snapshot read"):
        index.register_snapshot(snap, expected_revision=rev2)
    assert index.tracked_hwnds() == ()


def test_hwnd_reuse_releases_old_owner_and_rejects_old_controls():
    released: list[tuple[OwnerKey, InvalidationReason]] = []
    index = WindowIndex(on_release=lambda owner, reason: released.append((owner, reason)))

    rev1 = index.register_snapshot(_make_snapshot(obs_id="obs1", hwnd=555, pid=1001, start_ms=100))
    rev2 = index.register_snapshot(_make_snapshot(obs_id="obs2", hwnd=555, pid=2002, start_ms=200))

    assert rev2 > rev1
    assert released == [(OwnerKey(555, 1001, 100), InvalidationReason.HWND_REUSED)]
    for reason in (InvalidationReason.FOCUS, InvalidationReason.CLOSE):
        assert index.invalidate(555, reason, expected_pid=1001, expected_start_ms=100) is None
        assert index.invalidate(555, reason, expected_pid=2002, expected_start_ms=100) is None
    assert index.focus_revision == 0
    assert index.current_revision(555) == rev2
    assert not index.validate_control(
        "obs1:0",
        expected_hwnd=555,
        expected_pid=1001,
        expected_start_ms=100,
        expected_observation_id="obs1",
        expected_revision=rev1,
    )
    assert index.validate_control(
        "obs2:0",
        expected_hwnd=555,
        expected_pid=2002,
        expected_start_ms=200,
        expected_observation_id="obs2",
        expected_revision=rev2,
    )


def test_password_state_blocks_control_validation():
    index = WindowIndex()
    rev = index.register_snapshot(_make_snapshot(obs_id="obs_pw", is_password=True))
    assert not index.validate_control(
        "obs_pw:0",
        expected_hwnd=555,
        expected_pid=1001,
        expected_start_ms=100,
        expected_observation_id="obs_pw",
        expected_revision=rev,
    )


def test_mismatched_control_owner_is_rejected():
    win = WindowIdentity(hwnd=1, pid=10, process_start_ms=5, title="A")
    bad_ctrl = ControlDescriptor(
        local_id="bad:0", hwnd=2, pid=20, process_start_ms=9,
        control_type="Button", name="OK", automation_id="ok", class_name="Button",
        rect=None, enabled=True, offscreen=False, is_password=False,
    )
    snap = SnapshotResult("bad", 1, win, win, (bad_ctrl,))
    with pytest.raises(ValueError, match="owner does not match"):
        WindowIndex().register_snapshot(snap)


def test_winevent_mapping_and_invalidate_all():
    assert reason_for_winevent(0x0003) == InvalidationReason.FOCUS
    assert reason_for_winevent(0x8005) == InvalidationReason.FOCUS
    assert reason_for_winevent(0x8000) == InvalidationReason.STRUCTURE
    assert reason_for_winevent(0x800A) == InvalidationReason.STATE
    assert reason_for_winevent(0x8001) == InvalidationReason.CLOSE
    assert reason_for_winevent(0x800B) == InvalidationReason.LAYOUT
    assert reason_for_winevent(0x8004) == InvalidationReason.STRUCTURE
    assert reason_for_winevent(0x9999) is None

    released = []
    index = WindowIndex(on_release=lambda o, r: released.append((o, r)))
    index.register_snapshot(_make_snapshot(obs_id="a", hwnd=10, pid=100, start_ms=1))
    index.register_snapshot(_make_snapshot(obs_id="b", hwnd=20, pid=200, start_ms=2))
    assert index.invalidate_all() == 2
    assert index.tracked_hwnds() == ()
    assert len(released) == 2
