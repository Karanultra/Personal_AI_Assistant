"""Operator-run #44 trial. Dedicated local controls, no provider or credentials."""

from __future__ import annotations

import ctypes
from ctypes import wintypes
from functools import partial
from pathlib import Path
import sys
from threading import Event
import time
import traceback
import uuid

import win32api
import win32con as wc
import win32event as events
import win32gui as gui

import check_evidence_fusion as trial
from check_control_identity import require
from check_disclosure import render
from automation.models import Rect
from perception.fusion import Grounder, LocalImage
from perception.privacy import Disclosure, DisclosureGrant, Frame
from providers.base import (
    GuideStatus, GuideView, LOCAL_RECIPIENT, ProviderSession, SAMPLED_LABEL, SAMPLED_ROUTE,
)
from providers.settings import ProviderSettings
from runtime.contracts import PendingRequest
from runtime.windows import InvalidationReason, WindowIndex
from storage.secrets import SecretVault

PUBLIC = "1. Preview public"
DECLINE = "2. Decline sharing"


def target(token, shared, ready, stop, *, caption):
    started = None

    def command(hwnd, msg, wparam, lparam):
        nonlocal started
        if win32api.LOWORD(wparam) == 101 and started is None:
            started = time.monotonic()
            try:
                if caption == PUBLIC:
                    render(hwnd, shared)
                events.SetEvent(ready)
            except Exception:
                traceback.print_exc()
                gui.PostQuitMessage(1)
        return 0

    def destroy(*args):
        gui.PostQuitMessage(0)
        return 0

    cls = gui.WNDCLASS()
    cls.hInstance = win32api.GetModuleHandle(None)
    cls.lpszClassName = token
    cls.hbrBackground = wc.COLOR_WINDOW + 1
    cls.lpfnWndProc = {wc.WM_COMMAND: command, wc.WM_DESTROY: destroy}
    gui.RegisterClass(cls)
    hwnd = gui.CreateWindowEx(0, token, "Offline Guide check", wc.WS_POPUP,
                              80, 120, trial.WIDTH, trial.HEIGHT, 0, 0, cls.hInstance, None)
    try:
        base = wc.WS_VISIBLE | wc.WS_CHILD
        for i, label in enumerate((caption, "Local only")):
            gui.CreateWindowEx(0, "BUTTON", label, base, 20 + 250 * i, 20, 210, 60,
                               hwnd, 101 + i, cls.hInstance, None)
        instruction = ("Inspect a public test button locally. Nothing is uploaded."
                       if caption == PUBLIC else "Decline cloud sharing. No pixels will be read.")
        for i, line in enumerate((SAMPLED_LABEL, instruction)):
            gui.CreateWindowEx(0, "STATIC", line, base, 20, 108 + i * 54, 480, 50,
                               hwnd, 103 + i, cls.hInstance, None)
        gui.ShowWindow(hwnd, wc.SW_SHOW)
        gui.UpdateWindow(hwnd)
        deadline = time.monotonic() + 60
        while True:
            if time.monotonic() > (deadline if started is None else started + 15):
                raise TimeoutError("Guide check exceeded the click or verification deadline")
            result = events.MsgWaitForMultipleObjects((stop,), False, 50, wc.QS_ALLINPUT)
            if result == events.WAIT_OBJECT_0 or gui.PumpWaitingMessages():
                return
    finally:
        if gui.IsWindow(hwnd):
            gui.DestroyWindow(hwnd)


