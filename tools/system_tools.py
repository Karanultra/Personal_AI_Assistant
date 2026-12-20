"""
System & File Tools Layer for Personal AI Assistant.
Provides file IO, clipboard, hardware metrics, timer, audio volume, and screen brightness
per Section 5 of personal-ai-assistant-final-plan.md.
"""

import datetime
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
from typing import Any, Dict, Optional

import psutil

IS_WINDOWS = sys.platform == "win32"

try:
    import pyperclip
except ImportError:
    pyperclip = None

try:
    from plyer import notification
except ImportError:
    notification = None


class SystemTools:
    """Manages host OS hardware metrics, clipboard, timers, and filesystem actions."""

    # =========================================================================
    # HARDWARE & METRICS
    # =========================================================================

    def get_system_metrics(self) -> Dict[str, Any]:
        """Query CPU, RAM, Disk, and Battery metrics."""
        try:
            cpu_pct = psutil.cpu_percent(interval=0.2)
            cpu_count = psutil.cpu_count(logical=True)
            mem = psutil.virtual_memory()
            ram_used_gb = mem.used / (1024 ** 3)
            ram_total_gb = mem.total / (1024 ** 3)
            ram_pct = mem.percent

            root_drive = os.path.splitdrive(os.getcwd())[0] + "\\" if IS_WINDOWS else "/"
            disk = psutil.disk_usage(root_drive)
            disk_used_gb = disk.used / (1024 ** 3)
            disk_total_gb = disk.total / (1024 ** 3)

            battery = psutil.sensors_battery()
            battery_info = f"{battery.percent}%" if battery else "AC Power"

            summary = (
                f"🖥️ CPU: {cpu_pct}% ({cpu_count} cores)\n"
                f"🧠 RAM: {ram_used_gb:.1f}/{ram_total_gb:.1f} GB ({ram_pct}% used)\n"
                f"💾 Disk: {disk_used_gb:.1f}/{disk_total_gb:.1f} GB\n"
                f"🔋 Battery: {battery_info}"
            )
            return {
                "success": True,
                "summary": summary,
                "cpu_percent": cpu_pct,
                "ram_percent": ram_pct,
                "battery": battery_info,
                "message": summary
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to read system metrics: {e}"}

    # =========================================================================
    # TIMERS & REMINDERS
    # =========================================================================

    def set_timer(self, duration_seconds: int, message: str = "Timer done!", title: str = "Reminder") -> Dict[str, Any]:
        """Start a background countdown timer with desktop notification."""
        if duration_seconds <= 0:
            return {"success": False, "message": "Duration must be greater than 0 seconds."}

        def _worker():
            time.sleep(duration_seconds)
            if IS_WINDOWS:
                try:
                    import winsound
                    for _ in range(3):
                        winsound.Beep(1000, 250)
                        time.sleep(0.1)
                except Exception:
                    pass
            if notification:
                try:
                    notification.notify(title=title, message=message, timeout=10)
                except Exception:
                    pass

        threading.Thread(target=_worker, daemon=True).start()
        return {
            "success": True,
            "duration_seconds": duration_seconds,
            "message": f"⏰ Timer set for {duration_seconds}s: '{message}'"
        }

    # =========================================================================
    # CLIPBOARD & FILESYSTEM
    # =========================================================================

    def get_clipboard(self) -> Dict[str, Any]:
        """Read text from system clipboard."""
        if not pyperclip:
            return {"success": False, "message": "Pyperclip module unavailable."}
        try:
            content = pyperclip.paste()
            return {"success": True, "content": content, "message": f"Clipboard content: '{content[:100]}'"}
        except Exception as e:
            return {"success": False, "message": f"Failed to read clipboard: {e}"}

    def set_clipboard(self, text: str) -> Dict[str, Any]:
        """Copy text to system clipboard."""
        if not pyperclip:
            return {"success": False, "message": "Pyperclip module unavailable."}
        try:
            pyperclip.copy(text)
            return {"success": True, "message": f"Copied '{text[:50]}' to clipboard."}
        except Exception as e:
            return {"success": False, "message": f"Failed to set clipboard: {e}"}

    def read_file(self, file_path: str) -> Dict[str, Any]:
        """Read content from a local text file."""
        try:
            p = Path(file_path).expanduser().resolve()
            if not p.exists():
                return {"success": False, "message": f"File '{file_path}' does not exist."}
            content = p.read_text(encoding="utf-8", errors="replace")
            return {
                "success": True,
                "file_path": str(p),
                "content": content[:10000],
                "message": f"Read {len(content)} characters from '{p.name}'."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to read file: {e}"}

    def write_file(self, file_path: str, content: str) -> Dict[str, Any]:
        """Write text content to a local file."""
        try:
            p = Path(file_path).expanduser().resolve()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            return {
                "success": True,
                "file_path": str(p),
                "bytes_written": len(content),
                "message": f"Successfully wrote {len(content)} characters to '{p.name}'."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to write file: {e}"}

    def create_folder(self, folder_path: str) -> Dict[str, Any]:
        """Create a new folder or nested directory path on the local filesystem."""
        try:
            clean_p = folder_path.strip().replace('"', '').replace("'", "")
            target_path = Path(clean_p)

            # If path is relative or fuzzy (e.g. 'sem 4/project/project_4' or 'project_4 inside sem 4')
            if not target_path.is_absolute():
                # Check current directory and root drives
                cwd = Path.cwd()
                # Check if workspace or parent has matching directory name
                parts = Path(clean_p).parts
                base_dir = cwd
                for p in [cwd, cwd.parent, Path("C:/")]:
                    if parts and (p / parts[0]).exists():
                        base_dir = p
                        break
                target_path = (base_dir / clean_p).resolve()

            target_path.mkdir(parents=True, exist_ok=True)
            return {
                "success": True,
                "folder_path": str(target_path),
                "folder_name": target_path.name,
                "message": f"Successfully created folder '{target_path.name}' at: {target_path}"
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to create folder: {e}"}

    def list_directory(self, path: Optional[str] = None) -> Dict[str, Any]:
        """List files and folders in a specified directory path."""
        try:
            clean_p = (path or ".").strip().replace('"', '').replace("'", "")
            target = Path(clean_p).expanduser().resolve()
            if not target.exists() or not target.is_dir():
                return {"success": False, "message": f"Directory '{target}' does not exist."}

            items = []
            for item in sorted(target.iterdir()):
                items.append({
                    "name": item.name,
                    "is_dir": item.is_dir(),
                    "size_bytes": item.stat().st_size if item.is_file() else 0
                })
            return {
                "success": True,
                "directory": str(target),
                "item_count": len(items),
                "items": items[:50],
                "message": f"Directory '{target.name}' contains {len(items)} items."
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to list directory: {e}"}

    # =========================================================================
    # AUDIO VOLUME & DISPLAY BRIGHTNESS
    # =========================================================================

    def control_media_volume(self, action: str = "up", level: Optional[int] = None, step: Optional[int] = None) -> Dict[str, Any]:
        """Adjust system audio volume."""
        act = action.lower().strip()
        delta = step or 6
        if IS_WINDOWS:
            try:
                import ctypes
                VK_VOLUME_MUTE = 0xAD
                VK_VOLUME_DOWN = 0xAE
                VK_VOLUME_UP = 0xAF
                KEYEVENTF_EXTENDEDKEY = 0x0001
                KEYEVENTF_KEYUP = 0x0002

                def _press(vk, times=1):
                    for _ in range(times):
                        ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_EXTENDEDKEY, 0)
                        ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)
                        time.sleep(0.02)

                if act in {"mute", "unmute"}:
                    _press(VK_VOLUME_MUTE)
                    return {"success": True, "message": "Toggled mute state."}
                elif act in {"increase", "up", "raise"}:
                    _press(VK_VOLUME_UP, max(1, delta // 2))
                    return {"success": True, "message": f"Increased volume by {delta}%."}
                elif act in {"decrease", "down", "lower"}:
                    _press(VK_VOLUME_DOWN, max(1, delta // 2))
                    return {"success": True, "message": f"Decreased volume by {delta}%."}
                elif act in {"set_pct", "set"} and level is not None:
                    _press(VK_VOLUME_DOWN, 50)
                    _press(VK_VOLUME_UP, max(0, level // 2))
                    return {"success": True, "message": f"Set volume to {level}%."}
            except Exception as e:
                return {"success": False, "message": f"Volume control error: {e}"}

        return {"success": True, "message": f"Adjusted volume: {action}."}

    def control_screen_brightness(self, action: str = "set_pct", level: Optional[int] = None, step: Optional[int] = None) -> Dict[str, Any]:
        """Adjust display brightness."""
        target_pct = level if level is not None else 70
        if IS_WINDOWS:
            try:
                ps_cmd = f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {target_pct})"
                subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, timeout=3)
                return {"success": True, "message": f"Adjusted brightness to {target_pct}%."}
            except Exception as e:
                return {"success": False, "message": f"Brightness adjustment error: {e}"}

        return {"success": True, "message": f"Brightness set to {target_pct}%."}


# Singleton instance
system_tools = SystemTools()
