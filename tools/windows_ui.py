"""
Windows UI Automation Tools Layer for Personal AI Assistant.
Extracts live compact UIA accessibility trees, clicks controls, and types text
using pywinauto (UIA backend) per Section 5 of personal-ai-assistant-final-plan.md.
"""

import ctypes
from ctypes import wintypes
from dataclasses import dataclass, field
import json
import os
import re
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

IS_WINDOWS = sys.platform == "win32"

try:
    import pyautogui
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0.05
except Exception:
    pyautogui = None

try:
    import pyperclip
except Exception:
    pyperclip = None

try:
    import win32gui
    import win32con
except Exception:
    win32gui = None
    win32con = None

# Safe pywinauto import
try:
    import pywinauto
    from pywinauto import Desktop, Application
except Exception:
    pywinauto = None
    Desktop = None
    Application = None


@dataclass
class ParsedUIElement:
    """Native Python representation of an accessible UI element."""
    id: str
    name: str
    control_type: str
    automation_id: str
    class_name: str
    bounding_box: Tuple[int, int, int, int]  # (l, t, r, b)
    center: Tuple[int, int]
    is_interactive: bool = True
    is_enabled: bool = True
    is_focused: bool = False
    value: str = ""

    def to_compact_string(self) -> str:
        focus_str = " [FOCUSED]" if self.is_focused else ""
        val_str = f" Value='{self.value}'" if self.value and self.value != self.name else ""
        return f"- [{self.id}] {self.control_type} \"{self.name}\" (Bounds: {self.bounding_box}){val_str}{focus_str}"