def verify(host, shared, owner, *, caption):
    hwnd = owner.hwnd
    cancelled = Event()
    index = WindowIndex()
    profile = ProviderSettings(SAMPLED_ROUTE).resolve(SecretVault(Path(sys.prefix)))
    require(not profile.cloud_enabled and not profile.credential_available
            and not Disclosure.export_allowed(), "Expected offline policy")
    session = ProviderSession(profile)

    def view():
        require(caption == PUBLIC, "Refusal attempted a source read")
        before = trial.measure(owner, 1, canvas=False)
        require(before is not None, "Keep the public window in front")
        snapshot = host.read(hwnd)
        require(not snapshot.error, f"UIA read failed: {snapshot.error}")
        revision = index.register_snapshot(snapshot)

        def current_view():
            return trial.measure(owner, revision, canvas=False)

        actual = current_view()
        require(actual == before, "Window changed during verification")
        button = gui.GetDlgItem(hwnd, 101)
        box = Rect(*gui.GetWindowRect(button))
        matches = [c for c in snapshot.controls if c.rect == box and c.name == PUBLIC]
        require(len(matches) == 1, "Public control did not match native bounds")
        control = matches[0]
        stamp, = trial.HEADER.unpack_from(shared)
        frame = Frame(1, actual.layout.generation, stamp, trial.WIDTH, trial.HEIGHT,
                      shared[trial.HEADER.size:])
        grant = DisclosureGrant(LocalImage(actual, frame), snapshot.observation_id,
                                control.local_id, box, PUBLIC, LOCAL_RECIPIENT, 1, Event())

        def visible(rect):
            center = ((rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2)
            return rect == box and gui.WindowFromPoint(center) == button

        grounder = Grounder(index, current=current_view, visible=visible, max_age_ns=5_000_000_000)

        def active():
            return not cancelled.is_set() and not grant.revoked.is_set() and current_view() == actual

        request = PendingRequest(uuid.uuid4().hex, snapshot.observation_id, "inspect-public",
                                 "public-visible", lambda kind, name, ref: (
                                     name == "target_id" and ref == control.local_id and active()
                                 ), active)
        return GuideView(request, snapshot, grounder, lambda: grant if active() else None)

    try:
        result = session.propose(view=view, epoch=1, cancelled=cancelled, sampled=True,
                                 cloud_consent=False if caption == DECLINE else None)
        require(result.label == SAMPLED_LABEL and result.proposal is None, "Unexpected guidance")
        if caption == PUBLIC:
            stamp, = trial.HEADER.unpack_from(shared)
            require(stamp > 0 and result.source_ns == stamp and result.status == GuideStatus.UNAVAILABLE,
                    f"Public inspection failed: {result.status.value}")
            print("Public sample: local filter passed, original time retained, cloud guidance unavailable.")
            index.invalidate(hwnd, InvalidationReason.LAYOUT)
        else:
            require(result.status == GuideStatus.DECLINED and result.source_ns is None
                    and not any(shared[:]), "Refusal failed")
            print("Sharing declined: no source read, sampled pixels or proposal.")
    finally:
        cancelled.set()
        index.invalidate_all()


def main():
    child = len(sys.argv) == 3 and sys.argv[1] == "--target"
    if not child and len(sys.argv) != 1:
        raise SystemExit("Run without arguments.")
    attempts = []

    def guard(event, args):
        if (event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}
                or (event == "open" and str(args[0]).lower().endswith(".key"))):
            attempts.append(event)
            raise RuntimeError("Network or credential access during offline check")

    sys.addaudithook(guard)
    if not trial.USER.SetProcessDpiAwarenessContext(wintypes.HANDLE(-4)):
        raise ctypes.WinError(ctypes.get_last_error())
    if child:
        token = sys.argv[2]
        caption = PUBLIC if token.startswith("GuidePublic") else DECLINE
        trial.run_trial(token, partial(target, caption=caption), child=True)
    else:
        print(SAMPLED_LABEL, flush=True)
        for prefix, caption in (("GuidePublic", PUBLIC), ("GuideDecline", DECLINE)):
            action = partial(trial.check, verify_result=partial(verify, caption=caption),
                             script=__file__, caption=caption)
            trial.run_trial(prefix + uuid.uuid4().hex, action, child=False)
    require(not attempts, "Offline access guard triggered")
    if not child:
        print("PASS #44: offline public and refusal checks passed. Test windows closed.")


if __name__ == "__main__":
    main()
