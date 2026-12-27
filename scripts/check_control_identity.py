"""Operator-run #38 check, restricted to two short-lived, dedicated Win32 windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from pathlib import Path
import subprocess
import sys
import time
import uuid

import psutil
import win32api
import win32con as wc
import win32event
import win32gui as gui
import win32process

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from automation.worker import AutomationHost

BUTTON = "Close"
WIDTH = 300


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def target(token, side, *, interactive=False):
    """Run a real native message loop in each separate operator-visible process."""
    stop = win32event.OpenEvent(wc.SYNCHRONIZE, False, token)
    cls = gui.WNDCLASS()
    cls.hInstance = win32api.GetModuleHandle(None)
    cls.lpszClassName = token + side
    cls.hbrBackground = wc.COLOR_WINDOW + 1

    def command(hwnd, msg, wparam, lparam):
        if win32api.LOWORD(wparam) == 102:
            gui.DestroyWindow(hwnd)
        return 0

    cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_DESTROY: lambda *_: gui.PostQuitMessage(0)}
    gui.RegisterClass(cls)
    x = win32api.GetSystemMetrics(wc.SM_CXSCREEN) // 2
    x += -WIDTH - 8 if side == "A" else 8
    label = f"Control check {side}"
    hwnd = gui.CreateWindowEx(
        0, cls.lpszClassName, label, wc.WS_POPUP | wc.WS_BORDER,
        x, 90, WIDTH, 136, 0, 0, cls.hInstance, None,
    )
    if interactive:
        focus = "1. Focus A" if side == "A" else "2. Focus B"
        close = "Cancel check" if side == "A" else "3. Close B"
        controls = (("BUTTON", focus, 20, 101), ("BUTTON", close, 65, 102))
    else:
        controls = (("STATIC", label, 20, 101), ("BUTTON", BUTTON, 65, 102))
    for kind, text, y, cid in controls:
        gui.CreateWindowEx(
            0, kind, text, wc.WS_CHILD | wc.WS_VISIBLE, 20, y, 255, 40,
            hwnd, cid, cls.hInstance, None,
        )
    gui.ShowWindow(hwnd, wc.SW_SHOWNOACTIVATE)
    gui.UpdateWindow(hwnd)
    # The interactive variant waits for the operator and has a visible Cancel.
    deadline = time.monotonic() + (90 if interactive else 15)
    try:
        while time.monotonic() < deadline:
            result = win32event.MsgWaitForMultipleObjects((stop,), False, 100, wc.QS_ALLINPUT)
            if result == win32event.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
        raise TimeoutError("Test window reached its safety limit")
    finally:
        if gui.IsWindow(hwnd):
            gui.DestroyWindow(hwnd)
        stop.Close()


def locate(proc, class_name, deadline):
    find = ctypes.WinDLL("user32", use_last_error=True).FindWindowW
    find.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
    find.restype = wintypes.HWND
    while time.monotonic() < deadline:
        require(proc.poll() is None, f"Window process exited early with {proc.returncode}")
        hwnd = find(class_name, None)
        if hwnd and gui.IsWindowVisible(hwnd):
            pid = win32process.GetWindowThreadProcessId(hwnd)[1]
            # A Windows venv may launch the interpreter through a redirector.
            require(pid == proc.pid or psutil.Process(pid).ppid() == proc.pid,
                    "Window did not belong to the launched test process")
            return hwnd, pid
        time.sleep(.02)
    raise TimeoutError("Dedicated window did not appear within five seconds")


def start_ms(pid):
    """Read native FILETIME independently of the UIA reader's psutil lookup."""
    times = [wintypes.FILETIME() for _ in range(4)]
    handle = win32api.OpenProcess(wc.PROCESS_QUERY_INFORMATION, False, pid)
    try:
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        if not kernel.GetProcessTimes(wintypes.HANDLE(int(handle)), *map(ctypes.byref, times)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        handle.Close()
    ticks = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
    return round((ticks - 116444736000000000) / 10000)


def verify(host, side, hwnd, pid):
    started = start_ms(pid)
    before = time.perf_counter_ns()
    snapshot = host.read(hwnd)
    after = time.perf_counter_ns()
    if snapshot.error:
        raise RuntimeError(f"Read {side} failed: {snapshot.error}")
    require(not snapshot.truncated and snapshot.window, "Incomplete window snapshot")
    require(before <= snapshot.source_ns <= after, "Snapshot timestamp outside request")
    owner = (hwnd, pid, started)
    require(win32process.GetWindowThreadProcessId(hwnd)[1] == pid, "Native owner changed")
    for item in (snapshot.window, *snapshot.controls):
        require((item.hwnd, item.pid, item.process_start_ms) == owner,
                f"Window {side} ownership mismatch")
    require(snapshot.focus_identity in (None, snapshot.window), "Unrelated focus data")
    controls = snapshot.controls
    types = [c.control_type for c in controls]
    require(len(controls) == 3 and types[0] in ("Window", "Pane") and
            sorted(types[1:]) == ["Button", "Text"], f"Unexpected control tree: {types}")
    label = f"Control check {side}"
    require(controls[0].name == label == snapshot.window.title, "Wrong root label")
    differences = []
    for kind, name, cid in (("Text", label, 101), ("Button", BUTTON, 102)):
        control = next(c for c in controls if c.control_type == kind)
        child = gui.GetDlgItem(hwnd, cid)
        require(win32process.GetWindowThreadProcessId(child)[1] == pid, "Wrong child PID")
        require(control.name == name and control.enabled and not control.offscreen,
                f"Window {side} {kind} label or state mismatch")
        r = control.rect
        observed = (r.left, r.top, r.right, r.bottom) if r else None
        native = gui.GetWindowRect(child)
        if observed != native:
            differences.append(f"{kind} UIA={observed} Win32={native}")
    require(not differences, f"Window {side} bounds mismatch: " + ", ".join(differences))
    ids = {c.local_id for c in controls}
    require(len(ids) == len(controls), "Duplicate control identity")
    print(f"{side}: {len(controls)} controls, native owner, labels and bounds matched "
          f"({(after - before) / 1e6:.1f} ms)", flush=True)
    return ids


def check():
    token = "ControlCheck" + uuid.uuid4().hex
    stop = win32event.CreateEvent(None, True, False, token)
    host = AutomationHost()
    children = {}
    windows = {}
    print("Keep the two control check windows visible. They close automatically.", flush=True)
    try:
        host.start()
        deadline = time.monotonic() + 5
        for side in "AB":
            children[side] = subprocess.Popen(
                [sys.executable, "-B", str(Path(__file__).resolve()), "--target", token, side],
                cwd=ROOT, creationflags=subprocess.CREATE_NO_WINDOW,
            )
        for side, proc in children.items():
            windows[side] = locate(proc, token + side, deadline)
        (ha, pa), (hb, pb) = windows.values()
        require(ha != hb and pa != pb, "Expected two distinct owners")
        seen = set()
        for side in "ABA":
            ids = verify(host, side, *windows[side])
            require(seen.isdisjoint(ids), "Reused descriptor across observations")
            seen.update(ids)
        require(all(gui.IsWindowVisible(h) for h, _ in windows.values()), "Window closed early")
    finally:
        win32event.SetEvent(stop)
        try:
            host.stop()
        finally:
            stop.Close()
            for proc in children.values():
                try:
                    proc.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=1)
    require(all(p.returncode == 0 for p in children.values()), "Child exit failed")
    require(all(not gui.IsWindow(h) for h, _ in windows.values()), "Window remained open")
    print("PASS #38: two native windows, matching Close buttons, distinct owners, "
          "nine verified descriptors, cleanup complete.")


if __name__ == "__main__":
    # Match the physical screen coordinates reported by UIA, in this process only.
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    if not user32.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    if len(sys.argv) == 4 and sys.argv[1] == "--target" and sys.argv[3] in ("A", "B"):
        target(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 1:
        check()
    else:
        raise SystemExit("Run without arguments.")
