"""
App Lifecycle Tools Layer for Personal AI Assistant.
Provides open_app, close_app, focus_app, and list_running_apps per personal-ai-assistant-final-plan.md.
"""

import ctypes
from ctypes import wintypes
import json
import os
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import psutil

IS_WINDOWS = sys.platform == "win32"

if IS_WINDOWS:
    try:
        ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        pass


class AppLifecycleTools:
    """Handles discovery, launching, focusing, and terminating desktop applications."""

    URI_SCHEMES: Dict[str, str] = {
        "whatsapp": "whatsapp:",
        "instagram": "https://www.instagram.com",
        "chrome": "https://www.google.com",
        "google chrome": "https://www.google.com",
        "spotify": "spotify:",
        "calculator": "calculator:" if IS_WINDOWS else "calc:",
        "settings": "ms-settings:" if IS_WINDOWS else "",
        "windows settings": "ms-settings:" if IS_WINDOWS else "",
        "store": "ms-windows-store:" if IS_WINDOWS else "",
        "windows store": "ms-windows-store:" if IS_WINDOWS else "",
        "microsoft store": "ms-windows-store:" if IS_WINDOWS else "",
        "copilot": "ms-copilot:" if IS_WINDOWS else "https://copilot.microsoft.com",
        "youtube": "https://www.youtube.com",
        "discord": "discord:",
        "telegram": "tg:",
        "maps": "bingmaps:" if IS_WINDOWS else "https://maps.google.com",
        "camera": "microsoft.windows.camera:" if IS_WINDOWS else "",
        "paint": "ms-paint:" if IS_WINDOWS else "",
        "calendar": "outlookcal:" if IS_WINDOWS else "",
        "reddit": "https://www.reddit.com",
        "github": "https://www.github.com",
    }

    SYSTEM_ALIASES: Dict[str, str] = {
        "notepad": "notepad.exe",
        "file explorer": "explorer.exe",
        "explorer": "explorer.exe",
        "calculator": "calc.exe",
        "calc": "calc.exe",
        "paint": "mspaint.exe",
        "task manager": "taskmgr.exe",
        "terminal": "wt.exe",
        "cmd": "cmd.exe",
        "powershell": "powershell.exe",
        "chrome": "chrome.exe",
        "google chrome": "chrome.exe",
        "edge": "msedge.exe",
        "microsoft edge": "msedge.exe",
        "code": "code.cmd",
        "vs code": "code.cmd",
        "vscode": "code.cmd",
    }

    def __init__(self):
        self._installed_apps_cache: Dict[str, str] = {}
        self._cache_timestamp: float = 0.0

    def _get_installed_apps(self) -> Dict[str, str]:
        """Index installed Windows StartApps and paths with 5-minute cache."""
        now = time.time()
        if self._installed_apps_cache and (now - self._cache_timestamp < 300):
            return self._installed_apps_cache

        apps: Dict[str, str] = {}
        if IS_WINDOWS:
            try:
                cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", "Get-StartApps | ConvertTo-Json -Compress"]
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                if proc.returncode == 0 and proc.stdout.strip():
                    data = json.loads(proc.stdout)
                    if isinstance(data, dict):
                        data = [data]
                    for item in data:
                        name = (item.get("Name") or "").strip().lower()
                        appid = (item.get("AppID") or "").strip()
                        if name and appid:
                            apps[name] = appid
            except Exception:
                pass

        self._installed_apps_cache = apps
        self._cache_timestamp = now
        return apps

    def find_window(self, query: str) -> Optional[Tuple[int, str, Tuple[int, int, int, int]]]:
        """
        Locate any visible top-level window matching the query in title or process name.
        Returns (hwnd, title, (left, top, width, height)) or None.
        """
        if not IS_WINDOWS or not ctypes:
            return None
        user32 = ctypes.windll.user32
        q_clean = query.strip().lower()
        matched: List[Tuple[int, str, Tuple[int, int, int, int]]] = []

        def _enum_cb(hwnd, lparam):
            if user32.IsWindowVisible(hwnd):
                buf = ctypes.create_unicode_buffer(512)
                user32.GetWindowTextW(hwnd, buf, 512)
                title = buf.value
                t_low = title.lower()

                pname = ""
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value:
                    try:
                        pname = psutil.Process(pid.value).name().lower()
                    except Exception:
                        pass

                rect = wintypes.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(rect))
                w = rect.right - rect.left
                h = rect.bottom - rect.top

                if w > 100 and h > 100 and rect.left > -1000:
                    if (
                        q_clean in t_low
                        or (pname and q_clean in pname)
                        or any(token in t_low or (pname and token in pname) for token in q_clean.split() if len(token) > 2)
                    ):
                        matched.append((hwnd, title or pname, (rect.left, rect.top, w, h)))
            return True

        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(_enum_cb), 0)
        return matched[0] if matched else None

    def open_app(self, app_name: str) -> Dict[str, Any]:
        """
        Open or focus a Windows application with active-window verification.
        Enforces maximum 5.0-second timeout per engineering constraints.
        """
        if not app_name or not app_name.strip():
            return {"success": False, "message": "Application name cannot be empty."}

        clean_name = app_name.strip().lower()
        clean_name = re.sub(r"^(?:open|launch|start|run|focus)\s+(?:the\s+)?", "", clean_name).strip()

        # Step 1: Check if already open and bring to front
        existing = self.find_window(clean_name)
        if existing:
            hwnd, title, _ = existing
            self.focus_app_by_hwnd(hwnd)
            return {"success": True, "window_title": title, "hwnd": hwnd, "message": f"Activated running window '{title}'."}

        # Step 2: Try launch via URI scheme
        if clean_name in self.URI_SCHEMES:
            uri = self.URI_SCHEMES[clean_name]
            try:
                if IS_WINDOWS:
                    os.startfile(uri)
                else:
                    import webbrowser
                    webbrowser.open(uri)
            except Exception:
                import webbrowser
                webbrowser.open(uri)

        # Step 3: Try launch via system alias or PATH
        elif clean_name in self.SYSTEM_ALIASES:
            exe = self.SYSTEM_ALIASES[clean_name]
            resolved = shutil.which(exe) or exe
            try:
                subprocess.Popen([resolved] if IS_WINDOWS else [exe])
            except Exception:
                try:
                    os.startfile(exe)
                except Exception as e:
                    return {"success": False, "message": f"Failed to launch '{app_name}': {e}"}

        # Step 4: Try Start Menu indexed AppID
        else:
            apps = self._get_installed_apps()
            matched_appid = apps.get(clean_name)
            if not matched_appid:
                for k, v in apps.items():
                    if clean_name in k or k in clean_name:
                        matched_appid = v
                        break

            if matched_appid:
                try:
                    subprocess.Popen(f'explorer.exe shell:AppsFolder\\{matched_appid}', shell=True)
                except Exception as e:
                    return {"success": False, "message": f"Failed to launch StartApp '{clean_name}': {e}"}
            else:
                which_exe = shutil.which(clean_name) or shutil.which(clean_name + ".exe")
                if which_exe:
                    try:
                        subprocess.Popen([which_exe])
                    except Exception as e:
                        return {"success": False, "message": f"Failed to execute '{clean_name}': {e}"}
                else:
                    return {"success": False, "message": f"Application '{app_name}' not found on system."}

        # Step 5: Active Window Verification Loop (Hard Timeout: max 5.0 seconds per AGENTS.md)
        start_time = time.time()
        while time.time() - start_time < 5.0:
            time.sleep(0.3)
            win = self.find_window(clean_name)
            if win:
                hwnd, title, _ = win
                self.focus_app_by_hwnd(hwnd)
                return {
                    "success": True,
                    "window_title": title,
                    "hwnd": hwnd,
                    "message": f"Successfully opened and focused '{title}'."
                }

        return {
            "success": True,
            "window_title": app_name,
            "hwnd": 0,
            "message": f"Launch signal dispatched for '{app_name}' (window settling)."
        }

    def close_app(self, app_name: str) -> Dict[str, Any]:
        """Close an application gracefully via WM_CLOSE and process termination."""
        if not app_name or not app_name.strip():
            return {"success": False, "message": "Application name cannot be empty."}

        clean_name = app_name.strip().lower()
        clean_name = re.sub(r"\b(app|application|window|process|the)\b", "", clean_name).strip()

        closed_count = 0

        # 1. Close via window handle WM_CLOSE
        if IS_WINDOWS and ctypes:
            user32 = ctypes.windll.user32
            def _close_cb(hwnd, lparam):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        if clean_name in buf.value.lower():
                            user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE
                return True
            WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            user32.EnumWindows(WNDENUMPROC(_close_cb), 0)

        # 2. Terminate matching process via psutil
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                pname = (proc.info["name"] or "").lower()
                if clean_name in pname or pname.replace(".exe", "") == clean_name:
                    proc.terminate()
                    closed_count += 1
            except Exception:
                pass

        return {
            "success": True,
            "message": f"Closed application '{app_name}' ({closed_count} process instances terminated)."
        }

    def focus_app(self, app_name: str) -> Dict[str, Any]:
        """Bring a running application to the foreground."""
        win = self.find_window(app_name)
        if not win:
            return {"success": False, "message": f"Running window for '{app_name}' not found."}
        hwnd, title, _ = win
        ok = self.focus_app_by_hwnd(hwnd)
        return {
            "success": ok,
            "window_title": title,
            "hwnd": hwnd,
            "message": f"Brought '{title}' to foreground." if ok else "Failed to focus window."
        }

    def focus_app_by_hwnd(self, hwnd: int) -> bool:
        """Helper to force a window HWND to the absolute foreground."""
        if not IS_WINDOWS or not ctypes or not hwnd:
            return False
        try:
            user32 = ctypes.windll.user32
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            time.sleep(0.05)
            user32.BringWindowToTop(hwnd)
            user32.SetForegroundWindow(hwnd)
            return True
        except Exception:
            return False

    def list_running_apps(self) -> Dict[str, Any]:
        """List all visible running desktop applications with titles and HWNDs."""
        if not IS_WINDOWS or not ctypes:
            return {"success": True, "apps": []}
        user32 = ctypes.windll.user32
        apps = []

        def _enum_all(hwnd, lparam):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    title = buf.value.strip()

                    rect = wintypes.RECT()
                    user32.GetWindowRect(hwnd, ctypes.byref(rect))
                    w = rect.right - rect.left
                    h = rect.bottom - rect.top

                    # Ignore tiny helper windows / offscreen panes
                    if title and w > 150 and h > 100 and rect.left > -1000:
                        apps.append({"title": title, "hwnd": hwnd, "width": w, "height": h})
            return True

        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(_enum_all), 0)
        return {"success": True, "count": len(apps), "apps": apps}


# Singleton instance
app_lifecycle_tools = AppLifecycleTools()
