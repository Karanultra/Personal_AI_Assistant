"""Read-only Windows UI Automation reader (P03-T01).

Strictly read-only: exposes no click, invoke, set-value, or input-dispatch methods.
COM is initialized and uninitialized strictly on the owning thread/process.
"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import sys
import time
import uuid

from automation.models import (
    MAX_CONTROLS,
    MAX_DEPTH,
    MAX_READ_SECONDS,
    MAX_TITLE_LEN,
    ControlDescriptor,
    Rect,
    SnapshotResult,
    WindowIdentity,
)

# UI Automation pattern & control-type constants
_UIA_INVOKE_PATTERN = 10000
_UIA_VALUE_PATTERN = 10002
_UIA_TOGGLE_PATTERN = 10015
_UIA_SELECTION_ITEM_PATTERN = 10010
_UIA_TEXT_PATTERN = 10014

_PATTERN_NAMES = (
    (_UIA_INVOKE_PATTERN, "Invoke"),
    (_UIA_VALUE_PATTERN, "Value"),
    (_UIA_TOGGLE_PATTERN, "Toggle"),
    (_UIA_SELECTION_ITEM_PATTERN, "SelectionItem"),
    (_UIA_TEXT_PATTERN, "Text"),
)

_CONTROL_TYPE_NAMES = {
    50000: "Button",
    50001: "Calendar",
    50002: "CheckBox",
    50003: "ComboBox",
    50004: "Edit",
    50005: "Hyperlink",
    50006: "Image",
    50007: "ListItem",
    50008: "List",
    50009: "Menu",
    50010: "MenuBar",
    50011: "MenuItem",
    50012: "ProgressBar",
    50013: "RadioButton",
    50014: "ScrollBar",
    50015: "Slider",
    50016: "Spinner",
    50017: "StatusBar",
    50018: "Tab",
    50019: "TabItem",
    50020: "Text",
    50021: "ToolBar",
    50022: "ToolTip",
    50023: "Tree",
    50024: "TreeItem",
    50025: "Custom",
    50026: "Group",
    50027: "Thumb",
    50028: "DataGrid",
    50029: "DataItem",
    50030: "Document",
    50031: "SplitButton",
    50032: "Window",
    50033: "Pane",
    50034: "Header",
    50035: "HeaderItem",
    50036: "Table",
    50037: "TitleBar",
    50038: "Separator",
}


def _window_identity(hwnd: int) -> WindowIdentity:
    """Resolve stable PID, process start time (ms), and title for a live Win32 HWND."""
    if sys.platform != "win32":
        raise RuntimeError("Windows UI Automation is only supported on Windows.")
    import psutil

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    if not user32.IsWindow(wintypes.HWND(hwnd)):
        raise ValueError(f"HWND {hwnd} is not a valid live window.")

    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(wintypes.HWND(hwnd), ctypes.byref(pid))
    if pid.value <= 0:
        raise ValueError(f"Could not resolve owning PID for HWND {hwnd}.")

    proc = psutil.Process(pid.value)
    start_ms = int(round(proc.create_time() * 1000))

    buf = ctypes.create_unicode_buffer(MAX_TITLE_LEN + 1)
    user32.GetWindowTextW(wintypes.HWND(hwnd), buf, len(buf))
    return WindowIdentity(hwnd=hwnd, pid=pid.value, process_start_ms=start_ms, title=buf.value)


def _foreground_identity(window: WindowIdentity) -> WindowIdentity | None:
    """Do not collect the title of an unrelated foreground window."""
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = wintypes.HWND
    return window if user32.GetForegroundWindow() == window.hwnd else None


class UiaReader:
    """Reads bounded, plain-data control descriptors for one explicit Win32 window."""

    def __init__(
        self,
        *,
        max_controls: int = MAX_CONTROLS,
        max_depth: int = MAX_DEPTH,
        timeout_s: float = MAX_READ_SECONDS,
    ) -> None:
        if not 1 <= max_controls <= MAX_CONTROLS:
            raise ValueError(f"max_controls must be in 1..{MAX_CONTROLS}")
        if not 1 <= max_depth <= MAX_DEPTH:
            raise ValueError(f"max_depth must be in 1..{MAX_DEPTH}")
        if not 0.1 <= timeout_s <= MAX_READ_SECONDS:
            raise ValueError(f"timeout_s must be in 0.1..{MAX_READ_SECONDS}")
        self.max_controls = max_controls
        self.max_depth = max_depth
        self.timeout_s = timeout_s

    def read(self, hwnd: int) -> SnapshotResult:
        """Inspect `hwnd` strictly on the calling thread with isolated COM init/uninit."""
        obs_id = uuid.uuid4().hex
        source_ns = time.perf_counter_ns()
        if sys.platform != "win32":
            return SnapshotResult(
                observation_id=obs_id,
                source_ns=source_ns,
                window=None,
                focus_identity=None,
                error="UiaReader.read requires Windows.",
            )

        try:
            import comtypes

            # The isolated worker selects MTA before the first comtypes import.
            comtypes.CoInitializeEx()
            try:
                return self._read_tree(hwnd, obs_id, source_ns)
            finally:
                comtypes.CoUninitialize()
        except Exception as exc:
            # An incomplete observation must not retain partial control identities.
            return SnapshotResult(
                observation_id=obs_id, source_ns=source_ns, window=None,
                focus_identity=None, error=f"{type(exc).__name__}: {exc}",
            )

    def _read_tree(self, hwnd: int, obs_id: str, source_ns: int) -> SnapshotResult:
        import comtypes.client

        deadline = source_ns / 1e9 + self.timeout_s
        controls: list[ControlDescriptor] = []
        truncated = False
        window_id = _window_identity(hwnd)
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        uia_mod = comtypes.client.GetModule("UIAutomationCore.dll")
        uia = comtypes.client.CreateObject(
            uia_mod.CUIAutomation._reg_clsid_,
            interface=uia_mod.IUIAutomation,
        )
        root = uia.ElementFromHandle(wintypes.HWND(hwnd))
        if not root or root.CurrentNativeWindowHandle != hwnd:
            raise RuntimeError("UI Automation did not return the requested window")
        walker = uia.ControlViewWalker

        stack: list[tuple[object, int]] = [(root, 0)]
        while stack:
            if time.monotonic() >= deadline or len(controls) >= self.max_controls:
                truncated = True
                break
            el, depth = stack.pop()
            if el.CurrentProcessId != window_id.pid:
                raise RuntimeError("UI Automation element belongs to a different process")
            native = el.CurrentNativeWindowHandle
            if native and native != hwnd and not user32.IsChild(
                wintypes.HWND(hwnd), wintypes.HWND(native)
            ):
                raise RuntimeError("UI Automation element is outside the requested window")

            is_password = bool(getattr(el, "CurrentIsPassword", False))
            rect_obj = getattr(el, "CurrentBoundingRectangle", None)
            rect = (
                Rect(
                    left=int(rect_obj.left),
                    top=int(rect_obj.top),
                    right=int(rect_obj.right),
                    bottom=int(rect_obj.bottom),
                )
                if rect_obj is not None
                else None
            )
            ctype = int(getattr(el, "CurrentControlType", 0) or 0)
            patterns: list[str] = []
            value_text: str | None = None

            for pat_id, pat_name in _PATTERN_NAMES:
                try:
                    pat = el.GetCurrentPattern(pat_id)
                    # comtypes represents a null interface as a false pointer.
                    if pat:
                        patterns.append(pat_name)
                        if pat_id == _UIA_VALUE_PATTERN and not is_password:
                            val_iface = pat.QueryInterface(uia_mod.IUIAutomationValuePattern)
                            value_text = str(val_iface.CurrentValue or "")
                except Exception:
                    continue

            controls.append(
                ControlDescriptor(
                    local_id=f"{obs_id}:{len(controls)}",
                    hwnd=window_id.hwnd,
                    pid=window_id.pid,
                    process_start_ms=window_id.process_start_ms,
                    control_type=_CONTROL_TYPE_NAMES.get(ctype, f"Type({ctype})"),
                    name=str(getattr(el, "CurrentName", "") or ""),
                    automation_id=str(getattr(el, "CurrentAutomationId", "") or ""),
                    class_name=str(getattr(el, "CurrentClassName", "") or ""),
                    rect=rect,
                    enabled=bool(getattr(el, "CurrentIsEnabled", False)),
                    offscreen=bool(getattr(el, "CurrentIsOffscreen", False)),
                    is_password=is_password,
                    value=value_text,
                    patterns=tuple(patterns),
                )
            )

            # Keep at most one pending sibling per level, even for wide trees.
            if depth:
                sibling = walker.GetNextSiblingElement(el)
                if sibling:
                    stack.append((sibling, depth))
            child = walker.GetFirstChildElement(el)
            if child:
                if depth >= self.max_depth:
                    truncated = True
                else:
                    stack.append((child, depth + 1))

        current = _window_identity(hwnd)
        if (current.pid, current.process_start_ms) != (window_id.pid, window_id.process_start_ms):
            raise RuntimeError("Window owner changed during UI Automation read")

        return SnapshotResult(
            observation_id=obs_id,
            source_ns=source_ns,
            window=window_id,
            focus_identity=_foreground_identity(window_id),
            controls=tuple(controls),
            truncated=truncated,
        )
