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

from runtime.windows import InvalidationReason

# WinEvent constants
_EVENT_SYSTEM_FOREGROUND = 0x0003
_EVENT_OBJECT_DESTROY = 0x8001
_EVENT_OBJECT_SHOW = 0x8002
_EVENT_OBJECT_HIDE = 0x8003
_EVENT_OBJECT_REORDER = 0x8004
_EVENT_OBJECT_LOCATIONCHANGE = 0x800B
_WINEVENT_OUTOFCONTEXT = 0x0000
_OBJID_WINDOW = 0

_EVENT_REASON_MAP = {
    _EVENT_SYSTEM_FOREGROUND: InvalidationReason.FOCUS,
    _EVENT_OBJECT_DESTROY: InvalidationReason.CLOSE,
    _EVENT_OBJECT_LOCATIONCHANGE: InvalidationReason.LAYOUT,
    _EVENT_OBJECT_SHOW: InvalidationReason.STRUCTURE,
    _EVENT_OBJECT_HIDE: InvalidationReason.STRUCTURE,
    _EVENT_OBJECT_REORDER: InvalidationReason.STRUCTURE,
}


def reason_for_winevent(event_id: int) -> InvalidationReason | None:
    """Map a Win32 WinEvent ID to an InvalidationReason, if relevant."""
    return _EVENT_REASON_MAP.get(event_id)


class UiaEvents:
    """Manages out-of-context WinEvent hooks tied to a single owning thread."""

    def __init__(self, on_event: Callable[[int, InvalidationReason], None]) -> None:
        self._on_event = on_event
        self._owner_thread_id: int | None = None
        self._hooks: list[int] = []
        self._callback_ref = None
        self._user32 = None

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

        self._owner_thread_id = threading.get_ident()
        self._user32 = ctypes.WinDLL("user32", use_last_error=True)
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

        def _dispatch(_hook, event, hwnd, id_object, _id_child, _thread, _time) -> None:
            reason = reason_for_winevent(int(event))
            if reason is None:
                return
            if reason != InvalidationReason.FOCUS and int(id_object) != _OBJID_WINDOW:
                return
            hwnd_int = int(hwnd or 0)
            if hwnd_int > 0:
                self._on_event(hwnd_int, reason)

        self._callback_ref = win_event_proc(_dispatch)
        ranges = (
            (_EVENT_SYSTEM_FOREGROUND, _EVENT_SYSTEM_FOREGROUND, 0),
            (_EVENT_OBJECT_DESTROY, _EVENT_OBJECT_REORDER, pid),
            (_EVENT_OBJECT_LOCATIONCHANGE, _EVENT_OBJECT_LOCATIONCHANGE, pid),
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
                    raise OSError(f"SetWinEventHook failed for range {ev_min:#x}..{ev_max:#x}")
                self._hooks.append(int(handle))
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
        try:
            for handle in self._hooks:
                if self._user32 is not None:
                    self._user32.UnhookWinEvent(wintypes.HANDLE(handle))
        finally:
            self._hooks.clear()
            self._callback_ref = None
            self._owner_thread_id = None
