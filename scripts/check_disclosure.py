"""Operator-run #43 check. Render only the controls owned by this test."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from functools import partial
import struct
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

import check_evidence_fusion as trial
from check_control_identity import require
from automation.models import Rect
from perception.fusion import Grounder, LocalImage
from perception.privacy import Disclosure, DisclosureGrant, Frame
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex


PUBLIC = "1. Check public"
PRIVATE = "2. Check private"
W, H = trial.WIDTH, trial.HEIGHT
BLACK = b"\x00\x00\x00\xff"


def paint_button(child, width, height):
    """Use a separate zero-origin bitmap for each native control."""
    gdi = ctypes.WinDLL("gdi32", use_last_error=True)
    gdi.CreateDIBSection.restype = wintypes.HBITMAP
    dc = gui.CreateCompatibleDC(0)
    size = width * height * 4
    info = struct.pack("<IiiHHIIiiII", 40, width, -height, 1, 32, 0, size, 0, 0, 0, 0)
    bits = ctypes.c_void_p()
    try:
        bitmap = gdi.CreateDIBSection(wintypes.HDC(dc), info, 0, ctypes.byref(bits), None, 0)
        if not bitmap:
            raise ctypes.WinError(ctypes.get_last_error())
        old = gui.SelectObject(dc, bitmap)
        try:
            ctypes.memset(bits, 0, size)
            # WM_PRINTCLIENT with PRF_CLIENT | PRF_ERASEBKGND on our own GUI thread.
            gui.SendMessage(child, 0x0318, int(dc), 0x0C)
            require(gdi.GdiFlush(), "Button paint failed")
            return ctypes.string_at(bits, size)
        finally:
            gui.SelectObject(dc, old)
            gui.DeleteObject(bitmap)
    finally:
        gui.DeleteDC(dc)


def render(hwnd, shared):
    """Place real button images at their measured client offsets. No desktop DC."""
    stamp = time.perf_counter_ns()
    pixels = bytearray(W * H * 4)
    for item in (101, 102):
        child = gui.GetDlgItem(hwnd, item)
        left, top, right, bottom = gui.GetWindowRect(child)
        x, y = gui.ScreenToClient(hwnd, (left, top))
        w, h = right - left, bottom - top
        require(0 <= x < x + w <= W and 0 <= y < y + h <= H, "Button outside test client")
        data = paint_button(child, w, h)
        require(any(len(set(data[c::4])) > 1 for c in range(3)), "Button paint lacks detail")
        stride = 4 * w
        for row in range(h):
            offset = 4 * ((y + row) * W + x)
            pixels[offset:offset + stride] = data[row * stride:(row + 1) * stride]
    shared[:] = trial.HEADER.pack(stamp) + pixels


def target(token, shared, ready, stop):
    next_step = events.CreateEvent(None, False, False, token + "Next")
    second = events.CreateEvent(None, False, False, token + "Second")
    windows = []
    stage = 0
    deadline = time.monotonic() + 60

    def command(hwnd, msg, wparam, lparam):
        nonlocal deadline, stage
        if (win32api.LOWORD(wparam) == 101 and stage in (0, 2)
                and hwnd == windows[stage // 2]):
            stage += 1
            deadline = time.monotonic() + 15
            try:
                render(hwnd, shared)
                events.SetEvent(ready if stage == 1 else second)
            except Exception:
                traceback.print_exc()
                gui.PostQuitMessage(1)
        return 0

    def destroy(*args):
        gui.PostQuitMessage(0)
        return 0

    try:
        left = max(0, (win32api.GetSystemMetrics(wc.SM_CXSCREEN) - 2 * W - 20) // 2)
        for i, label in enumerate((PUBLIC, PRIVATE)):
            cls = gui.WNDCLASS()
            cls.lpszClassName = token + ("Private" if i else "")
            cls.hInstance = win32api.GetModuleHandle(None)
            cls.hbrBackground = wc.COLOR_WINDOW + 1
            cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_DESTROY: destroy}
            gui.RegisterClass(cls)
            hwnd = gui.CreateWindowEx(0, cls.lpszClassName, "Private trial" if i else "Public trial",
                                      wc.WS_POPUP, left + (W + 20) * i, 120, W, H,
                                      0, 0, cls.hInstance, None)
            windows.append(hwnd)
            base = wc.WS_CHILD | wc.WS_VISIBLE
            for j, text in enumerate((label, "Local only")):
                gui.CreateWindowEx(0, "BUTTON", text, base, 20 + 250 * j, 20, 210, 60,
                                   hwnd, 101 + j, cls.hInstance, None)
            if i:
                gui.EnableWindow(gui.GetDlgItem(hwnd, 101), False)
                gui.CreateWindowEx(0, "EDIT", "test-only", base | wc.ES_PASSWORD | wc.ES_READONLY,
                                   20, 114, 240, 40, hwnd, 103, cls.hInstance, None)
            gui.ShowWindow(hwnd, wc.SW_SHOWNOACTIVATE if i else wc.SW_SHOW)
            gui.UpdateWindow(hwnd)

        while True:
            if time.monotonic() > deadline:
                raise TimeoutError("Disclosure trial exceeded the prompt or verification deadline")
            result = events.MsgWaitForMultipleObjects((stop, next_step), False, 50, wc.QS_ALLINPUT)
            if result == events.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
            if result == events.WAIT_OBJECT_0 + 1:
                stage = 2
                deadline = time.monotonic() + 60
                gui.EnableWindow(gui.GetDlgItem(windows[1], 101), True)
    finally:
        for hwnd in windows:
            if gui.IsWindow(hwnd):
                gui.DestroyWindow(hwnd)
        next_step.Close()
        second.Close()


def inspect_buttons(host, owner, shared, label, previous=None):
    hwnd = owner.hwnd
    before = trial.measure(owner, 1, canvas=False)
    require(before is not None, "Keep the clicked window in front")
    snapshot = host.read(hwnd)
    require(not snapshot.error, f"UIA read failed: {snapshot.error}")
    require(snapshot.window and snapshot.focus_identity == snapshot.window and not snapshot.truncated,
            "UIA focus or completeness failed")
    index = WindowIndex()
    try:
        revision = index.register_snapshot(snapshot)

        def current_view():
            return trial.measure(owner, revision, canvas=False)

        view = current_view()
        require(view == before and view.layout.content == Rect(0, 0, W, H), "Client layout changed")
        button = gui.GetDlgItem(hwnd, 101)
        box = Rect(*gui.GetWindowRect(button))
        matches = [c for c in snapshot.controls if c.name == label and c.rect == box]
        require(len(matches) == 1 and matches[0].control_type == "Button", "UIA button mismatch")
        control = matches[0]
        stamp, = trial.HEADER.unpack_from(shared)
        frame = Frame(1, view.layout.generation, stamp, W, H, shared[trial.HEADER.size:])
        image = LocalImage(view, frame)
        grant = DisclosureGrant(image, snapshot.observation_id, control.local_id, box,
                                label, "local-inspection", 1, Event())

        def visible(r):
            # Pixels are isolated by direct rendering, independent of desktop overlays.
            return (r == box and gui.IsWindowVisible(button)
                    and gui.WindowFromPoint(((r.left + r.right) // 2, (r.top + r.bottom) // 2)) == button)

        grounder = Grounder(index, current=current_view, visible=visible, max_age_ns=5_000_000_000)
        cancelled = Event()

        def inspect(*, current=lambda: grant, recipient="local-inspection", epoch=1):
            return Disclosure.filter(image, snapshot, grounder=grounder, current=current,
                                     recipient=recipient, epoch=epoch, cancelled=cancelled)

        if label == PRIVATE:
            require(previous is not None and previous.image.view.owner != owner
                    and inspect(current=lambda: previous) is None, "Public grant crossed windows")
            protected = [c for c in snapshot.controls if c.is_password]
            require(len(protected) == 1 and protected[0].value is None,
                    "Password descriptor or value exclusion failed")
            require(inspect() is None, "Password scene admitted")
            print("Private window: password detected, value absent, entire scene withheld.")
            return

        require(any(c.name == "Local only" for c in snapshot.controls), "Missing local control")
        result = inspect()
        require(result is not None and result.label == PUBLIC and result.frame.source_ns == stamp,
                "Expected the approved button and original source time")
        src = view.layout.source
        expected = bytearray(BLACK * (W * H))
        for y in range(box.top - src.top, box.bottom - src.top):
            start = 4 * (W * y + box.left - src.left)
            end = 4 * (W * y + box.right - src.left)
            for channel in range(3):
                expected[start + channel:end:4] = frame.pixels[start + channel:end:4]
        require(result.frame.pixels == expected and expected != BLACK * (W * H),
                "Approved pixels missing or unapproved pixels exposed")
        left, top, right, bottom = gui.GetWindowRect(gui.GetDlgItem(hwnd, 102))
        require(any(any(frame.pixels[4*(W*y + left - src.left) + c:4*(W*y + right - src.left):4])
                    for y in range(top - src.top, bottom - src.top) for c in range(3)),
                "Missing second button pixels")
        require(inspect(current=lambda: None) is None and inspect(recipient="other") is None
                and inspect(epoch=2) is None, "Missing or changed grant admitted")
        index.invalidate(hwnd, InvalidationReason.LAYOUT)
        require(inspect() is None, "Stale scene admitted")
        print("Public window: only the approved label and pixels passed. Changed scope rejected.")
        return grant
    finally:
        index.invalidate_all()


def verify(host, shared, owner):
    token = gui.GetClassName(owner.hwnd)
    private = gui.FindWindow(token + "Private", None)
    require(private and private != owner.hwnd and gui.IsWindowVisible(private)
            and win32process.GetWindowThreadProcessId(private)[1] == owner.pid,
            "Missing separate private test window")
    next_step = events.CreateEvent(None, False, False, token + "Next")
    second = events.CreateEvent(None, False, False, token + "Second")
    try:
        public = inspect_buttons(host, owner, shared, PUBLIC)
        print(f"Click {PRIVATE} once. Do not enter anything.", flush=True)
        events.SetEvent(next_step)
        deadline = time.monotonic() + 60
        while events.WaitForSingleObject(second, 50) != events.WAIT_OBJECT_0:
            require(gui.IsWindow(private) and gui.IsWindow(owner.hwnd), "Trial cancelled")
            if time.monotonic() > deadline:
                raise TimeoutError("Private check was not clicked within 60 seconds")
        inspect_buttons(host, OwnerKey(private, owner.pid, owner.process_start_ms), shared, PRIVATE, public)
    finally:
        next_step.Close()
        second.Close()


def main():
    child = len(sys.argv) == 3 and sys.argv[1] == "--target"
    if not child and len(sys.argv) != 1:
        raise SystemExit("Run without arguments.")
    if not trial.USER.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    token = sys.argv[2] if child else "DisclosureCheck" + uuid.uuid4().hex
    check = partial(trial.check, verify_result=verify, script=__file__, caption=PUBLIC)
    trial.run_trial(token, target if child else check, child=child)
    if not child:
        find = trial.USER.FindWindowW
        find.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        find.restype = wintypes.HWND
        require(not find(token + "Private", None), "Private window did not exit")
        print("PASS #43: local masking, password exclusion and cleanup confirmed.")


if __name__ == "__main__":
    main()
