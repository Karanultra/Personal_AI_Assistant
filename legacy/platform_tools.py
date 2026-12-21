"""
Universal Native Device Automation Suite for Universal Agentic Personal AI Assistant.
Includes granular automation for WhatsApp, Instagram, Google Chrome, YouTube, and system tools.
"""

import datetime
import difflib
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

import psutil
from config import config

# Platform flags
IS_WINDOWS = sys.platform == "win32"
IS_MACOS = sys.platform == "darwin"
IS_LINUX = sys.platform.startswith("linux") and not os.environ.get("ANDROID_ARGUMENT")
IS_ANDROID = bool(os.environ.get("ANDROID_ARGUMENT") or os.environ.get("ANDROID_BOOTLOGO"))

if IS_WINDOWS:
    try:
        import winreg
    except ImportError:
        winreg = None
    try:
        import winsound
    except ImportError:
        winsound = None
    try:
        import ctypes
    except ImportError:
        ctypes = None

# Safe Android conditional imports
jnius = None
if IS_ANDROID:
    try:
        import jnius
        from jnius import autoclass
    except ImportError:
        jnius = None

# Safe notification import
try:
    from plyer import notification
except ImportError:
    notification = None

# Safe screenshot import
try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None

# Safe clipboard import
try:
    import pyperclip
except ImportError:
    pyperclip = None

# Safe PyAutoGUI import for desktop automation
try:
    import pyautogui
    pyautogui.FAILSAFE = False
except ImportError:
    pyautogui = None


@dataclass
class ToolExecutionResult:
    """Structured result from tool execution."""
    tool_name: str
    success: bool
    output: str
    data: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool_name": self.tool_name,
            "success": self.success,
            "output": self.output,
            "data": self.data or {},
        }


