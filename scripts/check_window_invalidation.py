"""Operator-run #39 check. Only the two dedicated Win32 windows are inspected."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from pathlib import Path
import subprocess
import sys
import time
import uuid

import win32con as wc
import win32event
import win32gui as gui

from check_control_identity import ROOT, locate, require, start_ms, target
from automation.events import UiaEvents
from automation.worker import AutomationHost
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex


def wait_for(condition, hooks, cancelled, stage, seconds=25):
    """Keep the subscribing thread pumping while the operator uses the windows."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        gui.PumpWaitingMessages()
        for hook in hooks:
            hook.check()
        if cancelled():
            raise RuntimeError(f"Check cancelled during {stage}")
        if condition():
            return
        win32event.MsgWaitForMultipleObjects((), False, 25, wc.QS_ALLINPUT)
    raise TimeoutError(f"Timed out waiting for {stage}")


def bind(host, index, owner, side):
    snapshot = host.read(owner.hwnd)
    if snapshot.error:
        raise RuntimeError(f"Read {side} failed: {snapshot.error}")
    require(snapshot.window and snapshot.focus_identity == snapshot.window,
            f"{side} must have foreground focus during the read")
    win = snapshot.window
    require(OwnerKey(win.hwnd, win.pid, win.process_start_ms) == owner, "Owner changed")
    require(not snapshot.truncated and len(snapshot.controls) == 3,
            f"Expected a complete window and two controls in {side}")
    require(sum(c.control_type == "Button" for c in snapshot.controls) == 2,
            f"Expected both native buttons in {side}")
    revision = index.register_snapshot(snapshot)

    def accepted():
        return sum(index.validate_control(
            control.local_id, expected_hwnd=owner.hwnd, expected_pid=owner.pid,
            expected_start_ms=owner.process_start_ms,
            expected_observation_id=snapshot.observation_id, expected_revision=revision,
        ) for control in snapshot.controls)

    require(accepted() == 3, f"{side} IDs were not initially valid")
    return accepted


def check():
    token = "WindowChanges" + uuid.uuid4().hex
    stop = win32event.CreateEvent(None, True, False, token)
    host = AutomationHost()
    children = {}
    hooks = []
    owners = {}
    releases = []
    index = WindowIndex(on_release=lambda owner, reason: releases.append((owner, reason)))

    def cancelled():
        return children["A"].poll() is not None

    def open_window(side, step):
        deadline = time.monotonic() + 5
        proc = subprocess.Popen(
            [sys.executable, "-B", str(Path(__file__).resolve()), "--target", token, side],
            cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW,
        )
        children[side] = proc
        hwnd, pid = locate(proc, token + side, deadline)
        owner = owners[side] = OwnerKey(hwnd, pid, start_ms(pid))
        print(f"{step}. Click Focus {side}, then wait for the next prompt.", flush=True)
        wait_for(lambda: gui.GetForegroundWindow() == hwnd, hooks,
                 lambda: cancelled() or proc.poll() is not None, f"focus on {side}")
        return owner

    def subscribe(owner):
        hook = UiaEvents.for_window(index, owner)
        hooks.append(hook)
        require(hook.subscribe() == 2, "Expected foreground and process hooks")
        return hook

    print("Follow the numbered buttons. Cancel check ends the trial.", flush=True)
    try:
        host.start()
        a = open_window("A", 1)
        watch_a = subscribe(a)
        valid_a = bind(host, index, a, "A")
        initial_focus = index.focus_revision
        b = open_window("B", 2)
        require(a.pid != b.pid and a.hwnd != b.hwnd, "Expected separate windows")
        # Only A is subscribed here. A fresh read, manual invalidation or a
        # notification for B cannot satisfy this focus-loss check.
        wait_for(lambda: index.focus_revision > initial_focus and valid_a() == 0,
                 hooks, cancelled, "focus-loss invalidation of A", seconds=3)
        require(index.tracked_hwnds() == (a.hwnd,) and not releases,
                "Focus loss prematurely released a window")
        print("A to B: focus changed, 3/3 previous A IDs rejected.", flush=True)

        watch_b = subscribe(b)
        valid_b = bind(host, index, b, "B")
        print("3. Click Close B. Leave A open for cleanup.", flush=True)
        wait_for(lambda: (b, InvalidationReason.CLOSE) in releases,
                 hooks, cancelled, "B close notification")
        require(valid_b() == 0 and valid_a() == 0, "A stale control was accepted")
        require(index.tracked_hwnds() == (a.hwnd,) and
                releases == [(b, InvalidationReason.CLOSE)], "Unexpected owner release")
        require(watch_b.active_hook_count == 0 and watch_a.active_hook_count == 2,
                "Closing B did not release exactly B's hooks")
        print("B closed: 3/3 B IDs rejected, B released once, 2/2 B hooks removed.")
        watch_a.unsubscribe()
        index.invalidate_all()
        require(not index.tracked_hwnds() and releases[-1] == (a, InvalidationReason.MANUAL_STOP),
                "A was not released on Stop")
        require(not any(h.active_hook_count for h in hooks), "Hook remained after Stop")
    finally:
        win32event.SetEvent(stop)
        try:
            for hook in reversed(hooks):
                hook.unsubscribe()
            index.invalidate_all()
        finally:
            stop.Close()
            try:
                host.stop()
            finally:
                for proc in children.values():
                    try:
                        proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=1)
    require(all(p.returncode == 0 for p in children.values()), "Target process exit failed")
    require(all(not gui.IsWindow(owner.hwnd) for owner in owners.values()),
            "A test window remained open")
    print("PASS #39: 6/6 stale IDs rejected, 4/4 hooks removed, both windows exited.")


if __name__ == "__main__":
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    if not user32.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    if len(sys.argv) == 4 and sys.argv[1] == "--target" and sys.argv[3] in ("A", "B"):
        target(sys.argv[2], sys.argv[3], interactive=True)
    elif len(sys.argv) == 1:
        check()
    else:
        raise SystemExit("Run without arguments.")
