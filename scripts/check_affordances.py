"""Operator comparison of a dedicated native editor and a custom painted canvas."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from functools import partial
from pathlib import Path
import sys
from threading import Event
import time
import uuid

import win32api
import win32con as wc
import win32event as events
import win32gui as gui

import check_evidence_fusion as trial
from check_control_identity import require
from automation.models import Rect
from perception.affordances import AffordanceIndex
from perception.fusion import Grounder, LocalImage
from perception.ocr import OcrReader
from perception.privacy import Frame
from runtime.windows import InvalidationReason, WindowIndex

EDITOR = "1. Check editor"
CANVAS = "2. Check canvas"
LINES = ("GARDEN", "RIVER", "RIVER")


def editor(token, shared, ready, stop):
    """Use a real multiline EDIT. No other application's text enters the trial."""
    started = None

    def command(hwnd, msg, wparam, lparam):
        nonlocal started
        if win32api.LOWORD(wparam) == 101 and started is None:
            started = time.monotonic()
            events.SetEvent(ready)
        return 0

    def destroy(*args):
        gui.PostQuitMessage(0)
        return 0

    cls = gui.WNDCLASS()
    cls.lpszClassName = token
    cls.hInstance = win32api.GetModuleHandle(None)
    cls.hbrBackground = wc.COLOR_WINDOW + 1
    cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_DESTROY: destroy}
    gui.RegisterClass(cls)
    hwnd = gui.CreateWindowEx(
        0, token, "Draft editor", wc.WS_POPUP | wc.WS_BORDER,
        max(0, (win32api.GetSystemMetrics(wc.SM_CXSCREEN) - 544) // 2),
        96, 544, 344, 0, 0, cls.hInstance, None,
    )
    try:
        base = wc.WS_VISIBLE | wc.WS_CHILD
        for i, text in enumerate((EDITOR, "Bookmark", "Bookmark")):
            gui.CreateWindowEx(0, "BUTTON", text, base, 10 + 176 * i, 14, 168, 44,
                               hwnd, 101 + i, cls.hInstance, None)
        gui.CreateWindowEx(0, "EDIT", "A short draft for the local check.",
                           base | wc.WS_BORDER | wc.ES_MULTILINE | wc.ES_AUTOVSCROLL,
                           10, 74, 520, 186, hwnd, 104, cls.hInstance, None)
        gui.CreateWindowEx(0, "BUTTON", "Publish", base | wc.WS_DISABLED, 10, 276, 168, 44,
                           hwnd, 105, cls.hInstance, None)
        gui.ShowWindow(hwnd, wc.SW_SHOW)
        gui.UpdateWindow(hwnd)
        deadline = time.monotonic() + 60
        while True:
            if started is None and time.monotonic() >= deadline:
                raise TimeoutError("Editor was not selected within 60 seconds")
            if started is not None and time.monotonic() - started >= 15:
                raise TimeoutError("Editor verification exceeded 15 seconds")
            event = events.MsgWaitForMultipleObjects((stop,), False, 50, wc.QS_ALLINPUT)
            if event == events.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
    finally:
        if gui.IsWindow(hwnd):
            gui.DestroyWindow(hwnd)


def verify_editor(catalog, hwnd):
    edit = catalog.resolve(role="Edit")
    require(edit.target and edit.target.source == "uia"
            and edit.target.rect == Rect(*gui.GetWindowRect(gui.GetDlgItem(hwnd, 104))),
            f"Editor did not match its real native bounds: {edit.reason}")
    button = catalog.resolve(EDITOR, role="Button", pattern="Invoke")
    require(button.target and button.target.rect == Rect(*gui.GetWindowRect(gui.GetDlgItem(hwnd, 101))),
            f"Reported button capability did not match Win32: {button.reason}")
    require(catalog.resolve("Bookmark").reason == "ask-ambiguous", "Duplicate editor labels accepted")
    require(catalog.resolve("Publish").target is None, "Disabled button accepted")
    require(catalog.resolve(EDITOR, pattern="Toggle").target is None, "Invented a button pattern")
    print("Editor: native field and button verified, duplicate and disabled controls rejected.",
          flush=True)


def verify_canvas(catalog, hwnd, frame):
    match = catalog.resolve(LINES[0])
    item = match.target
    require(item and item.source == "ocr" and item.control_id is None
            and item.source_ns == frame.source_ns, f"Canvas provenance failed: {match.reason}")
    x, y = gui.ClientToScreen(hwnd, (trial.X, trial.Y))
    r = item.rect
    require(x <= r.left < x + trial.WIDTH // 2 < r.right <= x + trial.WIDTH
            and y <= r.top < r.bottom <= y + 84, "Canvas label missed the painted row")
    require(catalog.resolve(LINES[1]).reason == "ask-ambiguous", "Duplicate painted rows accepted")
    require(catalog.resolve(LINES[0], pattern="Invoke").target is None,
            "Painted text acquired a native action")
    require(catalog.resolve("Archive").reason == "ask-ambiguous", "Duplicate native labels accepted")
    print("Canvas: painted region verified, ambiguous labels rejected, no invented actions.", flush=True)


def verify(host, shared, owner, *, canvas):
    index = WindowIndex()
    before = trial.measure(owner, 1, canvas=canvas)
    require(before is not None, "Keep the test window in front")
    snapshot = host.read(owner.hwnd)
    require(not snapshot.error, f"UIA read failed: {snapshot.error}")
    revision = index.register_snapshot(snapshot)

    def current():
        return trial.measure(owner, revision, canvas=canvas)

    def visible(rect):
        center = ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)
        hit = gui.WindowFromPoint(center)
        return hit == owner.hwnd or bool(hit and gui.IsChild(owner.hwnd, hit))

    try:
        view = current()
        require(before == view, "Window changed during the read")
        image = None
        if canvas:
            stamp, = trial.HEADER.unpack_from(shared)
            frame = Frame(1, view.layout.generation, stamp, trial.WIDTH, trial.HEIGHT,
                          shared[trial.HEADER.size:])
            image = LocalImage(view, frame)
        grounder = Grounder(index, current=current, visible=visible, max_age_ns=5_000_000_000,
                            ocr=OcrReader(Path(sys.prefix) / "tessdata") if canvas else None)
        stop = Event()
        catalog = AffordanceIndex.build(grounder, snapshot, view, cancelled=stop, image=image)
        require(catalog and catalog.capabilities, "No complete current capability index")
        if canvas:
            verify_canvas(catalog, owner.hwnd, frame)
            # Exercise the original single-query path after sharing the evidence checks.
            original = grounder.resolve(LINES[0], snapshot, view, cancelled=stop, image=image)
            require(original.target == catalog.resolve(LINES[0]).target and original.target,
                    "Canvas and single-query grounding disagree")
            stop.set()
            label = LINES[0]
        else:
            verify_editor(catalog, owner.hwnd)
            limited = AffordanceIndex.build(grounder, snapshot, view, cancelled=stop,
                                            allowed_patterns=frozenset())
            require(limited and limited.resolve(EDITOR).target
                    and limited.resolve(EDITOR, pattern="Invoke").target is None,
                    "Caller pattern restriction was ignored")
            index.invalidate(owner.hwnd, InvalidationReason.LAYOUT)
            label = EDITOR
        require(catalog.resolve(label).reason == "stale-or-cancelled" and not catalog.capabilities,
                "Withdrawn scene still produced candidates")
    finally:
        index.invalidate_all()


def main():
    child = len(sys.argv) == 3 and sys.argv[1] == "--target"
    if not child and len(sys.argv) != 1:
        raise SystemExit("Run without arguments.")
    if not trial.USER.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    if child:
        token = sys.argv[2]
        action = editor if token.startswith("Editor") else partial(trial.target, labels=LINES, caption=CANVAS)
        trial.run_trial(token, action, child=True)
        return
    for name, caption in (("Editor", EDITOR), ("Canvas", CANVAS)):
        action = partial(trial.check, verify_result=partial(verify, canvas=name == "Canvas"),
                         script=__file__, caption=caption)
        trial.run_trial(name + uuid.uuid4().hex, action, child=False)
    print("PASS #42: editor and canvas verified, stale and cancelled results rejected, cleanup complete.")


if __name__ == "__main__":
    main()