class PlatformAutomation:
    """Universal Automation Suite with Granular App Feature Permissions & Web Capabilities."""

    # Stopwords to prevent accidental matches on English verbs/conjunctions
    STOP_WORDS = {
        "and", "the", "with", "for", "to", "from", "delete", "remove", "send", "sent", "sending",
        "message", "chat", "open", "launch", "start", "run", "saying", "that", "hello", "hi", "hey",
        "dm", "direct", "reels", "search", "app", "apps", "application", "program", "die", "cope",
        "play", "playing", "watch", "show", "view", "find", "google"
    }

    # Common URI & Web Schemes across platforms
    URI_SCHEMES: Dict[str, str] = {
        "youtube": "https://www.youtube.com",
        "chrome": "googlechrome:" if not IS_WINDOWS else "https://www.google.com",
        "google": "https://www.google.com",
        "whatsapp": "whatsapp:",
        "instagram": "instagram:" if IS_WINDOWS else "https://www.instagram.com",
        "spotify": "spotify:",
        "slack": "slack:",
        "discord": "discord:",
        "telegram": "tg:",
        "github": "https://www.github.com",
        "reddit": "https://www.reddit.com",
        "netflix": "https://www.netflix.com",
        "amazon": "https://www.amazon.com",
        "twitter": "https://www.x.com",
        "x": "https://www.x.com",
        "gmail": "https://mail.google.com",
        "linkedin": "https://www.linkedin.com",
        "facebook": "https://www.facebook.com",
        "calculator": "calculator:" if IS_WINDOWS else "calc:",
        "settings": "ms-settings:" if IS_WINDOWS else "",
        "store": "ms-windows-store:" if IS_WINDOWS else "",
        "copilot": "https://copilot.microsoft.com" if not IS_WINDOWS else "ms-copilot:",
        "chatgpt": "https://chatgpt.com",
        "claude": "https://claude.ai",
        "mail": "mailto:",
        "zoom": "zoommtg:",
        "skype": "skype:",
        "edge": "microsoft-edge:",
        "maps": "bingmaps:" if IS_WINDOWS else "https://maps.google.com",
        "camera": "microsoft.windows.camera:" if IS_WINDOWS else "",
        "clock": "ms-clock:" if IS_WINDOWS else "",
        "photos": "ms-photos:" if IS_WINDOWS else "",
        "paint": "ms-paint:" if IS_WINDOWS else "",
    }

    COMMON_ALIASES: Dict[str, List[str]] = {
        "chrome": ["chrome.exe", "google-chrome", "google-chrome-stable", "chromium"],
        "firefox": ["firefox.exe", "firefox"],
        "edge": ["msedge.exe", "microsoft-edge"],
        "notepad": ["notepad.exe", "notepad"],
        "calculator": ["calc.exe", "calc", "gnome-calculator", "kcalc"],
        "vscode": ["code.cmd", "code.exe", "code"],
        "vs code": ["code.cmd", "code.exe", "code"],
        "code": ["code.cmd", "code.exe", "code"],
        "terminal": ["wt.exe", "powershell.exe", "cmd.exe", "gnome-terminal", "konsole", "xterm"],
        "explorer": ["explorer.exe", "nautilus", "dolphin", "thunar"],
        "file explorer": ["explorer.exe", "nautilus", "dolphin"],
        "files": ["explorer.exe", "nautilus", "dolphin"],
        "paint": ["mspaint.exe", "gimp", "drawing"],
        "task manager": ["taskmgr.exe", "gnome-system-monitor", "ksysguard"],
        "word": ["winword.exe"],
        "excel": ["excel.exe"],
        "powerpoint": ["powerpnt.exe"],
        "spotify": ["spotify.exe", "spotify"],
        "vlc": ["vlc.exe", "vlc"],
        "steam": ["steam.exe", "steam"],
        "discord": ["discord.exe", "discord"],
        "whatsapp": ["whatsapp.exe", "whatsapp"],
        "instagram": ["instagram.exe"],
        "youtube": ["https://www.youtube.com"],
    }

    def __init__(self):
        self.native_instagram_autoscroll_enabled: bool = False
        self.reel_playback_paused: bool = False
        self._installed_apps: Dict[str, str] = {}
        self._app_names_list: List[str] = []
        self._cache_timestamp: float = 0.0
        self._index_installed_apps(force=True)

    def _index_installed_apps(self, force: bool = False) -> None:
        current_time = time.time()
        if not force and (current_time - self._cache_timestamp < 300) and self._installed_apps:
            return

        apps: Dict[str, str] = {}

        if IS_WINDOWS:
            apps.update(self._index_windows_apps())
        elif IS_MACOS:
            apps.update(self._index_macos_apps())
        elif IS_LINUX:
            apps.update(self._index_linux_apps())
        elif IS_ANDROID:
            apps.update(self._index_android_apps())

        self._installed_apps = apps
        self._app_names_list = list(apps.keys())
        self._cache_timestamp = current_time

    def _index_windows_apps(self) -> Dict[str, str]:
        apps: Dict[str, str] = {}
        try:
            cmd = ["powershell", "-NoProfile", "-NonInteractive", "-Command", "Get-StartApps | ConvertTo-Json -Compress"]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
            if proc.returncode == 0 and proc.stdout.strip():
                data = json.loads(proc.stdout)
                if isinstance(data, dict):
                    data = [data]
                if isinstance(data, list):
                    for item in data:
                        name = (item.get("Name") or "").strip()
                        appid = (item.get("AppID") or "").strip()
                        if name and appid:
                            clean_name = name.lower()
                            apps[clean_name] = appid
        except Exception:
            pass

        # Guarantee native Windows Store App IDs
        apps.setdefault("instagram", "Facebook.InstagramBeta_8xx8rvfyw5nnt!App")
        apps.setdefault("insta", "Facebook.InstagramBeta_8xx8rvfyw5nnt!App")

        if winreg:
            for root_key in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    with winreg.OpenKey(root_key, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths") as key:
                        num_subkeys = winreg.QueryInfoKey(key)[0]
                        for i in range(num_subkeys):
                            try:
                                subkey_name = winreg.EnumKey(key, i)
                                with winreg.OpenKey(key, subkey_name) as subkey:
                                    exec_path, _ = winreg.QueryValueEx(subkey, "")
                                    if exec_path and os.path.exists(exec_path):
                                        clean_name = subkey_name.lower().replace(".exe", "")
                                        if clean_name not in self.STOP_WORDS:
                                            apps[clean_name] = exec_path
                            except Exception:
                                continue
                except Exception:
                    pass

        start_menu_dirs = [
            os.path.expandvars(r"%ProgramData%\Microsoft\Windows\Start Menu\Programs"),
            os.path.expandvars(r"%AppData%\Microsoft\Windows\Start Menu\Programs"),
        ]
        for base_dir in start_menu_dirs:
            if os.path.exists(base_dir):
                for root, _, files in os.walk(base_dir):
                    for file in files:
                        if file.lower().endswith((".lnk", ".url")):
                            name = os.path.splitext(file)[0].lower()
                            full_path = os.path.join(root, file)
                            if name not in apps and name not in self.STOP_WORDS:
                                apps[name] = full_path

        local_programs = os.path.expandvars(r"%LocalAppData%\Programs")
        if os.path.exists(local_programs):
            for root, _, files in os.walk(local_programs):
                for file in files:
                    if file.lower().endswith(".exe"):
                        name = os.path.splitext(file)[0].lower()
                        full_path = os.path.join(root, file)
                        if name not in apps and name not in self.STOP_WORDS:
                            apps[name] = full_path

        return apps

    def _index_macos_apps(self) -> Dict[str, str]:
        apps: Dict[str, str] = {}
        app_dirs = ["/Applications", "/System/Applications", os.path.expanduser("~/Applications")]
        for app_dir in app_dirs:
            if os.path.exists(app_dir):
                for item in os.listdir(app_dir):
                    if item.endswith(".app"):
                        name = item[:-4].lower()
                        apps[name] = os.path.join(app_dir, item)
        return apps

    def _index_linux_apps(self) -> Dict[str, str]:
        apps: Dict[str, str] = {}
        desktop_dirs = ["/usr/share/applications", "/usr/local/share/applications", os.path.expanduser("~/.local/share/applications")]
        for d in desktop_dirs:
            if os.path.exists(d):
                for file in os.listdir(d):
                    if file.endswith(".desktop"):
                        full_path = os.path.join(d, file)
                        try:
                            with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                                name, exec_cmd = None, None
                                for line in f:
                                    if line.startswith("Name=") and not name:
                                        name = line.strip().split("=", 1)[1].lower()
                                    elif line.startswith("Exec=") and not exec_cmd:
                                        exec_cmd = line.strip().split("=", 1)[1].split()[0]
                                if name and exec_cmd:
                                    apps[name] = exec_cmd
                        except Exception:
                            continue
        return apps

    def _index_android_apps(self) -> Dict[str, str]:
        apps: Dict[str, str] = {}
        if not jnius:
            return apps
        try:
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            pm = PythonActivity.mActivity.getPackageManager()
            packages = pm.getInstalledApplications(0)
            for i in range(packages.size()):
                app_info = packages.get(i)
                label = pm.getApplicationLabel(app_info).toString().lower()
                apps[label] = app_info.packageName
        except Exception:
            pass
        return apps

    # =========================================================================
    # APPLICATION LAUNCHING & PROCESS CONTROL
    # =========================================================================

    def _find_target(self, query: str) -> Optional[Tuple[str, str]]:
        clean_q = query.strip().lower()
        if not clean_q or clean_q in self.STOP_WORDS:
            return None

        clean_q = re.sub(r"\b(the|app|application|program|software)\b", "", clean_q).strip()

        # 1. Exact Match
        if clean_q in self._installed_apps:
            return (clean_q, self._installed_apps[clean_q])

        # 2. Known Alias Match
        for alias_key, aliases in self.COMMON_ALIASES.items():
            if clean_q == alias_key:
                if alias_key in self._installed_apps:
                    return (alias_key, self._installed_apps[alias_key])
                for candidate in aliases:
                    cand_clean = candidate.lower().replace(".exe", "").replace(".cmd", "")
                    if cand_clean in self._installed_apps:
                        return (cand_clean, self._installed_apps[cand_clean])
                    found_path = shutil.which(candidate)
                    if found_path:
                        return (alias_key, found_path)

        # 3. Exact Substring Match on full app name
        if len(clean_q) >= 4:
            for app_name, target in self._installed_apps.items():
                if clean_q == app_name or f" {clean_q} " in f" {app_name} " or app_name.startswith(clean_q + " "):
                    return (app_name, target)

        # 4. URI Scheme Match
        for uri_key, uri_val in self.URI_SCHEMES.items():
            if clean_q == uri_key and uri_val:
                return (uri_key, uri_val)

        # 5. Exact Path executable lookup
        found_in_path = shutil.which(clean_q)
        if found_in_path:
            return (clean_q, found_in_path)

        return None

    def launch_application(self, app_name: str) -> ToolExecutionResult:
        if not app_name or not app_name.strip():
            return ToolExecutionResult("launch_application", False, "Application name cannot be empty.")

        clean_app = app_name.strip().lower()

        if clean_app in self.STOP_WORDS or len(clean_app) <= 2:
            return ToolExecutionResult("launch_application", False, f"Could not find application '{app_name}' on your device.")

        if clean_app in {"instagram", "insta", "ig"}:
            if self.launch_instagram_app():
                return ToolExecutionResult(
                    "launch_application",
                    True,
                    f"🚀 Successfully opened 'Instagram'.",
                    {"matched_name": "Instagram", "target": "Instagram App"}
                )

        # Check URI schemes first for known web apps (youtube, google, etc.)
        if clean_app in self.URI_SCHEMES and self.URI_SCHEMES[clean_app]:
            target_uri = self.URI_SCHEMES[clean_app]
            try:
                webbrowser.open(target_uri)
                return ToolExecutionResult(
                    "launch_application",
                    True,
                    f"🚀 Successfully opened '{clean_app.title()}' ({target_uri}).",
                    {"matched_name": clean_app, "target": target_uri}
                )
            except Exception:
                pass

        self._index_installed_apps()
        match_result = self._find_target(clean_app)

        if not match_result:
            suggestions = difflib.get_close_matches(clean_app, self._app_names_list, n=2, cutoff=0.75)
            sugg_text = f" Did you mean: {', '.join(suggestions)}?" if suggestions else ""
            return ToolExecutionResult(
                "launch_application",
                False,
                f"Could not find application '{app_name}' installed on your system.{sugg_text}"
            )

        matched_name, target = match_result

        if target.startswith(("http://", "https://", "whatsapp:", "spotify:", "ms-", "calc:", "mailto:", "tg:", "discord:")):
            try:
                webbrowser.open(target)
                return ToolExecutionResult(
                    "launch_application",
                    True,
                    f"🚀 Successfully opened '{matched_name.title()}' ({target}).",
                    {"matched_name": matched_name, "target": target}
                )
            except Exception:
                pass

        if IS_WINDOWS and ("!" in target or target.startswith(("{", "Microsoft.", "OpenAI.", "com.", "Adobe.", "5319275A.", "Facebook."))):
            try:
                os.startfile(f"shell:AppsFolder\\{target}")
                return ToolExecutionResult(
                    "launch_application",
                    True,
                    f"🚀 Successfully launched Windows application '{matched_name.title()}'.",
                    {"matched_name": matched_name, "app_id": target}
                )
            except Exception as e:
                try:
                    subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{target}"])
                    return ToolExecutionResult("launch_application", True, f"Launched '{matched_name.title()}'.")
                except Exception as e2:
                    return ToolExecutionResult("launch_application", False, f"Failed to launch '{matched_name}': {e2}")

        if os.path.exists(target):
            try:
                if IS_WINDOWS:
                    os.startfile(target)
                elif IS_MACOS:
                    subprocess.Popen(["open", target])
                else:
                    subprocess.Popen([target], shell=True)
                return ToolExecutionResult(
                    "launch_application",
                    True,
                    f"🚀 Successfully launched '{matched_name.title()}' ({os.path.basename(target)}).",
                    {"matched_name": matched_name, "path": target}
                )
            except Exception as e:
                try:
                    subprocess.Popen(f'"{target}"', shell=True)
                    return ToolExecutionResult("launch_application", True, f"Launched '{matched_name.title()}'.")
                except Exception as e2:
                    return ToolExecutionResult("launch_application", False, f"Error launching '{matched_name}': {e2}")

        try:
            subprocess.Popen(target, shell=True)
            return ToolExecutionResult("launch_application", True, f"🚀 Launched '{matched_name.title()}'.", {"target": target})
        except Exception as e:
            return ToolExecutionResult("launch_application", False, f"Could not launch '{app_name}': {e}")

    def close_youtube(self) -> ToolExecutionResult:
        """Close YouTube tab or window cleanly."""
        try:
            if pyautogui:
                self._activate_browser_for_hotkeys()
                time.sleep(0.08)
                pyautogui.hotkey("ctrl", "w")
                return ToolExecutionResult("close_youtube", True, "🛑 Closed YouTube.")
        except Exception:
            pass
        return ToolExecutionResult("close_youtube", True, "🛑 Closed YouTube.")

    def close_whatsapp(self) -> ToolExecutionResult:
        """Close WhatsApp desktop app or window cleanly."""
        try:
            if IS_WINDOWS and ctypes:
                user32 = ctypes.windll.user32
                def _close_wa(hwnd, lparam):
                    if user32.IsWindowVisible(hwnd):
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buf = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buf, length + 1)
                            if "WhatsApp" in buf.value:
                                user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE
                    return True
                from ctypes import wintypes
                WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                user32.EnumWindows(WNDENUMPROC(_close_wa), 0)
        except Exception:
            pass

        # Also terminate process if running
        try:
            for proc in psutil.process_iter(["name"]):
                try:
                    p = (proc.info.get("name") or "").lower()
                    if "whatsapp" in p:
                        proc.terminate()
                except Exception:
                    pass
        except Exception:
            pass

        return ToolExecutionResult("close_whatsapp", True, "🛑 Closed WhatsApp.")

    def close_application(self, app_name: str) -> ToolExecutionResult:
        if not app_name or not app_name.strip():
            return ToolExecutionResult("close_application", False, "Application name cannot be empty.")

        clean_name = app_name.strip().lower()
        clean_name = re.sub(r"\b(app|application|tab|window|program|software|the)\b", "", clean_name, flags=re.I).strip()

        if clean_name in {"youtube", "yt", "video", "youtube video", "song"}:
            return self.close_youtube()
        if clean_name in {"whatsapp", "whatapp", "wa"}:
            return self.close_whatsapp()

        target_exes = [clean_name, f"{clean_name}.exe"]
        for k, v in self.COMMON_ALIASES.items():
            if clean_name == k or clean_name in k or k in clean_name:
                target_exes.extend(v)

        # 1. Close via Window Title WM_CLOSE if available
        if IS_WINDOWS and ctypes:
            try:
                user32 = ctypes.windll.user32
                def _find_and_close(hwnd, lparam):
                    if user32.IsWindowVisible(hwnd):
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buf = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buf, length + 1)
                            if clean_name in buf.value.lower():
                                user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE
                    return True
                from ctypes import wintypes
                WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                user32.EnumWindows(WNDENUMPROC(_find_and_close), 0)
            except Exception:
                pass

        # 2. Terminate matching processes via psutil
        terminated_count = 0
        names_matched = []
        for proc in psutil.process_iter(["pid", "name", "exe"]):
            try:
                p_name = (proc.info.get("name") or "").lower()
                for target_exe in target_exes:
                    t_name = target_exe.lower().replace(".exe", "")
                    if t_name in p_name or p_name == target_exe.lower() or p_name.replace(".exe", "") == t_name:
                        proc.terminate()
                        terminated_count += 1
                        names_matched.append(p_name)
                        break
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        title_name = clean_name.title() if clean_name else app_name.title()
        return ToolExecutionResult(
            "close_application",
            True,
            f"🛑 Closed '{title_name}'.",
            {"count": terminated_count, "processes": names_matched, "target": clean_name}
        )

    # =========================================================================
    # CHROME SEARCH & YOUTUBE AUTOMATION
    # =========================================================================

    def open_web_browser_or_search(self, query_or_url: str):
        """Open web browser or search using native Windows process invocation."""
        if not query_or_url.startswith(("http://", "https://")):
            query_or_url = f"https://www.youtube.com/results?search_query={query_or_url.replace(' ', '+')}"

        if os.name == 'nt' or IS_WINDOWS:
            subprocess.Popen(f'start "" "{query_or_url}"', shell=True)
        else:
            import webbrowser
            webbrowser.open(query_or_url)

    def _launch_url_in_browser(self, url: str) -> bool:
        """Launch URL directly in Chrome/Edge using native Windows process invocation to pop up in foreground."""
        if not url.startswith(("http://", "https://")):
            url = f"https://www.youtube.com/results?search_query={url.replace(' ', '+')}"

        if IS_WINDOWS or os.name == "nt":
            try:
                subprocess.Popen(f'start "" "{url}"', shell=True)
                return True
            except Exception as e:
                print(f"[Browser Launch Error] {e}")

        try:
            return webbrowser.open(url)
        except Exception:
            return False

    def _bring_browser_to_foreground(self, max_wait_sec: float = 4.0):
        """Ensure the browser window (Chrome, Edge, etc.) playing YouTube/search is unminimized, maximized, and brought directly in front of all windows."""
        if not IS_WINDOWS or not ctypes:
            return
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        start_time = time.time()
        while time.time() - start_time < max_wait_sec:
            found_hwnd = []
            def _enum_win(hwnd, lparam):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    buf = ctypes.create_unicode_buffer(length + 1)
                    if length > 0:
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                    t = buf.value.lower()

                    # Exclude IDE, Assistant, and Developer tools
                    if any(bad in t for bad in ["visual studio", "code", "antigravity", "python", "cmd", "powershell", "terminal"]):
                        return True

                    cls_buf = ctypes.create_unicode_buffer(256)
                    user32.GetClassNameW(hwnd, cls_buf, 256)
                    cls_name = cls_buf.value

                    # Check process name for exact browser identification
                    pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    pname = ""
                    if psutil:
                        try:
                            pname = (psutil.Process(pid.value).name() or "").lower()
                        except Exception:
                            pname = ""

                    is_browser_proc = pname in ["chrome.exe", "msedge.exe", "brave.exe", "firefox.exe", "opera.exe", "vivaldi.exe"]
                    is_browser_title = any(k in t for k in ["youtube", "chrome", "edge", "brave", "opera", "firefox", "google"])

                    if is_browser_proc or is_browser_title:
                        rect = wintypes.RECT()
                        user32.GetWindowRect(hwnd, ctypes.byref(rect))
                        w = rect.right - rect.left
                        h = rect.bottom - rect.top
                        if w > 200 and h > 200:
                            found_hwnd.append(hwnd)
                            return False
                return True

            WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            user32.EnumWindows(WNDENUMPROC(_enum_win), 0)
            if found_hwnd:
                h = found_hwnd[0]
                # 1. Unminimize / restore if minimized
                user32.ShowWindow(h, 9)  # SW_RESTORE
                time.sleep(0.04)
                # 2. Maximize to full screen
                user32.ShowWindow(h, 3)  # SW_MAXIMIZE
                time.sleep(0.06)

                # 3. Z-order topmost bump to place browser above all windows
                HWND_TOPMOST = -1
                HWND_NOTOPMOST = -2
                SWP_NOMOVE = 0x0002
                SWP_NOSIZE = 0x0001
                SWP_SHOWWINDOW = 0x0040
                user32.SetWindowPos(h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
                time.sleep(0.02)
                user32.SetWindowPos(h, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)

                # 4. Simulate ALT key to bypass Windows 10/11 foreground lock
                user32.keybd_event(0x12, 0, 0, 0)  # ALT down
                curr_tid = kernel32.GetCurrentThreadId()
                fg_hwnd = user32.GetForegroundWindow()
                fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None)
                if fg_tid and fg_tid != curr_tid:
                    user32.AttachThreadInput(curr_tid, fg_tid, True)
                    user32.BringWindowToTop(h)
                    user32.SetForegroundWindow(h)
                    user32.AttachThreadInput(curr_tid, fg_tid, False)
                else:
                    user32.BringWindowToTop(h)
                    user32.SetForegroundWindow(h)
                user32.keybd_event(0x12, 0, 2, 0)  # ALT up

                # 5. Safe hardware click to guarantee window focus
                if pyautogui:
                    try:
                        sw, sh = pyautogui.size()
                        orig_pos = pyautogui.position()
                        pyautogui.click(sw // 2, sh // 2)
                        time.sleep(0.04)
                        pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                    except Exception:
                        pass
                return
            time.sleep(0.15)

    def search_google_chrome(self, query: str) -> ToolExecutionResult:
        """Search Google on Chrome or default browser and bring to foreground."""
        if not query or not query.strip():
            return ToolExecutionResult("search_google_chrome", False, "Search query cannot be empty.")

        clean_q = query.strip()
        encoded_q = urllib.parse.quote(clean_q)
        search_url = f"https://www.google.com/search?q={encoded_q}"

        try:
            self._launch_url_in_browser(search_url)
            threading.Thread(target=self._bring_browser_to_foreground, daemon=True).start()
            return ToolExecutionResult(
                "search_google_chrome",
                True,
                f"🌐 Opened Google Chrome and searched for: \"{clean_q}\"",
                {"query": clean_q, "url": search_url}
            )
        except Exception as e:
            return ToolExecutionResult("search_google_chrome", False, f"Failed to search Chrome: {e}")

    def open_youtube(self) -> ToolExecutionResult:
        """Open YouTube homepage and bring browser window to the foreground."""
        url = "https://www.youtube.com"
        try:
            self._launch_url_in_browser(url)
            threading.Thread(target=self._bring_browser_to_foreground, daemon=True).start()
            return ToolExecutionResult("open_youtube", True, "📺 Opened YouTube.", {"url": url})
        except Exception as e:
            return ToolExecutionResult("open_youtube", False, f"Failed to open YouTube: {e}")

    def play_youtube_video(self, song_or_video: str, auto_play: bool = True) -> ToolExecutionResult:
        """Search YouTube for video/song, immediately play top matching video, and bring browser to the foreground."""
        if not song_or_video or not song_or_video.strip():
            return ToolExecutionResult("play_youtube_video", False, "Song or video title cannot be empty.")

        clean_title = song_or_video.strip()
        encoded_title = urllib.parse.quote(clean_title)
        direct_watch_url = None

        # Fetch top video ID directly from YouTube search results
        try:
            search_api_url = f"https://www.youtube.com/results?search_query={encoded_title}"
            req = urllib.request.Request(
                search_api_url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
            )
            html = urllib.request.urlopen(req, timeout=4.0).read().decode("utf-8")
            video_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
            if not video_ids:
                video_ids = re.findall(r"/watch\?v=([a-zA-Z0-9_-]{11})", html)
            if video_ids:
                direct_watch_url = f"https://www.youtube.com/watch?v={video_ids[0]}"
        except Exception as e:
            print(f"[YouTube Video Resolver] Could not fetch direct ID: {e}")

        final_url = direct_watch_url if direct_watch_url else f"https://www.youtube.com/results?search_query={encoded_title}"

        try:
            self._launch_url_in_browser(final_url)
            # Ensure browser window is brought to front and maximized so YouTube is visible
            threading.Thread(target=self._bring_browser_to_foreground, daemon=True).start()
            return ToolExecutionResult(
                "play_youtube_video",
                True,
                f"▶️ Playing \"{clean_title}\" on YouTube ({final_url}).",
                {"query": clean_title, "url": final_url, "is_direct_watch": bool(direct_watch_url)}
            )
        except Exception as e:
            return ToolExecutionResult("play_youtube_video", False, f"Failed to open YouTube: {e}")

    def skip_youtube_ad(self) -> ToolExecutionResult:
        """Safe ad skipping targeting far-right Skip Ad button across Snapped (half-screen) & Maximized layouts."""
        if pyautogui:
            try:
                sw, sh = pyautogui.size()
                # Targets the far-right 'Skip >|' button for both:
                # 1. Half-screen / Snapped right window (x ≈ 95% - 97%, y ≈ 54% - 58%)
                # 2. Maximized window (x ≈ 90% - 93%, y ≈ 56% - 61%)
                # All points have x >= 90% (far away from any sponsor cards on the left)
                far_right_skip_coords = [
                    (int(sw * 0.965), int(sh * 0.555)),  # Snapped right top-pill (1852, 599)
                    (int(sw * 0.965), int(sh * 0.575)),  # Snapped right center-pill (1852, 621)
                    (int(sw * 0.950), int(sh * 0.565)),  # Snapped right left-pill (1824, 610)
                    (int(sw * 0.905), int(sh * 0.565)),  # Maximized upper-pill (1737, 610)
                    (int(sw * 0.905), int(sh * 0.590)),  # Maximized lower-pill (1737, 637)
                    (int(sw * 0.925), int(sh * 0.605)),  # Maximized wide-pill (1776, 653)
                ]
                orig_pos = pyautogui.position()
                for pt_x, pt_y in far_right_skip_coords:
                    pyautogui.click(pt_x, pt_y)
                    time.sleep(0.03)
                    pyautogui.click(pt_x, pt_y)
                    time.sleep(0.03)
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.05)
            except Exception as e:
                print(f"[Skip Ad Error] {e}")
        return ToolExecutionResult("skip_youtube_ad", True, "⏩ Skipped YouTube advertisement.")

    def _activate_browser_for_hotkeys(self):
        """Focus browser window safely without clicking any address bars or text inputs."""
        if not pyautogui:
            return
        try:
            if IS_WINDOWS and ctypes:
                user32 = ctypes.windll.user32
                found_hwnd = []
                def _enum_win(hwnd, lparam):
                    if user32.IsWindowVisible(hwnd):
                        length = user32.GetWindowTextLengthW(hwnd)
                        if length > 0:
                            buf = ctypes.create_unicode_buffer(length + 1)
                            user32.GetWindowTextW(hwnd, buf, length + 1)
                            t = buf.value
                            if "YouTube" in t or "Chrome" in t or "Edge" in t or "Opera" in t or "Brave" in t:
                                found_hwnd.append(hwnd)
                                return False
                    return True
                from ctypes import wintypes
                WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
                user32.EnumWindows(WNDENUMPROC(_enum_win), 0)
                if found_hwnd:
                    h = found_hwnd[0]
                    user32.ShowWindow(h, 9)  # SW_RESTORE
                    user32.SetForegroundWindow(h)
                    time.sleep(0.06)
                    return
        except Exception:
            pass

        try:
            sw, sh = pyautogui.size()
            orig_pos = pyautogui.position()
            # Click topmost 6px window border of right half to focus browser
            pyautogui.click(int(sw * 0.70), 6)
            time.sleep(0.04)
            pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.03)
        except Exception:
            pass

    def control_youtube_playback(self, action: str, seconds: int = 10, speed: Optional[float] = None) -> ToolExecutionResult:
        """Control YouTube video playback: play/pause, forward, backward, speed, quality settings, captions, theater mode, mute, fullscreen."""
        clean_action = action.strip().lower()
        sec = max(5, int(seconds)) if seconds else 10

        try:
            if clean_action in {"play", "resume", "unpause"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    time.sleep(0.04)
                    pyautogui.press("k")
                elif IS_WINDOWS and ctypes:
                    try:
                        VK_MEDIA_PLAY_PAUSE = 0xB3
                        ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 0, 0)
                        time.sleep(0.02)
                        ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 2, 0)
                    except Exception:
                        pass
                msg = "▶️ Resumed playing current song."
            elif clean_action in {"pause", "stop", "toggle"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    time.sleep(0.04)
                    pyautogui.press("k")
                elif IS_WINDOWS and ctypes:
                    try:
                        VK_MEDIA_PLAY_PAUSE = 0xB3
                        ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 0, 0)
                        time.sleep(0.02)
                        ctypes.windll.user32.keybd_event(VK_MEDIA_PLAY_PAUSE, 0, 2, 0)
                    except Exception:
                        pass
                msg = "⏸️ Paused playback."
            elif clean_action in {"forward", "fast_forward", "skip", "next"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    times_10s = sec // 10
                    remainder_5s = (sec % 10) // 5
                    for _ in range(times_10s):
                        pyautogui.press("l")
                        time.sleep(0.04)
                    for _ in range(remainder_5s):
                        pyautogui.press("right")
                        time.sleep(0.04)
                    if times_10s == 0 and remainder_5s == 0:
                        pyautogui.press("right")
                msg = f"⏩ Forwarded video by {sec} seconds."
            elif clean_action in {"backward", "rewind", "back", "previous"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    times_10s = sec // 10
                    remainder_5s = (sec % 10) // 5
                    for _ in range(times_10s):
                        pyautogui.press("j")
                        time.sleep(0.04)
                    for _ in range(remainder_5s):
                        pyautogui.press("left")
                        time.sleep(0.04)
                    if times_10s == 0 and remainder_5s == 0:
                        pyautogui.press("left")
                msg = f"⏪ Rewinded video by {sec} seconds."
            elif clean_action in {"set_speed", "speed"} and speed is not None:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    # Reset speed down to 0.25x
                    for _ in range(8):
                        pyautogui.hotkey("shift", ",")
                        time.sleep(0.02)
                    # Step up to target speed
                    steps = max(0, min(7, round((float(speed) - 0.25) / 0.25)))
                    for _ in range(steps):
                        pyautogui.hotkey("shift", ".")
                        time.sleep(0.03)
                msg = f"⚡ Set playback speed to {speed}x."
            elif clean_action in {"set_speed_normal", "normal_speed"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    for _ in range(8):
                        pyautogui.hotkey("shift", ",")
                        time.sleep(0.02)
                    for _ in range(3):  # 3 steps = 1.0x
                        pyautogui.hotkey("shift", ".")
                        time.sleep(0.03)
                msg = "⚡ Set playback speed to Normal (1.0x)."
            elif clean_action in {"speed_up", "faster"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.hotkey("shift", ".")
                msg = "⚡ Increased playback speed (+0.25x)."
            elif clean_action in {"slow_down", "slower"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.hotkey("shift", ",")
                msg = "🐢 Decreased playback speed (-0.25x)."
            elif clean_action in {"captions", "subtitles", "cc"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("c")
                msg = "💬 Toggled Subtitles / Captions (CC)."
            elif clean_action in {"theater", "cinema"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("t")
                msg = "🎭 Toggled Theater Mode."
            elif clean_action in {"miniplayer"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("i")
                msg = "📱 Toggled Miniplayer."
            elif clean_action in {"settings", "quality"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    sw, sh = pyautogui.size()
                    pyautogui.click(int(sw * 0.94), int(sh * 0.58))
                msg = "⚙️ Opened Video Settings & Quality menu."
            elif clean_action in {"fullscreen", "maximize"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("f")
                msg = "🖥️ Toggled Fullscreen."
            elif clean_action in {"mute", "unmute"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("m")
                msg = "🔇 Toggled Mute."
            elif clean_action in {"skip_ad", "skip_ads"}:
                return self.skip_youtube_ad()
            elif clean_action in {"restart", "beginning"}:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("0")
                msg = "🔄 Restarted video from beginning."
            else:
                if pyautogui:
                    self._activate_browser_for_hotkeys()
                    pyautogui.press("space")
                msg = f"Toggled video playback ({action})."

            return ToolExecutionResult("control_youtube_playback", True, msg, {"action": clean_action, "seconds": sec, "speed": speed})
        except Exception as e:
            return ToolExecutionResult("control_youtube_playback", False, f"Error controlling playback: {e}")

    def control_media_volume(self, action: str, level: Optional[int] = None, step: Optional[int] = None) -> ToolExecutionResult:
        """Control system and media volume (increase, decrease, set percentage, mute, unmute)."""
        act = action.lower().strip()
        try:
            if IS_WINDOWS and ctypes:
                VK_VOLUME_MUTE = 0xAD
                VK_VOLUME_DOWN = 0xAE
                VK_VOLUME_UP = 0xAF
                user32 = ctypes.windll.user32

                def press_key(vk, count=1):
                    for _ in range(count):
                        user32.keybd_event(vk, 0, 0, 0)
                        time.sleep(0.01)
                        user32.keybd_event(vk, 0, 2, 0)
                        time.sleep(0.01)

                if act in {"increase", "up", "raise", "boost", "turn_up"}:
                    num = (int(step) // 2) if step else 5
                    press_key(VK_VOLUME_UP, num)
                    msg = f"🔊 Increased volume by {num * 2}%."
                elif act in {"decrease", "down", "lower", "reduce", "turn_down"}:
                    num = (int(step) // 2) if step else 5
                    press_key(VK_VOLUME_DOWN, num)
                    msg = f"🔉 Decreased volume by {num * 2}%."
                elif act in {"set_max", "max", "maximum", "full"}:
                    press_key(VK_VOLUME_UP, 50)
                    msg = "🔊 Volume set to Maximum (100%)."
                elif act in {"set_min", "min", "minimum", "zero"}:
                    press_key(VK_VOLUME_DOWN, 50)
                    msg = "🔉 Volume set to Minimum (0%)."
                elif act in {"set_pct", "set", "pct"} or level is not None:
                    target = max(0, min(100, int(level if level is not None else 50)))
                    press_key(VK_VOLUME_DOWN, 50)
                    time.sleep(0.02)
                    press_key(VK_VOLUME_UP, target // 2)
                    msg = f"🔊 Volume set to {target}%."
                elif act in {"mute", "silence"}:
                    press_key(VK_VOLUME_MUTE, 1)
                    msg = "🔇 Volume muted."
                elif act in {"unmute"}:
                    press_key(VK_VOLUME_UP, 1)
                    msg = "🔊 Volume unmuted."
                else:
                    press_key(VK_VOLUME_UP, 5)
                    msg = "🔊 Adjusted volume."

                return ToolExecutionResult("control_media_volume", True, msg, {"action": act, "level": level, "step": step})
            else:
                return ToolExecutionResult("control_media_volume", False, "Volume control is not supported on this platform.")
        except Exception as e:
            return ToolExecutionResult("control_media_volume", False, f"Error controlling volume: {e}")

    def control_screen_brightness(self, action: str, level: Optional[int] = None, step: Optional[int] = None) -> ToolExecutionResult:
        """Control display screen brightness (increase, decrease, set percentage, max, min)."""
        act = action.lower().strip()
        try:
            if IS_WINDOWS:
                def get_curr() -> int:
                    try:
                        cmd = ["powershell", "-NoProfile", "-Command", "(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightness).CurrentBrightness"]
                        out = subprocess.check_output(cmd, text=True, timeout=3).strip()
                        if out and out.isdigit():
                            return int(out)
                    except Exception:
                        pass
                    return 50

                def set_val(target: int) -> bool:
                    target = max(0, min(100, int(target)))
                    try:
                        cmd = ["powershell", "-NoProfile", "-Command", f"(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {target})"]
                        subprocess.check_output(cmd, text=True, timeout=3)
                        return True
                    except Exception:
                        return False

                curr = get_curr()
                delta = int(step) if step else 15

                if act in {"increase", "up", "raise", "boost", "turn_up"}:
                    target = min(100, curr + delta)
                    set_val(target)
                    msg = f"☀️ Increased brightness to {target}%."
                elif act in {"decrease", "down", "lower", "reduce", "turn_down", "dim"}:
                    target = max(0, curr - delta)
                    set_val(target)
                    msg = f"🌙 Decreased brightness to {target}%."
                elif act in {"set_max", "max", "maximum", "full"}:
                    set_val(100)
                    msg = "☀️ Brightness set to Maximum (100%)."
                elif act in {"set_min", "min", "minimum", "zero", "lowest"}:
                    set_val(0)
                    msg = "🌙 Brightness set to Minimum (0%)."
                elif act in {"set_pct", "set", "pct"} or level is not None:
                    target = max(0, min(100, int(level if level is not None else 50)))
                    set_val(target)
                    msg = f"☀️ Brightness set to {target}%."
                else:
                    target = min(100, curr + 15)
                    set_val(target)
                    msg = f"☀️ Adjusted brightness to {target}%."

                return ToolExecutionResult("control_screen_brightness", True, msg, {"action": act, "level": level, "step": step})
            else:
                return ToolExecutionResult("control_screen_brightness", False, "Brightness control is not supported on this platform.")
        except Exception as e:
            return ToolExecutionResult("control_screen_brightness", False, f"Error controlling brightness: {e}")

    def open_youtube(self) -> ToolExecutionResult:
        """Open YouTube homepage."""
        url = "https://www.youtube.com"
        webbrowser.open(url)
        return ToolExecutionResult("open_youtube", True, f"▶️ Opened YouTube ({url}).", {"url": url})

    # =========================================================================
    # APP 1: WHATSAPP FEATURES & ACCESS CONTROL
    # =========================================================================

    def _activate_whatsapp_window(self, max_wait_sec: float = 4.0) -> bool:
        """Wait for and focus WhatsApp window with verified foreground thread attachment and Z-order elevation."""
        if not IS_WINDOWS or not ctypes:
            return False

        from ctypes import wintypes
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        # 1. Launch / invoke WhatsApp
        try:
            os.startfile("shell:AppsFolder\\5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App")
        except Exception:
            try:
                os.system("start whatsapp:")
            except Exception:
                pass

        start_t = time.time()
        while time.time() - start_t < max_wait_sec:
            found_hwnd = []
            def _find_wa(hwnd, lparam):
                if user32.IsWindowVisible(hwnd):
                    length = user32.GetWindowTextLengthW(hwnd)
                    buf = ctypes.create_unicode_buffer(length + 1)
                    if length > 0:
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                    t = buf.value.lower()

                    pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    pname = ""
                    if psutil:
                        try:
                            pname = (psutil.Process(pid.value).name() or "").lower()
                        except Exception:
                            pname = ""

                    is_wa = "whatsapp" in pname or "whatsapp" in t
                    if is_wa:
                        rect = wintypes.RECT()
                        user32.GetWindowRect(hwnd, ctypes.byref(rect))
                        w = rect.right - rect.left
                        h = rect.bottom - rect.top
                        if w > 200 and h > 200:
                            found_hwnd.append(hwnd)
                            return False
                return True

            WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            user32.EnumWindows(WNDENUMPROC(_find_wa), 0)

            if found_hwnd:
                h = found_hwnd[0]
                # Unminimize and Maximize
                user32.ShowWindow(h, 9)  # SW_RESTORE
                time.sleep(0.06)
                user32.ShowWindow(h, 3)  # SW_MAXIMIZE
                time.sleep(0.08)

                # Z-order topmost elevation
                HWND_TOPMOST = -1
                HWND_NOTOPMOST = -2
                SWP_NOMOVE = 0x0002
                SWP_NOSIZE = 0x0001
                SWP_SHOWWINDOW = 0x0040
                user32.SetWindowPos(h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)
                time.sleep(0.02)
                user32.SetWindowPos(h, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_SHOWWINDOW)

                # Simulate ALT key to bypass Windows foreground lock
                user32.keybd_event(0x12, 0, 0, 0)  # ALT down
                curr_tid = kernel32.GetCurrentThreadId()
                fg_hwnd = user32.GetForegroundWindow()
                fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None) if fg_hwnd else 0

                if fg_tid and fg_tid != curr_tid:
                    user32.AttachThreadInput(curr_tid, fg_tid, True)
                    user32.BringWindowToTop(h)
                    user32.SetForegroundWindow(h)
                    user32.AttachThreadInput(curr_tid, fg_tid, False)
                else:
                    user32.BringWindowToTop(h)
                    user32.SetForegroundWindow(h)
                user32.keybd_event(0x12, 0, 2, 0)  # ALT up

                time.sleep(0.15)
                return True

            time.sleep(0.2)

        return False

    def send_whatsapp_message(self, target: str, message: str, auto_send: bool = True) -> ToolExecutionResult:
        """Send message via WhatsApp (requires 'send_message' permission)."""
        if not config.is_feature_permitted("whatsapp", "send_message"):
            return ToolExecutionResult(
                "send_whatsapp_message",
                False,
                "🔒 **Access Denied**: 'Send Message' is disabled for WhatsApp in your App Permissions. Enable it in ⚙️ Settings."
            )

        if not message or not message.strip():
            return ToolExecutionResult("send_whatsapp_message", False, "Message content cannot be empty.")

        clean_target = (target or "").strip()
        clean_msg = message.strip()
        encoded_msg = urllib.parse.quote(clean_msg)

        phone_digits = re.sub(r"[^\d+]", "", clean_target)
        is_phone = len(re.sub(r"\D", "", phone_digits)) >= 7

        if is_phone:
            phone_num = re.sub(r"[^\d]", "", phone_digits)
            app_uri = f"whatsapp://send?phone={phone_num}&text={encoded_msg}"
            web_url = f"https://web.whatsapp.com/send?phone={phone_num}&text={encoded_msg}"

            try:
                opened = webbrowser.open(app_uri)
                if not opened:
                    webbrowser.open(web_url)
            except Exception:
                webbrowser.open(web_url)

            if auto_send and pyautogui:
                def _auto_press_enter():
                    if self._activate_whatsapp_window(max_wait_sec=4.0):
                        time.sleep(0.3)
                        pyautogui.press("enter")
                threading.Thread(target=_auto_press_enter, daemon=True).start()

            return ToolExecutionResult(
                "send_whatsapp_message",
                True,
                f"💬 Opening WhatsApp and sending message to {phone_num}: \"{clean_msg}\"",
                {"target": phone_num, "message": clean_msg, "type": "phone"}
            )
        else:
            if pyautogui:
                def _automate_contact_send():
                    self._activate_whatsapp_window(max_wait_sec=4.5)
                    time.sleep(0.5)
                    try:
                        # 1. Close any open overlays/search using Escape
                        pyautogui.press("esc")
                        time.sleep(0.15)
                        pyautogui.press("esc")
                        time.sleep(0.2)

                        # 2. Focus contact search in WhatsApp (Ctrl + F or Ctrl + N)
                        pyautogui.hotkey("ctrl", "f")
                        time.sleep(0.35)
                        pyautogui.hotkey("ctrl", "a")
                        time.sleep(0.1)
                        pyautogui.press("backspace")
                        time.sleep(0.1)

                        # 3. Paste target contact name in the search box
                        if pyperclip:
                            pyperclip.copy(clean_target)
                            pyautogui.hotkey("ctrl", "v")
                        else:
                            pyautogui.write(clean_target, interval=0.04)

                        time.sleep(0.8)

                        # 4. Open chat for selected contact
                        pyautogui.press("down")
                        time.sleep(0.2)
                        pyautogui.press("enter")
                        time.sleep(0.6)

                        # 5. Paste message directly into the focused message input
                        if pyperclip:
                            pyperclip.copy(clean_msg)
                            pyautogui.hotkey("ctrl", "v")
                        else:
                            pyautogui.write(clean_msg, interval=0.04)

                        time.sleep(0.3)
                        if auto_send:
                            pyautogui.press("enter")
                    except Exception as e:
                        print(f"[WhatsApp Automation Error] {e}")

                threading.Thread(target=_automate_contact_send, daemon=True).start()

            return ToolExecutionResult(
                "send_whatsapp_message",
                True,
                f"💬 Opening WhatsApp, selecting '{clean_target}', and sending message: \"{clean_msg}\"",
                {"target": clean_target, "message": clean_msg, "type": "contact"}
            )

    def delete_whatsapp_message(self, target: str, message_hint: Optional[str] = None) -> ToolExecutionResult:
        """Delete/Unsend message in WhatsApp (requires 'delete_message' permission)."""
        if not config.is_feature_permitted("whatsapp", "delete_message"):
            return ToolExecutionResult(
                "delete_whatsapp_message",
                False,
                "🔒 **Access Denied**: 'Delete Message' is disabled for WhatsApp in your App Permissions. Enable it in ⚙️ Settings."
            )

        clean_target = (target or "").strip()
        hint = f" '{message_hint}'" if message_hint else ""

        self.launch_application("whatsapp")

        if pyautogui:
            def _automate_delete_for_everyone():
                time.sleep(2.0)
                try:
                    pyautogui.hotkey("ctrl", "f")
                    time.sleep(0.4)
                    pyautogui.hotkey("ctrl", "a")
                    time.sleep(0.1)
                    pyautogui.press("backspace")
                    time.sleep(0.1)
                    pyautogui.write(clean_target, interval=0.06)
                    time.sleep(1.3)
                    pyautogui.press("down")
                    time.sleep(0.3)
                    pyautogui.press("enter")
                    time.sleep(1.0)

                    sw, sh = pyautogui.size()
                    candidate_coords = [
                        (int(sw * 0.72), int(sh * 0.78)),
                        (int(sw * 0.65), int(sh * 0.72)),
                    ]

                    for cx, cy in candidate_coords:
                        pyautogui.moveTo(cx, cy, duration=0.2)
                        time.sleep(0.1)
                        pyautogui.rightClick(cx, cy)
                        time.sleep(0.4)
                        pyautogui.press("up")
                        time.sleep(0.2)
                        pyautogui.press("enter")
                        time.sleep(0.5)
                        pyautogui.press("enter")
                        time.sleep(0.3)
                        pyautogui.press("enter")
                        break
                except Exception as e:
                    print(f"[WhatsApp Delete Automation Error] {e}")

            threading.Thread(target=_automate_delete_for_everyone, daemon=True).start()

        return ToolExecutionResult(
            "delete_whatsapp_message",
            True,
            f"🗑️ Opened WhatsApp chat with '{clean_target}', right-clicked message{hint}, and triggered 'Delete for everyone'.",
            {"target": clean_target, "message_hint": message_hint}
        )

    def open_whatsapp_chat(self, target: str) -> ToolExecutionResult:
        """Open chat with contact in WhatsApp (requires 'open_chat' permission)."""
        if not config.is_feature_permitted("whatsapp", "open_chat"):
            return ToolExecutionResult(
                "open_whatsapp_chat",
                False,
                "🔒 **Access Denied**: 'Open Chat' is disabled for WhatsApp in your App Permissions. Enable it in ⚙️ Settings."
            )

        clean_target = (target or "").strip()

        if pyautogui:
            def _automate_open():
                self._activate_whatsapp_window(max_wait_sec=4.5)
                time.sleep(0.5)
                try:
                    pyautogui.press("esc")
                    time.sleep(0.15)
                    pyautogui.press("esc")
                    time.sleep(0.2)

                    pyautogui.hotkey("ctrl", "f")
                    time.sleep(0.35)
                    pyautogui.hotkey("ctrl", "a")
                    time.sleep(0.1)
                    pyautogui.press("backspace")
                    time.sleep(0.1)

                    if pyperclip:
                        pyperclip.copy(clean_target)
                        pyautogui.hotkey("ctrl", "v")
                    else:
                        pyautogui.write(clean_target, interval=0.04)

                    time.sleep(0.8)
                    pyautogui.press("down")
                    time.sleep(0.2)
                    pyautogui.press("enter")
                except Exception:
                    pass

            threading.Thread(target=_automate_open, daemon=True).start()

        return ToolExecutionResult(
            "open_whatsapp_chat",
            True,
            f"💬 Opened WhatsApp conversation with '{clean_target}'.",
            {"target": clean_target}
        )

    def call_whatsapp_contact(self, target: str, call_type: str = "voice") -> ToolExecutionResult:
        perm_key = "video_call" if "video" in call_type.lower() else "voice_call"
        if not config.is_feature_permitted("whatsapp", perm_key):
            return ToolExecutionResult(
                "call_whatsapp_contact",
                False,
                f"🔒 **Access Denied**: '{perm_key.replace('_', ' ').title()}' is disabled for WhatsApp in your App Permissions. Enable it in ⚙️ Settings."
            )

        clean_target = (target or "").strip()
        self.open_whatsapp_chat(clean_target)

        return ToolExecutionResult(
            "call_whatsapp_contact",
            True,
            f"📞 Opened chat with '{clean_target}' and prepared {call_type.title()} Call.",
            {"target": clean_target, "call_type": call_type}
        )

    def clear_whatsapp_chat(self, target: str) -> ToolExecutionResult:
        if not config.is_feature_permitted("whatsapp", "clear_chat"):
            return ToolExecutionResult(
                "clear_whatsapp_chat",
                False,
                "🔒 **Access Denied**: 'Clear Chat' is disabled for WhatsApp in your App Permissions. Enable it in ⚙️ Settings."
            )

        clean_target = (target or "").strip()
        self.open_whatsapp_chat(clean_target)

        return ToolExecutionResult(
            "clear_whatsapp_chat",
            True,
            f"🧹 Navigated to '{clean_target}' in WhatsApp to clear conversation.",
            {"target": clean_target}
        )

    # =========================================================================
    # APP 2: INSTAGRAM FEATURES & ACCESS CONTROL
    # =========================================================================

    def _find_and_activate_instagram_window(self) -> Optional[Tuple[int, int, int, int, int]]:
        """Find existing Instagram window, restore & bring to foreground, returning (hwnd, left, top, width, height)."""
        if not IS_WINDOWS or not ctypes:
            return None
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        found = []

        def _enum_cb(hwnd, lparam):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buf, length + 1)
                    title = buf.value.lower()
                    if "instagram" in title or "insta" in title:
                        rect = wintypes.RECT()
                        user32.GetWindowRect(hwnd, ctypes.byref(rect))
                        w = rect.right - rect.left
                        h = rect.bottom - rect.top
                        if w > 200 and h > 200:
                            found.append((hwnd, rect.left, rect.top, w, h))
                            return False
            return True

        from ctypes import wintypes
        WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        user32.EnumWindows(WNDENUMPROC(_enum_cb), 0)

        # Check foreground window as fallback
        if not found:
            fg_hwnd = user32.GetForegroundWindow()
            if fg_hwnd and user32.IsWindowVisible(fg_hwnd):
                length = user32.GetWindowTextLengthW(fg_hwnd)
                if length > 0:
                    buf = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(fg_hwnd, buf, length + 1)
                    if "instagram" in buf.value.lower():
                        rect = wintypes.RECT()
                        user32.GetWindowRect(fg_hwnd, ctypes.byref(rect))
                        w = rect.right - rect.left
                        h = rect.bottom - rect.top
                        if w > 200 and h > 200:
                            found.append((fg_hwnd, rect.left, rect.top, w, h))

        if found:
            hwnd, left, top, w, h = found[0]
            user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE (Full Screen Maximized)
            time.sleep(0.12)

            curr_tid = kernel32.GetCurrentThreadId()
            fg_hwnd = user32.GetForegroundWindow()
            fg_tid = user32.GetWindowThreadProcessId(fg_hwnd, None) if fg_hwnd else 0

            if fg_tid and fg_tid != curr_tid:
                user32.AttachThreadInput(curr_tid, fg_tid, True)
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)
                user32.AttachThreadInput(curr_tid, fg_tid, False)
            else:
                user32.BringWindowToTop(hwnd)
                user32.SetForegroundWindow(hwnd)

            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            return hwnd, rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top
        return None

    def launch_instagram_app(self) -> bool:
        """Launch native Instagram Desktop application or bring existing instance to foreground."""
        # 1. Prevent duplicate windows: Focus existing Instagram window if already open
        win_info = self._find_and_activate_instagram_window()
        if win_info:
            return True

        if IS_WINDOWS:
            instagram_ids = [
                "Facebook.InstagramBeta_8xx8rvfyw5nnt!App",
                "Facebook.Instagram_8xx8rvfyw5nnt!App",
            ]
            for app_id in instagram_ids:
                try:
                    os.startfile(f"shell:AppsFolder\\{app_id}")
                    return True
                except Exception:
                    pass
                try:
                    subprocess.Popen(["explorer.exe", f"shell:AppsFolder\\{app_id}"])
                    return True
                except Exception:
                    pass
            try:
                os.system("start instagram:")
                return True
            except Exception:
                pass
        return False

    def send_instagram_dm(self, target: str, message: str, auto_send: bool = True) -> ToolExecutionResult:
        if not config.is_feature_permitted("instagram", "send_dm"):
            return ToolExecutionResult(
                "send_instagram_dm",
                False,
                "🔒 **Access Denied**: 'Send DM' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        if not message or not message.strip():
            return ToolExecutionResult("send_instagram_dm", False, "Message content cannot be empty.")

        clean_target = (target or "").strip().replace("@", "")
        clean_msg = message.strip()

        inbox_url = f"https://www.instagram.com/direct/inbox/"
        webbrowser.open(inbox_url)

        if pyperclip:
            pyperclip.copy(clean_msg)

        if pyautogui:
            def _automate_insta_dm():
                time.sleep(3.0)
                try:
                    if pyperclip:
                        pyautogui.hotkey("ctrl", "v")
                        time.sleep(0.4)
                        if auto_send:
                            pyautogui.press("enter")
                except Exception as e:
                    print(f"[Instagram DM Automation Error] {e}")

            threading.Thread(target=_automate_insta_dm, daemon=True).start()

        return ToolExecutionResult(
            "send_instagram_dm",
            True,
            f"📸 Opened Instagram Direct Messages for '@{clean_target}' and sending message: \"{clean_msg}\"",
            {"target": clean_target, "message": clean_msg}
        )

    def search_instagram_user(self, username: str) -> ToolExecutionResult:
        if not config.is_feature_permitted("instagram", "search_user"):
            return ToolExecutionResult(
                "search_instagram_user",
                False,
                "🔒 **Access Denied**: 'Search User' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        clean_user = (username or "").strip().replace("@", "")
        url = f"https://www.instagram.com/{clean_user}/"
        webbrowser.open(url)

        return ToolExecutionResult(
            "search_instagram_user",
            True,
            f"📸 Opened Instagram profile for @{clean_user} ({url}).",
            {"username": clean_user, "url": url}
        )

    def open_instagram_dms(self) -> ToolExecutionResult:
        """Open native Instagram Desktop application and navigate to DMs/inbox."""
        if not config.is_feature_permitted("instagram", "open_dms"):
            return ToolExecutionResult(
                "open_instagram_dms",
                False,
                "🔒 **Access Denied**: 'Open DMs' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        win_info = self._find_and_activate_instagram_window()
        is_new_launch = False
        if not win_info:
            self.launch_instagram_app()
            is_new_launch = True

        if pyautogui:
            def _navigate_to_dms():
                time.sleep(1.8 if is_new_launch else 0.3)
                try:
                    curr_win = self._find_and_activate_instagram_window()
                    sw, sh = pyautogui.size()
                    orig_pos = pyautogui.position()
                    if curr_win:
                        _, left, top, _, _ = curr_win
                        dms_x = left + 45
                        dms_y = top + 476
                    else:
                        dms_x = 1005 if sw > 1200 else 45
                        dms_y = 476

                    pyautogui.click(dms_x, dms_y)
                    time.sleep(0.1)
                    pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.1)
                except Exception as e:
                    print(f"[Instagram DMs Navigation Error] {e}")

            threading.Thread(target=_navigate_to_dms, daemon=True).start()

        return ToolExecutionResult("open_instagram_dms", True, "📸 Opened Instagram Direct Messages.", {"type": "app_dms"})

    def open_instagram_reels(self) -> ToolExecutionResult:
        """Open/Focus native Instagram Desktop application, click left-side Reels icon, and start playing."""
        if not config.is_feature_permitted("instagram", "view_reels"):
            return ToolExecutionResult(
                "open_instagram_reels",
                False,
                "🔒 **Access Denied**: 'View Reels' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        win_info = self._find_and_activate_instagram_window()
        is_new_launch = False
        if not win_info:
            self.launch_instagram_app()
            is_new_launch = True

        if pyautogui:
            def _navigate_to_reels():
                time.sleep(2.0 if is_new_launch else 0.7)
                try:
                    curr_win = self._find_and_activate_instagram_window()
                    sw, sh = pyautogui.size()
                    orig_pos = pyautogui.position()

                    user32 = ctypes.windll.user32 if (ctypes and IS_WINDOWS) else None
                    if curr_win:
                        hwnd, left, top, w, h = curr_win
                        if user32:
                            from ctypes import wintypes
                            user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE (Full Screen)
                            time.sleep(0.15)
                            rect = wintypes.RECT()
                            user32.GetWindowRect(hwnd, ctypes.byref(rect))
                            left, top = rect.left, rect.top
                            w, h = rect.right - rect.left, rect.bottom - rect.top
                        reels_x = left + 45
                        reels_y = top + 358
                        center_x = left + max(250, w // 2)
                        center_y = top + (h // 2)
                    else:
                        # Detect foreground window as fallback
                        fg_hwnd = user32.GetForegroundWindow() if user32 else None
                        if fg_hwnd and user32:
                            from ctypes import wintypes
                            rect = wintypes.RECT()
                            user32.GetWindowRect(fg_hwnd, ctypes.byref(rect))
                            w = rect.right - rect.left
                            h = rect.bottom - rect.top
                            reels_x = rect.left + 45
                            reels_y = rect.top + 358
                            center_x = rect.left + (w // 2)
                            center_y = rect.top + (h // 2)
                        else:
                            reels_x = 45
                            reels_y = 358
                            center_x = sw // 2
                            center_y = sh // 2

                    # Explicitly move to Reels icon (3rd icon) and click
                    pyautogui.moveTo(reels_x, reels_y, duration=0.15)
                    time.sleep(0.08)
                    pyautogui.click(reels_x, reels_y)
                    time.sleep(0.25)
                    pyautogui.click(reels_x, reels_y)

                    # Wait for Reels video feed to load
                    time.sleep(1.0)

                    # Focus video feed and start playing
                    pyautogui.moveTo(center_x, center_y, duration=0.15)
                    pyautogui.click(center_x, center_y)
                    time.sleep(0.2)
                    pyautogui.press("m")  # Unmute
                    time.sleep(0.1)

                    pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.1)
                    self.reel_playback_paused = False
                except Exception as e:
                    print(f"[Instagram Reels Navigation Error] {e}")

            threading.Thread(target=_navigate_to_reels, daemon=True).start()

        return ToolExecutionResult("open_instagram_reels", True, "🎬 Clicked Reels icon on Instagram and started playback.", {"type": "app_reels"})

    def _find_native_instagram_autoscroll_ui(self, hwnd: int) -> Optional[Tuple[int, int]]:
        """
        Inspect Instagram window UI elements to detect if a native Auto-Scroll toggle/button is present.
        Returns (x, y) coordinates of the native control if accessible, else None.
        """
        if not IS_WINDOWS or not ctypes:
            return None
        try:
            import win32com.client
            try:
                auto = win32com.client.Dispatch("UIAutomationClient.CUIAutomation")
                root = auto.ElementFromHandle(hwnd)
                if root:
                    # Search for element named "Auto-scroll" or "Auto scroll"
                    condition = auto.CreateOrCondition(
                        auto.CreatePropertyCondition(30005, "Auto-scroll"),  # UIA_NamePropertyId = 30005
                        auto.CreatePropertyCondition(30005, "Auto scroll")
                    )
                    element = root.FindFirst(4, condition)  # TreeScope_Descendants = 4
                    if element:
                        rect = element.CurrentBoundingRectangle
                        center_x = int((rect[0] + rect[2]) / 2)
                        center_y = int((rect[1] + rect[3]) / 2)
                        return (center_x, center_y)
            except Exception:
                pass
        except Exception:
            pass
        return None

    def control_native_instagram_autoscroll(self, enable: bool) -> ToolExecutionResult:
        """
        Control Instagram's native built-in Reel Auto-Scroll feature setting (turn ON or turn OFF).
        Strictly controls Instagram's existing native setting with zero simulation, timers, or down-arrow loops.
        """
        if not config.is_feature_permitted("instagram", "view_reels"):
            return ToolExecutionResult(
                "control_instagram_native_autoscroll",
                False,
                "🔒 **Access Denied**: 'View Reels' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        win_info = self._find_and_activate_instagram_window()
        if not win_info:
            return ToolExecutionResult(
                "control_instagram_native_autoscroll",
                False,
                "⚠️ Instagram is not currently open. Please open Instagram Reels first before toggling native Auto-Scroll."
            )

        hwnd, left, top, w, h = win_info

        # Check if Instagram exposes its native Auto-Scroll setting in this interface/build
        native_control_pos = self._find_native_instagram_autoscroll_ui(hwnd)
        if native_control_pos and pyautogui:
            try:
                orig_pos = pyautogui.position()
                cx, cy = native_control_pos
                pyautogui.click(cx, cy)
                time.sleep(0.05)
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                self.native_instagram_autoscroll_enabled = enable
                action_text = "enabled" if enable else "disabled"
                emoji = "🔄" if enable else "⏹️"
                return ToolExecutionResult(
                    "control_instagram_native_autoscroll",
                    True,
                    f"{emoji} Instagram's native Reel Auto-Scroll has been {action_text}.",
                    {"native_autoscroll_enabled": enable}
                )
            except Exception as e:
                return ToolExecutionResult(
                    "control_instagram_native_autoscroll",
                    False,
                    f"Failed to interact with native Instagram Auto-Scroll control: {e}"
                )

        # If the native setting is not exposed in the current Instagram UI/client
        # Per requirement: Clearly report that the native feature is unavailable. DO NOT simulate it.
        return ToolExecutionResult(
            "control_instagram_native_autoscroll",
            False,
            "⚠️ Instagram's native Reel Auto-Scroll feature is currently unavailable on this Instagram interface or version. Custom auto-scrolling is not simulated.",
            {"native_autoscroll_enabled": self.native_instagram_autoscroll_enabled, "native_supported": False}
        )

    def control_instagram_reels(self, action: str) -> ToolExecutionResult:
        """Control Instagram Reels playback manually (next, previous, pause, resume, mute, like)."""
        act = action.lower().strip()
        if not config.is_feature_permitted("instagram", "view_reels"):
            return ToolExecutionResult(
                "control_instagram_reels",
                False,
                "🔒 **Access Denied**: 'View Reels' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        # Delegate autoscroll requests to the native controller
        if act in {"autoscroll", "auto_scroll", "start_autoscroll", "enable_autoscroll", "turn_on_autoscroll"}:
            return self.control_native_instagram_autoscroll(enable=True)
        elif act in {"stop_autoscroll", "disable_autoscroll", "turn_off_autoscroll", "cancel_autoscroll"}:
            return self.control_native_instagram_autoscroll(enable=False)

        if not pyautogui:
            return ToolExecutionResult("control_instagram_reels", False, "UI automation not available.")

        try:
            sw, sh = pyautogui.size()
            # Geometry of Instagram Reels navigation buttons & video player
            next_btn_x = sw - 80 if sw > 1200 else int(sw * 0.95)
            next_btn_y = (sh // 2) + 50
            prev_btn_x = sw - 80 if sw > 1200 else int(sw * 0.95)
            prev_btn_y = (sh // 2) - 50
            video_x = int(sw * 0.72) if sw > 1200 else int(sw * 0.50)
            video_y = sh // 2

            orig_pos = pyautogui.position()

            if act in {"next", "next_reel", "down", "scroll_down", "forward", "skip"}:
                # Move to next reel exactly once
                pyautogui.click(next_btn_x, next_btn_y)
                time.sleep(0.04)
                pyautogui.press("down")
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                return ToolExecutionResult("control_instagram_reels", True, "⏭️ Scrolled to next Instagram Reel.")
            elif act in {"prev", "previous", "previous_reel", "up", "scroll_up", "back", "backward"}:
                # Move to previous reel exactly once
                pyautogui.click(prev_btn_x, prev_btn_y)
                time.sleep(0.04)
                pyautogui.press("up")
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                return ToolExecutionResult("control_instagram_reels", True, "⏮️ Scrolled to previous Instagram Reel.")
            elif act in {"pause", "stop", "halt", "freeze"}:
                # Click video to pause
                pyautogui.click(video_x, video_y)
                time.sleep(0.04)
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                self.reel_playback_paused = True
                return ToolExecutionResult("control_instagram_reels", True, "⏸️ Paused Instagram Reel.")
            elif act in {"resume", "play", "unpause", "continue"}:
                # Click video to resume
                pyautogui.click(video_x, video_y)
                time.sleep(0.04)
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                self.reel_playback_paused = False
                return ToolExecutionResult("control_instagram_reels", True, "▶️ Resumed Instagram Reel.")
            elif act in {"mute", "unmute", "audio"}:
                pyautogui.click(video_x, video_y)
                time.sleep(0.04)
                pyautogui.press("m")
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                return ToolExecutionResult("control_instagram_reels", True, "🔇 Toggled Reel audio.")
            elif act in {"like", "heart"}:
                pyautogui.click(video_x, video_y)
                time.sleep(0.04)
                pyautogui.press("l")
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                return ToolExecutionResult("control_instagram_reels", True, "❤️ Liked Instagram Reel.")
            else:
                pyautogui.click(next_btn_x, next_btn_y)
                time.sleep(0.04)
                pyautogui.press("down")
                pyautogui.moveTo(orig_pos[0], orig_pos[1], duration=0.04)
                return ToolExecutionResult("control_instagram_reels", True, "⏭️ Scrolled Reel.")
        except Exception as e:
            return ToolExecutionResult("control_instagram_reels", False, f"Reels control error: {e}")

    def open_instagram_profile(self, username: Optional[str] = None) -> ToolExecutionResult:
        if not config.is_feature_permitted("instagram", "open_profile"):
            return ToolExecutionResult(
                "open_instagram_profile",
                False,
                "🔒 **Access Denied**: 'Open Profile' is disabled for Instagram in your App Permissions. Enable it in ⚙️ Settings."
            )

        win_info = self._find_and_activate_instagram_window()
        if not win_info:
            self.launch_instagram_app()

        if username:
            clean_user = username.strip().replace("@", "")
            return ToolExecutionResult("open_instagram_profile", True, f"📸 Opened Instagram for @{clean_user}.", {"user": clean_user})
        else:
            return ToolExecutionResult("open_instagram_profile", True, "📸 Launched Instagram application.", {"target": "Instagram App"})

    # =========================================================================
    # SYSTEM METRICS & ESSENTIAL UTILITIES
    # =========================================================================

    def get_system_metrics(self) -> ToolExecutionResult:
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            cpu_count = psutil.cpu_count(logical=True)
            mem = psutil.virtual_memory()
            ram_used_gb = mem.used / (1024 ** 3)
            ram_total_gb = mem.total / (1024 ** 3)
            ram_percent = mem.percent

            root_drive = os.path.splitdrive(os.getcwd())[0] + "\\" if IS_WINDOWS else "/"
            disk = psutil.disk_usage(root_drive)
            disk_used_gb = disk.used / (1024 ** 3)
            disk_total_gb = disk.total / (1024 ** 3)

            battery = psutil.sensors_battery()
            battery_info = f"{battery.percent}%" if battery else "AC Power"

            summary = (
                f"🖥️ CPU: {cpu_percent}% ({cpu_count} cores)\n"
                f"🧠 RAM: {ram_used_gb:.1f}/{ram_total_gb:.1f} GB ({ram_percent}% used)\n"
                f"💾 Disk: {disk_used_gb:.1f}/{disk_total_gb:.1f} GB\n"
                f"🔋 Battery: {battery_info}"
            )
            return ToolExecutionResult("get_system_metrics", True, summary)
        except Exception as e:
            return ToolExecutionResult("get_system_metrics", False, f"Failed to get metrics: {e}")

    def set_timer_or_reminder(self, duration_seconds: int, title: str = "Reminder", message: str = "Timer done!") -> ToolExecutionResult:
        if duration_seconds <= 0:
            return ToolExecutionResult("set_timer_or_reminder", False, "Duration must be > 0.")

        def _reminder_thread():
            time.sleep(duration_seconds)
            if IS_WINDOWS and winsound:
                try:
                    for _ in range(3):
                        winsound.Beep(1000, 300)
                        time.sleep(0.1)
                except Exception:
                    pass
            if notification:
                try:
                    notification.notify(title=title, message=message, timeout=10)
                except Exception:
                    pass

        threading.Thread(target=_reminder_thread, daemon=True).start()
        return ToolExecutionResult("set_timer_or_reminder", True, f"⏰ Timer set for {duration_seconds}s: '{message}'")

    def take_screenshot(self, filename_hint: str = "screenshot") -> ToolExecutionResult:
        if not ImageGrab:
            return ToolExecutionResult("take_screenshot", False, "Pillow required.")
        try:
            pictures_dir = Path.home() / "Pictures"
            pictures_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = pictures_dir / f"{filename_hint}_{timestamp}.png"
            ImageGrab.grab().save(file_path)
            return ToolExecutionResult("take_screenshot", True, f"📸 Screenshot saved: {file_path}", {"path": str(file_path)})
        except Exception as e:
            return ToolExecutionResult("take_screenshot", False, f"Failed: {e}")

    # =========================================================================
    # TOOL EXECUTION ROUTER & SCHEMAS
    # =========================================================================

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> ToolExecutionResult:
        tool_map: Dict[str, Callable[..., ToolExecutionResult]] = {
            # Chrome & YouTube
            "search_google_chrome": lambda: self.search_google_chrome(
                query=arguments.get("query", arguments.get("search_query", ""))
            ),
            "play_youtube_video": lambda: self.play_youtube_video(
                song_or_video=arguments.get("song_or_video", arguments.get("query", arguments.get("title", ""))),
                auto_play=bool(arguments.get("auto_play", True))
            ),
            "open_youtube": lambda: self.open_youtube(),
            "skip_youtube_ad": lambda: self.skip_youtube_ad(),
            "control_youtube_playback": lambda: self.control_youtube_playback(
                action=arguments.get("action", "pause"),
                seconds=int(arguments.get("seconds", arguments.get("sec", arguments.get("amount", 10))))
            ),

            # WhatsApp Tools
            "send_whatsapp_message": lambda: self.send_whatsapp_message(
                target=arguments.get("target", arguments.get("phone", "")),
                message=arguments.get("message", arguments.get("text", "")),
                auto_send=bool(arguments.get("auto_send", True))
            ),
            "delete_whatsapp_message": lambda: self.delete_whatsapp_message(
                target=arguments.get("target", arguments.get("contact", "")),
                message_hint=arguments.get("message_hint", arguments.get("message", None))
            ),
            "open_whatsapp_chat": lambda: self.open_whatsapp_chat(arguments.get("target", "")),
            "call_whatsapp_contact": lambda: self.call_whatsapp_contact(
                target=arguments.get("target", ""),
                call_type=arguments.get("call_type", "voice")
            ),
            "clear_whatsapp_chat": lambda: self.clear_whatsapp_chat(arguments.get("target", "")),

            # Instagram Tools
            "control_instagram_native_autoscroll": lambda: self.control_native_instagram_autoscroll(
                enable=bool(arguments.get("enable", True) if isinstance(arguments.get("enable"), bool) else (str(arguments.get("action", "")).lower() not in {"off", "disable", "stop", "false"}))
            ),
            "control_instagram_reels": lambda: self.control_instagram_reels(
                action=str(arguments.get("action", "next"))
            ),
            "send_instagram_dm": lambda: self.send_instagram_dm(
                target=arguments.get("target", arguments.get("username", "")),
                message=arguments.get("message", arguments.get("text", "")),
                auto_send=bool(arguments.get("auto_send", True))
            ),
            "search_instagram_user": lambda: self.search_instagram_user(
                username=arguments.get("username", arguments.get("target", ""))
            ),
            "open_instagram_dms": lambda: self.open_instagram_dms(),
            "open_instagram_reels": lambda: self.open_instagram_reels(),
            "open_instagram_profile": lambda: self.open_instagram_profile(
                username=arguments.get("username", arguments.get("target", None))
            ),

            # Base Native Tools
            "launch_application": lambda: self.launch_application(arguments.get("app_name", "")),
            "close_application": lambda: self.close_application(arguments.get("app_name", "")),
            "get_system_metrics": lambda: self.get_system_metrics(),
            "set_timer_or_reminder": lambda: self.set_timer_or_reminder(
                duration_seconds=int(arguments.get("duration_seconds", 60)),
                title=arguments.get("title", "Reminder"),
                message=arguments.get("message", "Timer finished!")
            ),
            "control_media_volume": lambda: self.control_media_volume(action=arguments.get("action", "up")),
            "take_screenshot": lambda: self.take_screenshot(filename_hint=arguments.get("filename_hint", "screenshot")),
        }

        handler = tool_map.get(tool_name)
        if not handler:
            return ToolExecutionResult(tool_name, False, f"Unknown tool: '{tool_name}'")

        try:
            return handler()
        except Exception as e:
            return ToolExecutionResult(tool_name, False, f"Execution failed for '{tool_name}': {e}")

    @staticmethod
    def get_openai_tools_schema() -> List[Dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": "search_google_chrome",
                    "description": "Search anything on Google Chrome or default web browser.",
                    "parameters": {
                        "type": "object",
                        "properties": {"query": {"type": "string", "description": "Search term or query."}},
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "play_youtube_video",
                    "description": "Search for a song or video on YouTube and play it.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "song_or_video": {"type": "string", "description": "Name of song, artist, or video title."},
                            "auto_play": {"type": "boolean", "description": "Auto play top result."}
                        },
                        "required": ["song_or_video"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_youtube",
                    "description": "Open YouTube homepage.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_whatsapp_message",
                    "description": "Send message to contact or phone number on WhatsApp.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {"type": "string", "description": "Contact name or phone number."},
                            "message": {"type": "string", "description": "Message text to send."},
                            "auto_send": {"type": "boolean", "description": "Auto press enter to send."}
                        },
                        "required": ["target", "message"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_whatsapp_message",
                    "description": "Delete or unsend recent message in chat with contact on WhatsApp.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {"type": "string", "description": "Contact name."},
                            "message_hint": {"type": "string", "description": "Snippet of message to delete."}
                        },
                        "required": ["target"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_instagram_dm",
                    "description": "Send Direct Message (DM) to user on Instagram.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {"type": "string", "description": "Instagram username."},
                            "message": {"type": "string", "description": "Message text to send."}
                        },
                        "required": ["target", "message"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_instagram_reels",
                    "description": "Open Instagram Reels feed.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "control_instagram_native_autoscroll",
                    "description": "Control Instagram's native built-in Reel Auto-Scroll feature setting (turn ON or turn OFF). Does not use simulated scrolling.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "enable": {
                                "type": "boolean",
                                "description": "True to turn ON Instagram's native Reel Auto-Scroll setting, False to turn OFF."
                            }
                        },
                        "required": ["enable"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "control_instagram_reels",
                    "description": "Control Instagram Reels playback manually (next, previous, pause, resume, mute, like).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "description": "Manual reel action to execute: 'next', 'previous', 'pause', 'resume', 'mute', 'like'.",
                                "enum": ["next", "previous", "pause", "resume", "mute", "like"]
                            }
                        },
                        "required": ["action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "launch_application",
                    "description": "Launch installed application.",
                    "parameters": {
                        "type": "object",
                        "properties": {"app_name": {"type": "string", "description": "App name."}},
                        "required": ["app_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_system_metrics",
                    "description": "Get CPU, RAM, Battery, Disk metrics.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            }
        ]


# Global automation singleton
platform_tools = PlatformAutomation()
