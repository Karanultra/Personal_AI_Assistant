"""Owner-thread WinEvent hook subscription for P03-T02 change invalidation.

Strictly read-only event observation: emits (hwnd, InvalidationReason) callbacks.
All hooks are registered and removed on the same owning thread.
"""

from __future__ import annotations

from collections.abc import Callable
import ctypes
from ctypes import wintypes
import sys
import threading

from runtime.windows import InvalidationReason, OwnerKey, WindowIndex

# WinEvent constants
_EVENT_SYSTEM_FOREGROUND = 0x0003
_EVENT_OBJECT_CREATE = 0x8000
_EVENT_OBJECT_DESTROY = 0x8001
_EVENT_OBJECT_SHOW = 0x8002
_EVENT_OBJECT_HIDE = 0x8003
_EVENT_OBJECT_REORDER = 0x8004
_EVENT_OBJECT_FOCUS = 0x8005
_EVENT_OBJECT_STATECHANGE = 0x800A
_EVENT_OBJECT_LOCATIONCHANGE = 0x800B
_WINEVENT_OUTOFCONTEXT = 0x0000
_OBJID_WINDOW = 0
_OBJID_CLIENT = -4

_EVENT_REASON_MAP = {
    _EVENT_SYSTEM_FOREGROUND: InvalidationReason.FOCUS,
    _EVENT_OBJECT_CREATE: InvalidationReason.STRUCTURE,
    _EVENT_OBJECT_FOCUS: InvalidationReason.FOCUS,
    _EVENT_OBJECT_STATECHANGE: InvalidationReason.STATE,
    _EVENT_OBJECT_DESTROY: InvalidationReason.CLOSE,
    _EVENT_OBJECT_LOCATIONCHANGE: InvalidationReason.LAYOUT,
    _EVENT_OBJECT_SHOW: InvalidationReason.STRUCTURE,
    _EVENT_OBJECT_HIDE: InvalidationReason.STRUCTURE,
    _EVENT_OBJECT_REORDER: InvalidationReason.STRUCTURE,
}


def reason_for_winevent(event_id: int) -> InvalidationReason | None:
    """Map a Win32 WinEvent ID to an InvalidationReason, if relevant."""
    return _EVENT_REASON_MAP.get(event_id)


def _bind_user32(callback_type):
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.SetWinEventHook.argtypes = (
        wintypes.DWORD, wintypes.DWORD, wintypes.HMODULE, callback_type,
        wintypes.DWORD, wintypes.DWORD, wintypes.DWORD,
    )
    user32.SetWinEventHook.restype = wintypes.HANDLE
    user32.UnhookWinEvent.argtypes = (wintypes.HANDLE,)
    user32.UnhookWinEvent.restype = wintypes.BOOL
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.IsChild.argtypes = (wintypes.HWND, wintypes.HWND)
    user32.IsWindow.argtypes = (wintypes.HWND,)
    user32.GetWindowThreadProcessId.argtypes = (wintypes.HWND, ctypes.POINTER(wintypes.DWORD))
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    return user32


