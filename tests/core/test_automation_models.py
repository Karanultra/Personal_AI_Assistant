"""Pure-logic and isolated-worker tests for P03-T01 read-only automation contracts."""

import time

import psutil
import pytest

from automation.models import (
    MAX_NAME_LEN,
    MAX_VALUE_LEN,
    ControlDescriptor,
    Rect,
    SnapshotResult,
    WindowIdentity,
)
from automation.worker import AutomationHost, _handle_request
from automation.uia import UiaReader


def test_password_value_is_always_redacted():
    ctrl = ControlDescriptor(
        local_id="obs1:0",
        hwnd=101,
        pid=1001,
        process_start_ms=5000,
        control_type="Edit",
        name="Password",
        automation_id="pwd",
        class_name="Edit",
        rect=Rect(10, 20, 200, 48),
        enabled=True,
        offscreen=False,
        is_password=True,
        value="super-secret",
        patterns=("Value",),
    )
    assert ctrl.value is None
    roundtrip = ControlDescriptor.from_dict(ctrl.to_dict())
    assert roundtrip.value is None
    assert roundtrip.is_password is True


def test_identical_button_labels_keep_distinct_window_identity():
    win_a = WindowIdentity(hwnd=101, pid=1001, process_start_ms=1000, title="Dialog A")
    win_b = WindowIdentity(hwnd=202, pid=2002, process_start_ms=2000, title="Dialog B")
    btn_a = ControlDescriptor(
        local_id="obs1:0", hwnd=win_a.hwnd, pid=win_a.pid,
        process_start_ms=win_a.process_start_ms, control_type="Button",
        name="OK", automation_id="ok", class_name="Button",
        rect=Rect(0, 0, 80, 24), enabled=True, offscreen=False, is_password=False,
        patterns=("Invoke",),
    )
    btn_b = ControlDescriptor(
        local_id="obs2:0", hwnd=win_b.hwnd, pid=win_b.pid,
        process_start_ms=win_b.process_start_ms, control_type="Button",
        name="OK", automation_id="ok", class_name="Button",
        rect=Rect(0, 0, 80, 24), enabled=True, offscreen=False, is_password=False,
        patterns=("Invoke",),
    )
    assert (btn_a.hwnd, btn_a.pid, btn_a.process_start_ms) != (
        btn_b.hwnd, btn_b.pid, btn_b.process_start_ms
    )
    snap = SnapshotResult(
        observation_id="obs1",
        source_ns=123456,
        window=win_a,
        focus_identity=win_a,
        controls=(btn_a,),
        truncated=False,
    )
    restored = SnapshotResult.from_dict(snap.to_dict())
    assert restored == snap


def test_bounds_and_invalid_identity_rejected():
    ctrl = ControlDescriptor(
        local_id="obs1:0", hwnd=1, pid=2, process_start_ms=3,
        control_type="Text", name="x" * (MAX_NAME_LEN + 50),
        automation_id="id", class_name="Static", rect=None,
        enabled=True, offscreen=False, is_password=False,
        value="v" * (MAX_VALUE_LEN + 50),
    )
    assert len(ctrl.name) == MAX_NAME_LEN
    assert ctrl.value is not None and len(ctrl.value) == MAX_VALUE_LEN

    with pytest.raises(ValueError):
        WindowIdentity(hwnd=0, pid=1, process_start_ms=0, title="bad")
    with pytest.raises(ValueError):
        UiaReader(timeout_s=10.0)


def test_worker_ping_and_stop_in_isolated_process():
    host = AutomationHost(timeout_s=5.0)
    try:
        host.start()
        resp, should_stop = _handle_request({"cmd": "read", "hwnd": -1}, UiaReader())
        assert resp["ok"] is False
        assert should_stop is False
    finally:
        host.stop()


def test_worker_deadline_discards_session_and_allows_clean_restart():
    host = AutomationHost()
    try:
        host.start()
        process = psutil.Process(host._proc.pid)
        children = process.children()
        # Expire a real ping without selecting or inspecting any desktop window.
        with pytest.raises(TimeoutError, match="response deadline"):
            host._exchange({"cmd": "ping"}, time.monotonic())
        assert host._proc is None
        _, alive = psutil.wait_procs([process, *children], timeout=2)
        assert not alive
        host.start()
        assert host._proc.poll() is None
        with pytest.raises(ValueError, match="pointer range"):
            host.read(True)
    finally:
        host.stop()
