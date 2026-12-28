"""User-run #41 trial. The only image comes from this program's own painted canvas."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import mmap
from pathlib import Path
import struct
import subprocess
import sys
from threading import Event
import time
import traceback
import uuid

import win32api
import win32con as wc
import win32event as events
import win32gui as gui
import win32process

from check_control_identity import ROOT, locate, require, start_ms
from automation.models import Rect
from automation.worker import AutomationHost
from perception.fusion import Grounder, LocalImage, View
from perception.geometry import DisplayLayout
from perception.ocr import OcrReader
from perception.privacy import Frame
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex

USER = ctypes.WinDLL("user32", use_last_error=True)
X, Y, WIDTH, HEIGHT = 10, 76, 520, 252
STRIDE = WIDTH * 4
HEADER = struct.Struct("<Q")
SIZE = HEADER.size + HEIGHT * STRIDE
CHECK = "Check evidence"
LABELS = ("SUNRISE", "MARKET", "MARKET")


def draw_canvas(dc, shared, publish, labels):
    """Draw the actual Win32 bitmap, then share those same bytes only on request."""
    info = struct.pack("<IiiHHIIiiII", 40, WIDTH, -HEIGHT, 1, 32, 0, HEIGHT * STRIDE, 0, 0, 0, 0)
    bits = ctypes.c_void_p()
    gdi = ctypes.WinDLL("gdi32", use_last_error=True)
    gdi.CreateDIBSection.restype = wintypes.HBITMAP
    bitmap = gdi.CreateDIBSection(wintypes.HDC(dc), info, wc.DIB_RGB_COLORS, ctypes.byref(bits), None, 0)
    if not bitmap:
        raise ctypes.WinError(ctypes.get_last_error())
    memory = gui.CreateCompatibleDC(dc)
    old_bitmap = gui.SelectObject(memory, bitmap)
    try:
        font_info = gui.LOGFONT()
        font_info.lfHeight = -48
        font_info.lfFaceName = "Arial"
        font = gui.CreateFontIndirect(font_info)
        old_font = gui.SelectObject(memory, font)
        try:
            ctypes.memset(bits, 255, STRIDE * HEIGHT)
            for row, text in enumerate(labels):
                bounds = (0, row * 84, WIDTH, (row + 1) * 84)
                gui.DrawText(memory, text, -1, bounds, wc.DT_CENTER | wc.DT_VCENTER | wc.DT_SINGLELINE)
            stamp = time.perf_counter_ns()
            gui.BitBlt(dc, X, Y, WIDTH, HEIGHT, memory, 0, 0, wc.SRCCOPY)
            require(gdi.GdiFlush(), "Could not flush canvas drawing")
            if publish:
                shared[:] = HEADER.pack(stamp) + ctypes.string_at(bits, HEIGHT * STRIDE)
        finally:
            gui.SelectObject(memory, old_font)
            gui.DeleteObject(font)
    finally:
        gui.SelectObject(memory, old_bitmap)
        gui.DeleteObject(bitmap)
        gui.DeleteDC(memory)


def target(token, shared, ready, stop, *, labels=LABELS, caption=CHECK):
    started = None
    published = False

    def command(hwnd, msg, wparam, lparam):
        nonlocal started
        if win32api.LOWORD(wparam) == 101 and started is None:
            started = time.monotonic()
            gui.InvalidateRect(hwnd, None, False)
        return 0

    def paint(hwnd, msg, wparam, lparam):
        nonlocal published
        dc, state = gui.BeginPaint(hwnd)
        try:
            try:
                requested = started is not None and not published
                draw_canvas(dc, shared, requested, labels)
            finally:
                gui.EndPaint(hwnd, state)
        except Exception:
            traceback.print_exc()
            gui.PostQuitMessage(1)
            return 0
        if requested:
            published = True
            events.SetEvent(ready)
        return 0

    def destroy(*args):
        gui.PostQuitMessage(0)
        return 0

    cls = gui.WNDCLASS()
    cls.lpszClassName = token
    cls.hInstance = win32api.GetModuleHandle(None)
    cls.hbrBackground = wc.COLOR_WINDOW + 1
    cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_PAINT: paint, wc.WM_DESTROY: destroy}
    gui.RegisterClass(cls)
    hwnd = gui.CreateWindowEx(
        0, token, "Evidence check", wc.WS_POPUP | wc.WS_BORDER | wc.WS_CLIPCHILDREN,
        max(0, (win32api.GetSystemMetrics(wc.SM_CXSCREEN) - 544) // 2),
        96, 544, 344, 0, 0, cls.hInstance, None,
    )
    try:
        for i, label in enumerate((caption, "Archive", "Archive")):
            gui.CreateWindowEx(0, "BUTTON", label, wc.WS_VISIBLE | wc.WS_CHILD,
                               10 + i * 176, 15, 168, 46, hwnd, 101 + i, cls.hInstance, None)
        gui.ShowWindow(hwnd, wc.SW_SHOW)
        gui.UpdateWindow(hwnd)
        deadline = time.monotonic() + 60
        while True:
            if started is None and time.monotonic() >= deadline:
                raise TimeoutError("Check evidence was not clicked within 60 seconds")
            if started is not None and time.monotonic() - started >= 15:
                raise TimeoutError("Evidence check exceeded 15 seconds")
            result = events.MsgWaitForMultipleObjects((stop,), False, 50, wc.QS_ALLINPUT)
            if result == events.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
    finally:
        if gui.IsWindow(hwnd):
            gui.DestroyWindow(hwnd)


def measure(owner, revision, *, canvas=True):
    hwnd = owner.hwnd
    if (not gui.IsWindow(hwnd) or gui.GetForegroundWindow() != hwnd or gui.IsIconic(hwnd)
            or win32process.GetWindowThreadProcessId(hwnd)[1] != owner.pid
            or start_ms(owner.pid) != owner.process_start_ms):
        return None
    _, _, w, h = gui.GetClientRect(hwnd)
    x, y = gui.ClientToScreen(hwnd, (0, 0))
    layout = DisplayLayout(
        source=Rect(x, y, x + w, y + h),
        monitors=tuple(Rect(*r) for _, _, r in win32api.EnumDisplayMonitors()),
        crop=Rect(X, Y, X + WIDTH, Y + HEIGHT) if canvas else Rect(0, 0, w, h),
        content=Rect(0, 0, WIDTH, HEIGHT) if canvas else Rect(0, 0, w, h),
        dpi=USER.GetDpiForWindow(wintypes.HWND(hwnd)), generation=1, revision=1,
    )
    return View(owner, layout, revision)


def verify(host, shared, owner):
    hwnd = owner.hwnd
    index = WindowIndex()
    before = measure(owner, 1)
    require(before is not None, "Keep the dedicated window in front")
    snapshot = host.read(hwnd)
    require(not snapshot.error, f"UIA read failed: {snapshot.error}")
    revision = index.register_snapshot(snapshot)

    def current():
        return measure(owner, revision)

    def visible(rect):
        center = ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)
        hit = gui.WindowFromPoint(center)
        return hit == hwnd or (bool(hit) and bool(gui.IsChild(hwnd, hit)))

    view = current()
    require(view == before, "Test window changed during UIA read")
    stamp, = HEADER.unpack_from(shared)
    image = LocalImage(view, Frame(1, view.layout.generation, stamp, WIDTH, HEIGHT, shared[HEADER.size:]))
    reader = OcrReader(Path(sys.prefix) / "tessdata")
    grounder = Grounder(index, current=current, visible=visible, max_age_ns=5_000_000_000, ocr=reader)

    def resolve(label, stop=None):
        return grounder.resolve(label, snapshot, view, cancelled=stop or Event(), image=image)

    try:
        unique = resolve(CHECK)
        button = gui.GetDlgItem(hwnd, 101)
        require(unique.target and unique.target.source == "uia"
                and unique.target.rect == Rect(*gui.GetWindowRect(button)),
                f"Unique native control failed: {unique.reason}")
        duplicate = resolve("Archive")
        require(duplicate.target is None and duplicate.reason == "ambiguous-native",
                f"Duplicate native label failed: {duplicate.reason}")
        print("UIA: exact button matched Win32, duplicate buttons rejected.", flush=True)
        canvas = resolve("SUNRISE")
        require(canvas.target and canvas.target.source == "ocr" and canvas.target.control_id is None
                and canvas.target.source_ns == stamp, f"Canvas match failed: {canvas.reason}")
        r = canvas.target.rect
        x, y = gui.ClientToScreen(hwnd, (X, Y))
        require(x <= r.left < x + WIDTH // 2 < r.right <= x + WIDTH
                and y <= r.top < r.bottom <= y + 84
                and gui.WindowFromPoint(((r.left + r.right) // 2, (r.top + r.bottom) // 2)) == hwnd,
                "OCR bounds missed the first painted line")
        repeated = resolve("MARKET")
        require(repeated.target is None and repeated.reason == "ambiguous-text",
                f"Repeated canvas label failed: {repeated.reason}")
        print("OCR: real first line matched, duplicate painted lines rejected.", flush=True)
        stop = Event()
        stop.set()
        require(resolve(CHECK, stop).reason == "stale-or-cancelled", "Cancellation ignored")
        index.invalidate(hwnd, InvalidationReason.LAYOUT)
        require(resolve(CHECK).reason == "stale-or-cancelled"
                and resolve("SUNRISE").reason == "stale-or-cancelled", "Old evidence accepted")
        print("Cancellation and stale native and canvas evidence rejected.", flush=True)
    finally:
        index.invalidate_all()


def check(token, shared, ready, stop, *, verify_result=verify, script=__file__, caption=CHECK):
    host = AutomationHost()
    proc = None
    try:
        host.start()
        print(f"Click {caption} once and keep the test window in front. Alt+F4 cancels.", flush=True)
        deadline = time.monotonic() + 5
        proc = subprocess.Popen(
            [sys.executable, "-B", "-X", "utf8", str(Path(script).resolve()), "--target", token],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
        )
        hwnd, pid = locate(proc, token, deadline)
        owner = OwnerKey(hwnd, pid, start_ms(pid))
        deadline = time.monotonic() + 60
        while events.WaitForSingleObject(ready, 50) != events.WAIT_OBJECT_0:
            require(proc.poll() is None, "Dedicated window closed before verification")
            if time.monotonic() >= deadline:
                raise TimeoutError("Test window was not ready within 60 seconds")
        verify_result(host, shared, owner)
    finally:
        events.SetEvent(stop)
        try:
            host.stop()
        finally:
            if proc is not None:
                try:
                    output, _ = proc.communicate(timeout=2)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    output, _ = proc.communicate(timeout=1)
                    if output:
                        print(output, file=sys.stderr, end="")
                    raise
                if output:
                    raise RuntimeError(f"Target diagnostics:\n{output}")
    require(proc.returncode == 0 and not gui.IsWindow(hwnd), "Target cleanup failed")


def run_trial(token, action, *, child):
    """Share the test drawing buffer under a fresh local name for each trial."""
    ready = events.CreateEvent(None, False, False, token + "Ready")
    stop = events.CreateEvent(None, False, False, token + "Stop")
    try:
        with mmap.mmap(-1, SIZE, tagname=token + "Canvas") as shared:
            try:
                action(token, shared, ready, stop)
            finally:
                if not child:
                    shared[:] = bytes(SIZE)
    finally:
        ready.Close()
        stop.Close()


def main():
    child = len(sys.argv) == 3 and sys.argv[1] == "--target"
    if not child and len(sys.argv) != 1:
        raise SystemExit("Run without arguments.")
    if not USER.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    token = sys.argv[2] if child else "EvidenceCheck" + uuid.uuid4().hex
    run_trial(token, target if child else check, child=child)
    if not child:
        print("PASS #41: unique native and canvas matches, both duplicates rejected, cleanup complete.")


if __name__ == "__main__":
    main()
