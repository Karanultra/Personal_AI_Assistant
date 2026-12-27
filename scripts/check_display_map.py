"""User-run #40 check. Move only this script's own native test windows."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import mmap
from pathlib import Path
import struct
import subprocess
import sys
import time
import uuid

import win32api
import win32con as wc
import win32event as events
import win32gui as gui
import win32process

from check_control_identity import ROOT, locate, require, start_ms
from automation.models import Rect
from automation.worker import AutomationHost
from perception.geometry import DisplayLayout, DisplayMap
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex

USER = ctypes.WinDLL("user32", use_last_error=True)
POINT = struct.Struct("<ii")
WIDTH = 340
LIMIT_NS = 3_000_000_000  # Test-only budget for a cold UIA read.


class Signals:
    """One random local name per trial. Only a pair of screen coordinates crosses."""

    def __init__(self, token):
        self.stop, self.draw, self.move, self.ready = (
            events.CreateEvent(None, False, False, token + suffix)
            for suffix in ("Stop", "Draw", "Move", "Ready")
        )
        self.point = mmap.mmap(-1, POINT.size, tagname=token + "Point")

    def close(self):
        self.point.close()
        for event in (self.stop, self.draw, self.move, self.ready):
            event.Close()


def target(token, mode, signals):
    """Own the mark and movement inside the trial. No messages to other apps."""
    cls = gui.WNDCLASS()
    cls.lpszClassName = token
    cls.hInstance = win32api.GetModuleHandle(None)
    cls.hbrBackground = wc.COLOR_WINDOW + 1

    started = None

    def command(hwnd, msg, wparam, lparam):
        nonlocal started
        if win32api.LOWORD(wparam) == 101 and started is None:
            started = time.monotonic()
            events.SetEvent(signals.ready)
        return 0

    def destroy(hwnd, msg, wparam, lparam):
        gui.PostQuitMessage(0)
        return 0

    cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_DESTROY: destroy}
    gui.RegisterClass(cls)
    middle = win32api.GetSystemMetrics(wc.SM_CXSCREEN) // 2
    hwnd = gui.CreateWindowEx(
        0, token, "Display map check", wc.WS_POPUP | wc.WS_BORDER,
        middle - WIDTH - 10, 100, WIDTH, 180, 0, 0, cls.hInstance, None,
    )
    style = wc.WS_CHILD | wc.WS_VISIBLE
    text = "1. Check per-monitor DPI" if mode == "native" else "2. Check 96 DPI"
    gui.CreateWindowEx(0, "BUTTON", text, style, 20, 16, 298, 38, hwnd, 101, cls.hInstance, None)
    button = gui.CreateWindowEx(0, "BUTTON", "Mark area", style | wc.WS_CLIPCHILDREN,
                                82, 71, 224, 82, hwnd, 102, cls.hInstance, None)
    gui.ShowWindow(hwnd, wc.SW_SHOW)
    gui.UpdateWindow(hwnd)
    marker = None
    deadline = time.monotonic() + 60
    try:
        while time.monotonic() < deadline:
            if started is not None and time.monotonic() - started > 15:
                raise TimeoutError("Active display check exceeded 15 seconds")
            result = events.MsgWaitForMultipleObjects(
                (signals.stop, signals.draw, signals.move), False, 50, wc.QS_ALLINPUT,
            )
            if result == events.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
            if result == events.WAIT_OBJECT_0 + 1:
                require(gui.GetForegroundWindow() == hwnd, "Focus lost before drawing")
                p = wintypes.POINT(*POINT.unpack(signals.point[:]))
                if not USER.PhysicalToLogicalPointForPerMonitorDPI(wintypes.HWND(hwnd), ctypes.byref(p)):
                    raise ctypes.WinError(ctypes.get_last_error())
                x, y = gui.ScreenToClient(button, (p.x, p.y))
                marker = gui.CreateWindowEx(0, "STATIC", "", style | wc.SS_BLACKRECT,
                                            x - 5, y - 5, 11, 11, button, 103, cls.hInstance, None)
                gui.UpdateWindow(marker)
                events.SetEvent(signals.ready)
            elif result == events.WAIT_OBJECT_0 + 2:
                gui.DestroyWindow(marker)
                marker = None
                gui.SetWindowPos(hwnd, 0, middle + 10, 190, 0, 0, wc.SWP_NOSIZE | wc.SWP_NOZORDER)
                gui.UpdateWindow(hwnd)
                events.SetEvent(signals.ready)
            if marker and gui.GetForegroundWindow() != hwnd:
                raise RuntimeError("Focus lost while displaying the mark")
        raise TimeoutError("No check requested within the operator time limit")
    finally:
        if gui.IsWindow(hwnd):
            gui.DestroyWindow(hwnd)


def measure(hwnd, revision):
    bounds = Rect(*gui.GetWindowRect(hwnd))
    width, height = bounds.right - bounds.left, bounds.bottom - bounds.top
    return DisplayLayout(
        source=bounds, monitors=tuple(Rect(*r) for _, _, r in win32api.EnumDisplayMonitors()),
        crop=Rect(8, 6, width - 12, height - 9), content=Rect(13, 29, 224, 138),
        dpi=USER.GetDpiForWindow(wintypes.HWND(hwnd)), generation=1, revision=revision,
    )


def inspect(host, index, owner, revision):
    hwnd = owner.hwnd
    layout = measure(hwnd, revision)
    snapshot = host.read(hwnd)
    require(not snapshot.error, f"UIA read failed: {snapshot.error}")
    matches = [c for c in snapshot.controls if c.control_type == "Button" and c.name == "Mark area"]
    require(len(matches) == 1, "Expected the dedicated mark area")
    control = matches[0]
    button = gui.GetDlgItem(hwnd, 102)
    left, top, right, bottom = gui.GetWindowRect(button)
    # Pick an off-center native point, then project it forward into a smaller padded grid.
    s, r, c = layout.source, layout.crop, layout.content
    x = left + (right - left) // 4
    y = top + (bottom - top) * 2 // 3
    u = c.left + (x - s.left - r.left) * (c.right - c.left) // (r.right - r.left)
    v = c.top + (y - s.top - r.top) * (c.bottom - c.top) // (r.bottom - r.top)
    bound = dict(source_ns=snapshot.source_ns, snapshot=snapshot, control_id=control.local_id,
                 index=index, target_revision=index.register_snapshot(snapshot))

    def hit(px, py):
        return (gui.GetForegroundWindow() == hwnd and gui.WindowFromPoint((px, py)) == button
                and win32process.GetWindowThreadProcessId(button)[1] == owner.pid
                and start_ms(owner.pid) == owner.process_start_ms
                and gui.GetWindowRect(button) == (left, top, right, bottom)
                and measure(hwnd, revision) == layout)

    def resolve(mapping, current, px=u, py=v, *, withdrawn=False):
        def unexpected_hit(*_):
            raise RuntimeError("Stale mapping reached the native hit test")

        return mapping.to_desktop(px, py, current=current, owner=owner,
                                  max_age_ns=LIMIT_NS, hit_test=unexpected_hit if withdrawn else hit)

    mapping = DisplayMap(layout, **bound)
    require(resolve(mapping, layout, u, c.top - 1) is None, "Letterbox accepted")
    point = resolve(mapping, measure(hwnd, revision))
    require(point is not None, "Mark withdrawn before a verified native hit")
    require(abs(point[0] - x) <= 2 and abs(point[1] - y) <= 2, "Unexpected pixel displacement")
    cancelled = DisplayMap(layout, **bound)
    cancelled.invalidate()
    require(resolve(cancelled, layout, withdrawn=True) is None, "Cancelled mark survived")
    return layout, mapping, resolve, button, point


def run_trial(host, mode):
    token = "DisplayMap" + uuid.uuid4().hex
    signals = Signals(token)
    index = WindowIndex()
    proc = None

    def wait_ready(stage, seconds=2):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            require(proc.poll() is None, f"Trial window closed during {stage}")
            if events.WaitForSingleObject(signals.ready, 50) == events.WAIT_OBJECT_0:
                return
        raise TimeoutError(f"Timed out during {stage}")

    try:
        deadline = time.monotonic() + 5
        proc = subprocess.Popen(
            [sys.executable, "-B", "-X", "utf8", str(Path(__file__).resolve()), "--target", token, mode],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace",
        )
        hwnd, pid = locate(proc, token, deadline)
        owner = OwnerKey(hwnd, pid, start_ms(pid))
        wait_ready("operator click", 60)
        for revision in (1, 2):
            layout, mapping, resolve, button, point = inspect(host, index, owner, revision)
            require(mode != "unaware" or layout.dpi == 96, "Expected a 96 DPI test process")
            if revision == 2:
                require(layout.source == moved.source, "Target changed during refresh")
            signals.point[:] = POINT.pack(*point)
            events.SetEvent(signals.draw)
            wait_ready("draw mark")
            marker = gui.GetDlgItem(button, 103)
            x, y = point
            left, top, right, bottom = gui.GetWindowRect(button)
            a, b, c, d = gui.GetWindowRect(marker)
            require(gui.IsWindowVisible(marker) and left <= a <= x < c <= right
                    and top <= b <= y < d <= bottom, "Mark missed the native control")
            print(f"{mode}, {layout.dpi} DPI, position {revision}: mark inside UIA and Win32 bounds.",
                  flush=True)
            # CLI controller only. The target's message loop continues to pump.
            time.sleep(.8)
            require(proc.poll() is None, "Trial window closed while displaying the mark")
            if revision == 1:
                events.SetEvent(signals.move)
                wait_ready("same-size move")
                moved = measure(hwnd, revision + 1)
                old, new = layout.source, moved.source
                require((old.left, old.top) != (new.left, new.top)
                        and old.right - old.left == new.right - new.left
                        and old.bottom - old.top == new.bottom - new.top
                        and moved.generation == layout.generation, "Expected a same-size move")
                require(not gui.IsWindow(marker) and resolve(mapping, moved, withdrawn=True) is None
                        and resolve(mapping, layout, withdrawn=True) is None, "Old mark survived movement")
                index.invalidate(hwnd, InvalidationReason.LAYOUT)
            else:
                index.invalidate_all()
                require(resolve(mapping, layout, withdrawn=True) is None, "Mark survived owner release")
    finally:
        index.invalidate_all()
        events.SetEvent(signals.stop)
        try:
            if proc is not None:
                try:
                    output, _ = proc.communicate(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    output, _ = proc.communicate(timeout=1)
                    if output:
                        print(output, file=sys.stderr, end="")
                    raise
                # pywin32 can report a callback error yet exit with code zero.
                # The dedicated target has no normal console output.
                if output:
                    raise RuntimeError(f"{mode} target diagnostics:\n{output}")
        finally:
            signals.close()
    require(proc.returncode == 0 and not gui.IsWindow(hwnd), "Trial cleanup failed")
    print(f"{mode}: old mark withdrawn on move, release and cleanup confirmed.", flush=True)


def check():
    print("Click the numbered Check button in each window. Keep it visible while it moves.",
          flush=True)
    host = AutomationHost()
    try:
        host.start()
        for mode in ("native", "unaware"):
            run_trial(host, mode)
    finally:
        host.stop()
    print("PASS #40: 4/4 marks inside, 2/2 moves withdrew old marks, both windows exited.")
    print("Process DPI only. Physical mixed-DPI and display rotation were not tested.")


if __name__ == "__main__":
    child = len(sys.argv) == 4 and sys.argv[1] == "--target" and sys.argv[3] in ("native", "unaware")
    context = -1 if child and sys.argv[3] == "unaware" else -4
    if not USER.SetProcessDpiAwarenessContext(wintypes.HANDLE(context)):
        raise ctypes.WinError(ctypes.get_last_error())
    if child:
        channel = Signals(sys.argv[2])
        try:
            target(sys.argv[2], sys.argv[3], channel)
        finally:
            channel.close()
    elif len(sys.argv) == 1:
        check()
    else:
        raise SystemExit("Run without arguments.")