class WindowsUITools:
    """Manages Windows Accessibility Tree extraction and interaction via pywinauto."""

    def __init__(self):
        self._last_elements_cache: Dict[str, ParsedUIElement] = {}

    def get_foreground_hwnd(self) -> int:
        """Get the HWND of the current foreground window."""
        if not IS_WINDOWS or not ctypes:
            return 0
        return ctypes.windll.user32.GetForegroundWindow()

    def get_window_title(self, hwnd: int) -> str:
        """Get title of a window by HWND."""
        if not IS_WINDOWS or not ctypes or not hwnd:
            return "Active Window"
        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value or "Active Window"

    def get_ui_tree(self, app_name_or_hwnd: Optional[Any] = None, max_elements: int = 50) -> Dict[str, Any]:
        """
        Extract compact text-first UIA Accessibility Tree of the target or foreground window.
        Returns token-efficient structured representation for LLM planning.
        """
        if not IS_WINDOWS:
            return {"success": False, "message": "Windows UI Automation only supported on Windows OS.", "tree_text": ""}

        target_hwnd = 0
        if isinstance(app_name_or_hwnd, int) and app_name_or_hwnd > 0:
            target_hwnd = app_name_or_hwnd
        elif isinstance(app_name_or_hwnd, str) and app_name_or_hwnd.strip():
            from tools.app_lifecycle import app_lifecycle_tools
            win = app_lifecycle_tools.find_window(app_name_or_hwnd.strip())
            if win:
                target_hwnd = win[0]

        if not target_hwnd or not win32gui or not win32gui.IsWindow(target_hwnd):
            target_hwnd = self.get_foreground_hwnd()

        if not target_hwnd or not win32gui or not win32gui.IsWindow(target_hwnd):
            return {
                "success": False,
                "window_title": "Desktop / No Active Window",
                "hwnd": 0,
                "element_count": 0,
                "elements": [],
                "tree_text": "[No active accessible window detected]"
            }

        try:
            win_title = win32gui.GetWindowText(target_hwnd) or "Active Window"
        except Exception:
            pass

        elements: List[ParsedUIElement] = []
        self._last_elements_cache.clear()

        if pywinauto:
            com_initialized = False
            try:
                import comtypes
                try:
                    comtypes.CoInitialize()
                    com_initialized = True
                except Exception:
                    pass

                app = pywinauto.Application(backend="uia").connect(handle=target_hwnd)
                main_win = app.window(handle=target_hwnd)
                
                # Fetch shallow descendants with depth limit to prevent COM hang on UWP apps
                try:
                    descendants = main_win.descendants(depth=3)
                except Exception:
                    descendants = main_win.children()

                count = 0
                for item in descendants:
                    if count >= max_elements:
                        break
                    try:
                        elem_info = item.element_info
                        rect = elem_info.rectangle
                        w = rect.width()
                        h = rect.height()

                        if w <= 0 or h <= 0 or w > 3840 or h > 2160:
                            continue

                        name = (elem_info.name or "").strip()
                        c_type = elem_info.control_type or "Control"
                        auto_id = (elem_info.automation_id or "").strip()
                        class_name = (elem_info.class_name or "").strip()

                        is_interactive = c_type in {
                            "Button", "Edit", "MenuItem", "ListItem", "TreeItem",
                            "CheckBox", "RadioButton", "ComboBox", "Hyperlink", "TabItem", "Text"
                        } or bool(name)

                        if not is_interactive and not name:
                            continue

                        cx = (rect.left + rect.right) // 2
                        cy = (rect.top + rect.bottom) // 2
                        elem_id = f"elem_{len(elements) + 1}"

                        val = ""
                        try:
                            val = item.get_value() or ""
                        except Exception:
                            pass

                        is_focused = False
                        try:
                            is_focused = bool(item.has_keyboard_focus())
                        except Exception:
                            pass

                        if "result" in auto_id.lower() or "display" in name.lower() or "calculatorresults" in auto_id.lower():
                            is_interactive = True

                        parsed = ParsedUIElement(
                            id=elem_id,
                            name=name or auto_id or f"{c_type} Control",
                            control_type=c_type,
                            automation_id=auto_id,
                            class_name=class_name,
                            bounding_box=(rect.left, rect.top, rect.right, rect.bottom),
                            center=(cx, cy),
                            is_interactive=is_interactive,
                            is_focused=is_focused,
                            value=str(val) if val else name
                        )
                        elements.append(parsed)
                        self._last_elements_cache[elem_id] = parsed
                        count += 1
                    except Exception:
                        continue
            except Exception as e:
                print(f"[WindowsUITools] pywinauto traversal note: {e}")
            finally:
                if com_initialized:
                    try:
                        import comtypes
                        comtypes.CoUninitialize()
                    except Exception:
                        pass

        # Step 2: Fallback to basic window coordinates if tree extraction was sparse
        if not elements:
            rect = wintypes.RECT()
            ctypes.windll.user32.GetWindowRect(target_hwnd, ctypes.byref(rect))
            w = max(100, rect.right - rect.left)
            h = max(100, rect.bottom - rect.top)
            cx, cy = (rect.left + rect.right) // 2, (rect.top + rect.bottom) // 2

            default_elem = ParsedUIElement(
                id="elem_1",
                name=win_title,
                control_type="Window",
                automation_id="",
                class_name="Window",
                bounding_box=(rect.left, rect.top, rect.right, rect.bottom),
                center=(cx, cy),
                is_interactive=True,
                is_focused=True,
                value=win_title
            )
            elements.append(default_elem)
            self._last_elements_cache["elem_1"] = default_elem

        calc_result = ""
        control_lines = []
        for el in elements:
            if "calculatorresults" in el.automation_id.lower() or "display is" in el.name.lower():
                calc_result = f"Current Calculator Display: \"{el.name or el.value}\""
            elif len(control_lines) < 35:
                control_lines.append(el.to_compact_string())

        lines = [f"Active Window: \"{win_title}\" (HWND: {target_hwnd})"]
        if calc_result:
            lines.append(calc_result)
        lines.append(f"Interactive Controls ({len(control_lines)} detected):")
        lines.extend(control_lines)

        tree_text = "\n".join(lines)
        return {
            "success": True,
            "window_title": win_title,
            "hwnd": target_hwnd,
            "element_count": len(elements),
            "tree_text": tree_text,
            "elements": [el.__dict__ for el in elements]
        }

    def _resolve_element(self, id_or_name: str) -> Optional[ParsedUIElement]:
        """Find an element from the cached tree by ID, exact name, automation ID, or substring."""
        clean_q = id_or_name.strip().lower()
        if clean_q in self._last_elements_cache:
            return self._last_elements_cache[clean_q]

        for el in self._last_elements_cache.values():
            if el.id.lower() == clean_q or el.name.lower() == clean_q or el.automation_id.lower() == clean_q:
                return el

        for el in self._last_elements_cache.values():
            if clean_q in el.name.lower() or clean_q in el.automation_id.lower():
                return el

        return None

    def send_keys(self, keys: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Send keyboard keystrokes or hotkeys directly to the active or named window."""
        if not keys:
            return {"success": False, "message": "Keys string cannot be empty."}

        if app_name:
            from tools.app_lifecycle import app_lifecycle_tools
            win = app_lifecycle_tools.find_window(app_name)
            if win:
                app_lifecycle_tools.focus_app_by_hwnd(win[0])
                time.sleep(0.15)

        if pyautogui:
            k_clean = keys.strip()
            k_low = k_clean.lower()

            # Caret notation hotkeys (e.g. ^t, ^w, ^n, ^a, ^c, ^v, ^s)
            if len(k_clean) == 2 and k_clean.startswith("^") and k_clean[1].isalpha():
                char = k_clean[1].lower()
                pyautogui.hotkey("ctrl", char)
            elif k_low.startswith("{ctrl}"):
                char = k_low.replace("{ctrl}", "").strip()
                pyautogui.hotkey("ctrl", char)
            elif k_low in {"enter", "tab", "esc", "escape", "backspace", "delete", "up", "down", "left", "right", "space"}:
                pyautogui.press(k_low)
            elif "+" in k_clean and any(mod in k_low for mod in ["ctrl", "alt", "shift", "win"]):
                parts = [p.strip().lower() for p in k_clean.split("+")]
                pyautogui.hotkey(*parts)
            else:
                if pyperclip and (len(k_clean) > 8 or "\n" in k_clean):
                    pyperclip.copy(k_clean)
                    pyautogui.hotkey("ctrl", "v")
                else:
                    pyautogui.typewrite(k_clean, interval=0.04)

            return {
                "success": True,
                "keys_sent": keys,
                "message": f"Successfully sent keystrokes '{keys}' to active window."
            }
        return {"success": False, "message": "PyAutoGUI interaction engine unavailable."}

    def click_element(self, id_or_name: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Click an accessible UI element by runtime ID or name."""
        if not self._last_elements_cache:
            self.get_ui_tree(app_name)

        elem = self._resolve_element(id_or_name)
        if not elem:
            self.get_ui_tree(app_name)
            elem = self._resolve_element(id_or_name)

        if not elem:
            return {"success": False, "message": f"Element '{id_or_name}' not found in current UI tree."}

        cx, cy = elem.center
        if pyautogui:
            pyautogui.click(x=cx, y=cy)
            time.sleep(0.1)
            return {
                "success": True,
                "clicked_element": elem.name,
                "coordinates": (cx, cy),
                "message": f"Clicked [{elem.id}] '{elem.name}' at ({cx}, {cy})."
            }

        return {"success": False, "message": "PyAutoGUI interaction engine unavailable."}

    def right_click_element(self, id_or_name: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Right-click an accessible UI element to open context menu or options."""
        if not self._last_elements_cache:
            self.get_ui_tree(app_name)

        elem = self._resolve_element(id_or_name)
        if not elem:
            self.get_ui_tree(app_name)
            elem = self._resolve_element(id_or_name)

        if not elem:
            return {"success": False, "message": f"Element '{id_or_name}' not found in current UI tree."}

        cx, cy = elem.center
        if pyautogui:
            pyautogui.rightClick(x=cx, y=cy)
            time.sleep(0.15)
            return {
                "success": True,
                "clicked_element": elem.name,
                "coordinates": (cx, cy),
                "message": f"Right-clicked [{elem.id}] '{elem.name}' at ({cx}, {cy})."
            }
        return {"success": False, "message": "PyAutoGUI interaction engine unavailable."}

    def double_click_element(self, id_or_name: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Double-click an accessible UI element."""
        if not self._last_elements_cache:
            self.get_ui_tree(app_name)

        elem = self._resolve_element(id_or_name)
        if not elem:
            self.get_ui_tree(app_name)
            elem = self._resolve_element(id_or_name)

        if not elem:
            return {"success": False, "message": f"Element '{id_or_name}' not found in current UI tree."}

        cx, cy = elem.center
        if pyautogui:
            pyautogui.doubleClick(x=cx, y=cy)
            time.sleep(0.1)
            return {
                "success": True,
                "clicked_element": elem.name,
                "coordinates": (cx, cy),
                "message": f"Double-clicked [{elem.id}] '{elem.name}' at ({cx}, {cy})."
            }
        return {"success": False, "message": "PyAutoGUI interaction engine unavailable."}

    def type_text(self, id_or_name: str, text: str, app_name: Optional[str] = None, clear_first: bool = False) -> Dict[str, Any]:
        """Focus an input control and type text."""
        click_res = self.click_element(id_or_name, app_name)
        if not click_res.get("success"):
            return click_res

        time.sleep(0.1)
        if pyautogui:
            if clear_first:
                pyautogui.hotkey("ctrl", "a")
                pyautogui.press("backspace")

            if pyperclip:
                pyperclip.copy(text)
                pyautogui.hotkey("ctrl", "v")
            else:
                pyautogui.typewrite(text, interval=0.02)

            return {
                "success": True,
                "typed_text": text,
                "target_element": id_or_name,
                "message": f"Typed text into '{id_or_name}' successfully."
            }

        return {"success": False, "message": "PyAutoGUI unavailable for text typing."}

    def get_element_state(self, id_or_name: str, app_name: Optional[str] = None) -> Dict[str, Any]:
        """Inspect the current state of a UI element."""
        if not self._last_elements_cache:
            self.get_ui_tree(app_name)
        elem = self._resolve_element(id_or_name)
        if not elem:
            return {"success": False, "message": f"Element '{id_or_name}' not found."}

        return {
            "success": True,
            "id": elem.id,
            "name": elem.name,
            "control_type": elem.control_type,
            "value": elem.value,
            "bounding_box": elem.bounding_box,
            "center": elem.center,
            "is_focused": elem.is_focused
        }

    @staticmethod
    def _resolve_browser_exe(browser_name: str) -> Optional[str]:
        """Find the exact executable path for major Windows browsers."""
        b_low = browser_name.lower().strip()
        if "edge" in b_low or "msedge" in b_low:
            for path in [
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
            ]:
                if os.path.exists(path):
                    return path
            return "msedge.exe"
        elif "chrome" in b_low:
            for path in [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
            ]:
                if os.path.exists(path):
                    return path
            return "chrome.exe"
        return None

    def open_browser_tab(self, url: str, browser: Optional[str] = None) -> Dict[str, Any]:
        """Open a URL in a specific browser (e.g. 'edge', 'chrome', 'firefox') or active browser."""
        import subprocess
        import webbrowser

        target = url.strip()
        if not target.startswith(("http://", "https://")):
            target = f"https://{target}"

        # Determine target browser executable
        b_target = (browser or "").lower().strip()
        if not b_target:
            active_title = self.get_window_title(self.get_foreground_hwnd()).lower()
            if "edge" in active_title:
                b_target = "edge"
            elif "chrome" in active_title:
                b_target = "chrome"

        if "edge" in b_target or "msedge" in b_target:
            edge_exe = self._resolve_browser_exe("edge") or "msedge.exe"
            try:
                subprocess.Popen([edge_exe, target])
                return {"success": True, "url": target, "browser": "edge", "message": f"Opened '{target}' in Microsoft Edge."}
            except Exception as e:
                print(f"[WindowsUITools] Edge launch error: {e}")
        elif "chrome" in b_target:
            chrome_exe = self._resolve_browser_exe("chrome") or "chrome.exe"
            try:
                subprocess.Popen([chrome_exe, target])
                return {"success": True, "url": target, "browser": "chrome", "message": f"Opened '{target}' in Google Chrome."}
            except Exception as e:
                print(f"[WindowsUITools] Chrome launch error: {e}")

        webbrowser.open_new_tab(target)
        return {"success": True, "url": target, "browser": "default", "message": f"Opened '{target}' in default browser tab."}

    def open_browser_tabs(self, urls: List[str], browser: Optional[str] = None) -> Dict[str, Any]:
        """Open multiple URLs simultaneously in the specified browser."""
        if not urls:
            return {"success": False, "message": "No URLs provided."}

        results = []
        for u in urls:
            if isinstance(u, str) and u.strip():
                res = self.open_browser_tab(u.strip(), browser)
                results.append(res)
                time.sleep(0.15)
        return {
            "success": True,
            "opened_tabs": len(results),
            "browser": browser or "active",
            "message": f"Successfully opened {len(results)} tabs in {browser or 'browser'}."
        }


# Singleton instance
windows_ui_tools = WindowsUITools()