class UiaEvents:
    """Manages out-of-context WinEvent hooks tied to a single owning thread."""

    def __init__(self, on_event: Callable[[int, InvalidationReason], None]) -> None:
        self._on_event = on_event
        self._owner_thread_id: int | None = None
        self._hooks: list[int] = []
        self._callback_ref = None
        self._user32 = None
        self._target: OwnerKey | None = None
        self._foreground = False
        self._failure: Exception | None = None
        self._dispatch_depth = 0

    @classmethod
    def for_window(cls, index: WindowIndex, owner: OwnerKey) -> UiaEvents:
        """Bind invalidations to one window lifetime, including loss of focus.

        Call subscribe, pump messages and unsubscribe on the same thread.
        A root destroy notification releases the hooks automatically.
        """
        def invalidate(hwnd: int, reason: InvalidationReason) -> None:
            index.invalidate(hwnd, reason, expected_pid=owner.pid,
                             expected_start_ms=owner.process_start_ms)

        events = cls(invalidate)
        events._target = owner
        return events

    def check(self) -> None:
        """Surface failures outside the ctypes callback on the message pump."""
        if self._failure is not None:
            raise self._failure

    def _verify_owner(self) -> None:
        import psutil

        owner = self._target
        if owner is None:
            return
        pid = wintypes.DWORD()
        if (not self._user32.GetWindowThreadProcessId(owner.hwnd, ctypes.byref(pid))
                or pid.value != owner.pid
                or round(psutil.Process(pid.value).create_time() * 1000) != owner.process_start_ms):
            raise RuntimeError("Window ownership changed before subscription")

    def _route(self, event: int, hwnd: int, object_id: int, child_id: int) -> None:
        reason = reason_for_winevent(event)
        if reason is None:
            return
        owner = self._target
        if event == _EVENT_SYSTEM_FOREGROUND:
            # This event names the new window. Revoke the old window's IDs too,
            # without inspecting the unrelated window or forwarding its handle.
            if owner is not None:
                focused = hwnd == owner.hwnd
                if self._foreground == focused:
                    return
                self._foreground = focused
                hwnd = owner.hwnd
        else:
            if not hwnd or object_id not in (_OBJID_WINDOW, _OBJID_CLIENT):
                return
            if reason == InvalidationReason.CLOSE and (object_id != _OBJID_WINDOW or child_id):
                reason = InvalidationReason.STRUCTURE
            if owner is not None and hwnd != owner.hwnd:
                # At delivery an already-destroyed child may have lost its
                # parent. Invalidate structure conservatively within this PID.
                if not self._user32.IsChild(owner.hwnd, hwnd) and not (
                    event == _EVENT_OBJECT_DESTROY and not self._user32.IsWindow(hwnd)
                ):
                    return
                if reason == InvalidationReason.CLOSE:
                    reason = InvalidationReason.STRUCTURE
                hwnd = owner.hwnd

        if hwnd:
            try:
                self._on_event(hwnd, reason)
            finally:
                if owner is not None and reason == InvalidationReason.CLOSE:
                    self.unsubscribe()

    @property
    def active_hook_count(self) -> int:
        return len(self._hooks)

    def subscribe(self, pid: int = 0) -> int:
        """Install WinEvent hooks on the calling thread. Returns count of active hooks."""
        if pid < 0:
            raise ValueError("pid must be non-negative")
        if self._hooks:
            raise RuntimeError("UiaEvents hooks are already subscribed")
        if sys.platform != "win32":
            raise RuntimeError("WinEvent hooks are only supported on Windows.")

        if self._target is not None:
            if pid not in (0, self._target.pid):
                raise ValueError("Subscription PID does not match the target")
            pid = self._target.pid
        self._failure = None
        win_event_proc = ctypes.WINFUNCTYPE(
            None,
            wintypes.HANDLE,
            wintypes.DWORD,
            wintypes.HWND,
            wintypes.LONG,
            wintypes.LONG,
            wintypes.DWORD,
            wintypes.DWORD,
        )

        def _dispatch(hook, event, hwnd, id_object, id_child, _thread, _time) -> None:
            if hook in self._hooks:
                self._dispatch_depth += 1
                try:
                    self._route(event, int(hwnd or 0), id_object, id_child)
                except Exception as exc:
                    # Exceptions cannot propagate across a Win32 callback.
                    if self._failure is None:
                        self._failure = exc
                finally:
                    self._dispatch_depth -= 1

        self._user32 = _bind_user32(win_event_proc)
        self._verify_owner()
        self._owner_thread_id = threading.get_ident()
        self._callback_ref = win_event_proc(_dispatch)
        ranges = (
            (_EVENT_SYSTEM_FOREGROUND, _EVENT_SYSTEM_FOREGROUND, 0),
            (_EVENT_OBJECT_CREATE, _EVENT_OBJECT_LOCATIONCHANGE, pid),
        )
        try:
            for ev_min, ev_max, target_pid in ranges:
                handle = self._user32.SetWinEventHook(
                    ev_min,
                    ev_max,
                    None,
                    self._callback_ref,
                    target_pid,
                    0,
                    _WINEVENT_OUTOFCONTEXT,
                )
                if not handle:
                    raise ctypes.WinError(ctypes.get_last_error())
                self._hooks.append(int(handle))
            if self._target is not None:
                self._verify_owner()
                self._foreground = self._user32.GetForegroundWindow() == self._target.hwnd
            return len(self._hooks)
        except Exception:
            self.unsubscribe()
            raise

    def unsubscribe(self) -> None:
        """Unhook every installed handle on the owning thread."""
        if not self._hooks:
            self._callback_ref = None
            self._owner_thread_id = None
            return
        if self._owner_thread_id is not None and threading.get_ident() != self._owner_thread_id:
            raise RuntimeError("UiaEvents.unsubscribe must be called on the owning thread")
        failures = []
        for handle in tuple(self._hooks):
            if self._user32.UnhookWinEvent(handle):
                self._hooks.remove(handle)
            else:
                failures.append(ctypes.get_last_error())
        if failures:
            # Retain failed handles and the callback so removal can be retried.
            raise OSError(f"UnhookWinEvent failed for {len(failures)} hook(s): {failures}")
        # Retain the callback until the native stack has unwound after CLOSE.
        if not self._dispatch_depth:
            self._callback_ref = None
        self._owner_thread_id = None
