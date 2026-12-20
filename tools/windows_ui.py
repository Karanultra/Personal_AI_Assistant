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

    def _open_whatsapp_chat(self, contact: str) -> Tuple[bool, Any, int, int]:
        """Unified robust helper to activate WhatsApp, search contact, and open conversation.
        
        Key design decisions:
        - NEVER press Esc in WhatsApp (it closes the active chat and returns to blank canvas)
        - Use screen-size-aware coordinates since display is 1536x864 (125% DPI scaling)
        - WhatsApp is a UWP app invisible to EnumWindows; rely on GetForegroundWindow after launch
        - Always clear search bar completely before typing new contact name
        """
        from tools.app_lifecycle import app_lifecycle_tools
        app_lifecycle_tools.open_app("WhatsApp")
        time.sleep(0.8)

        if not pyautogui:
            return False, None, 0, 0

        # After open_app("WhatsApp"), WhatsApp should be foreground
        # WhatsApp UWP is invisible to find_window, so we rely on GetForegroundWindow
        hwnd = self.get_foreground_hwnd()
        rect = wintypes.RECT()
        if hwnd:
            ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w = rect.right - rect.left
        h = rect.bottom - rect.top

        # If foreground window rect looks invalid, use full screen
        if w < 300 or h < 300:
            screen_w, screen_h = pyautogui.size()
            # Assume WhatsApp is snapped to right half of screen
            rect.left = screen_w // 2
            rect.top = 0
            rect.right = screen_w
            rect.bottom = screen_h
            w = screen_w // 2
            h = screen_h

        print(f"[WhatsApp] Window RECT: left={rect.left}, top={rect.top}, right={rect.right}, bottom={rect.bottom}, W={w}, H={h}")

        # ── Step 1: Clear any existing search ──
        # Click the X (clear) button at the right side of the search bar
        # Search bar spans from ~10% to ~43% of window width, X button is at ~42%
        clear_btn_x = rect.left + int(w * 0.42)
        search_bar_y = rect.top + int(h * 0.22)
        pyautogui.click(x=clear_btn_x, y=search_bar_y)
        time.sleep(0.15)

        # ── Step 2: Activate search via Ctrl+F (universal WhatsApp search shortcut) ──
        pyautogui.hotkey("ctrl", "f")
        time.sleep(0.3)

        # ── Step 3: Triple-clear any leftover text ──
        pyautogui.hotkey("ctrl", "a")
        time.sleep(0.05)
        pyautogui.press("backspace")
        time.sleep(0.05)
        pyautogui.press("delete")
        time.sleep(0.05)

        # ── Step 4: Type the target contact name ──
        search_query = contact.strip()
        if pyperclip:
            pyperclip.copy(search_query)
            pyautogui.hotkey("ctrl", "v")
        else:
            pyautogui.typewrite(search_query, interval=0.03)
        time.sleep(1.0)

        # ── Step 5: Click on the first search result row ──
        # After searching, the first contact result appears in the left sidebar
        # The chat list section header "Chats" is at ~35% Y, first row at ~43-48% Y
        row_x = rect.left + int(w * 0.20)
        
        # Click at multiple Y positions to maximize chance of hitting the contact row
        for y_pct in [0.46, 0.43, 0.50]:
            row_y = rect.top + int(h * y_pct)
            pyautogui.click(x=row_x, y=row_y)
            time.sleep(0.2)

        # Final Enter as backup to open the selected contact
        pyautogui.press("enter")
        time.sleep(0.8)

        return True, rect, w, h

    def open_whatsapp_chat(self, contact: str) -> Dict[str, Any]:
        """Open conversation chat with a contact on WhatsApp Desktop."""
        if not contact:
            return {"success": False, "message": "Contact name cannot be empty."}
        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}
        return {"success": True, "contact": contact, "message": f"Successfully opened WhatsApp chat with '{contact}'."}

    def scroll_whatsapp_chat(self, direction: str = "up", amount: int = 5) -> Dict[str, Any]:
        """Scroll chat history up or down in the active WhatsApp conversation."""
        hwnd = self.get_foreground_hwnd()
        rect = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w = rect.right - rect.left
        h = rect.bottom - rect.top

        # Focus center of chat messages area
        chat_cx = int(rect.left + w * 0.65)
        chat_cy = int(rect.top + h * 0.5)
        pyautogui.click(x=chat_cx, y=chat_cy)
        time.sleep(0.1)

        scroll_val = int(amount) * 120
        if "up" in direction.lower():
            pyautogui.scroll(scroll_val)
            for _ in range(min(amount, 8)):
                pyautogui.press("pageup")
                time.sleep(0.05)
        else:
            pyautogui.scroll(-scroll_val)
            for _ in range(min(amount, 8)):
                pyautogui.press("pagedown")
                time.sleep(0.05)

        return {"success": True, "direction": direction, "message": f"Scrolled chat {direction}."}

    def open_whatsapp_settings(self) -> Dict[str, Any]:
        """Open Settings in WhatsApp Desktop."""
        from tools.app_lifecycle import app_lifecycle_tools
        app_lifecycle_tools.open_app("WhatsApp")
        time.sleep(0.4)

        # WhatsApp settings shortcut: Ctrl + Comma
        pyautogui.hotkey("ctrl", ",")
        time.sleep(0.4)

        # Fallback: Click settings icon at bottom-left rail
        hwnd = self.get_foreground_hwnd()
        rect = wintypes.RECT()
        ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect))
        pyautogui.click(x=rect.left + 24, y=rect.bottom - 24)
        time.sleep(0.3)

        return {"success": True, "message": "Opened WhatsApp Settings."}

    def send_whatsapp_message(self, contact: str, message: str) -> Dict[str, Any]:
        """Send a text message to a contact on WhatsApp Desktop."""
        if not contact or not message:
            return {"success": False, "message": "Contact and message cannot be empty."}

        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}

        # Focus message composer
        input_x = int(rect.left + w * 0.65)
        input_y = int(rect.bottom - 45) if (rect.bottom - 45 > rect.top) else int(rect.top + h * 0.94)
        pyautogui.click(x=input_x, y=input_y)
        time.sleep(0.2)

        # Paste and send message
        if pyperclip:
            pyperclip.copy(message)
            pyautogui.hotkey("ctrl", "v")
        else:
            pyautogui.typewrite(message, interval=0.03)
        time.sleep(0.25)
        pyautogui.press("enter")
        time.sleep(0.2)

        return {
            "success": True,
            "contact": contact,
            "message": f"Successfully sent message '{message}' to '{contact}' on WhatsApp."
        }

    def call_whatsapp(self, contact: str, call_type: str = "video") -> Dict[str, Any]:
        """Initiate an audio/voice or video call to a contact on WhatsApp Desktop."""
        if not contact:
            return {"success": False, "message": "Contact cannot be empty."}

        is_video = any(v in call_type.lower() for v in ["video", "vid", "camera", "cam"])
        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}

        time.sleep(0.8)

        # Chat header: contact avatar + name + [video] [phone] [search] [⋮]
        # Icons are in the RIGHT pane header, which starts at ~46% of window width
        # Header center Y is at ~11% of window height
        header_y = rect.top + int(h * 0.11)

        if is_video:
            # Video call icon: ~25% from right edge of window
            call_x = rect.right - int(w * 0.25)
            label = "video"
        else:
            # Voice call icon: ~17.5% from right edge of window
            call_x = rect.right - int(w * 0.175)
            label = "voice"

        print(f"[WhatsApp Call] Clicking {label} icon at ({call_x}, {header_y}), rect.right={rect.right}, w={w}")
        
        pyautogui.moveTo(call_x, header_y, duration=0.2)
        time.sleep(0.2)
        pyautogui.click(x=call_x, y=header_y)
        time.sleep(0.3)
        pyautogui.click(x=call_x, y=header_y)
        time.sleep(0.3)

        # Confirm call modal if it appears
        time.sleep(0.6)
        pyautogui.press("enter")
        time.sleep(0.3)

        return {
            "success": True,
            "contact": contact,
            "call_type": label,
            "message": f"Successfully initiated WhatsApp {label} call to '{contact}'."
        }

    def send_whatsapp_file(self, contact: str, file_path: str, caption: Optional[str] = None) -> Dict[str, Any]:
        """Send a document, PDF, image, or file to a contact on WhatsApp Desktop."""
        if not contact or not file_path:
            return {"success": False, "message": "Contact and file path cannot be empty."}

        from pathlib import Path
        resolved_file = Path(file_path).expanduser().resolve()
        if not resolved_file.exists():
            return {"success": False, "message": f"File '{file_path}' does not exist on disk."}

        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}

        time.sleep(0.4)

        # Click Attachment (+) button in chat composer
        attach_x = int(rect.left + w * 0.40)
        attach_y = int(rect.bottom - 45)
        pyautogui.click(x=attach_x, y=attach_y)
        time.sleep(0.35)

        # Choose Document or Photos & Videos
        is_media = resolved_file.suffix.lower() in [".png", ".jpg", ".jpeg", ".mp4", ".gif", ".mov"]
        if is_media:
            pyautogui.click(x=attach_x, y=attach_y - 85)
        else:
            pyautogui.click(x=attach_x, y=attach_y - 125)

        time.sleep(0.6)  # Wait for Windows File Open dialog

        # Paste file path into file picker and confirm
        if pyperclip:
            pyperclip.copy(str(resolved_file))
            pyautogui.hotkey("ctrl", "v")
        else:
            pyautogui.typewrite(str(resolved_file), interval=0.02)
        time.sleep(0.3)
        pyautogui.press("enter")
        time.sleep(0.8)  # Preview load

        if caption:
            if pyperclip:
                pyperclip.copy(caption)
                pyautogui.hotkey("ctrl", "v")
            else:
                pyautogui.typewrite(caption, interval=0.02)
            time.sleep(0.2)

        pyautogui.press("enter")
        time.sleep(0.3)

        return {
            "success": True,
            "contact": contact,
            "file_name": resolved_file.name,
            "message": f"Successfully sent file '{resolved_file.name}' to '{contact}' on WhatsApp."
        }

    def send_whatsapp_voice_note(self, contact: str, duration_seconds: int = 5) -> Dict[str, Any]:
        """Record and send a voice note / audio message to a contact on WhatsApp Desktop."""
        if not contact:
            return {"success": False, "message": "Contact cannot be empty."}

        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}

        time.sleep(0.4)
        mic_x = int(rect.right - 35)
        mic_y = int(rect.bottom - 45)

        # Click mic to record
        pyautogui.click(x=mic_x, y=mic_y)
        record_time = max(2, min(int(duration_seconds), 20))
        time.sleep(record_time)

        # Click again to send
        pyautogui.click(x=mic_x, y=mic_y)
        time.sleep(0.3)

        return {
            "success": True,
            "contact": contact,
            "duration": record_time,
            "message": f"Successfully recorded and sent a {record_time}-second voice note to '{contact}' on WhatsApp."
        }

    def delete_whatsapp_message(self, contact: str, message_text: Optional[str] = None) -> Dict[str, Any]:
        """Delete a specific or recent message from WhatsApp chat."""
        ok, rect, w, h = self._open_whatsapp_chat(contact)
        if not ok:
            return {"success": False, "message": f"Could not open WhatsApp conversation for '{contact}'."}

        # Scroll to latest sent message at bottom of conversation
        pyautogui.press("end")
        time.sleep(0.3)

        # 2. Target and right-click the last sent message bubble on the right side of the chat area
        target_cx = int(rect.left + w * 0.75)
        target_cy = int(rect.bottom - 110) if (rect.bottom - 110 > rect.top) else int(rect.top + h * 0.82)

        pyautogui.moveTo(target_cx, target_cy, duration=0.2)
        time.sleep(0.1)
        pyautogui.rightClick(x=target_cx, y=target_cy)
        time.sleep(0.4)

        # 3. Select 'Delete' / Trash Icon:
        pyautogui.press("d")
        time.sleep(0.15)
        pyautogui.press("enter")
        time.sleep(0.35)

        for _ in range(7):
            pyautogui.press("down")
            time.sleep(0.03)
        pyautogui.press("enter")
        time.sleep(0.35)

        # Selection mode fallback clicks
        top_trash_x = int(rect.right - 85)
        top_trash_y = int(rect.top + 48)
        pyautogui.click(x=top_trash_x, y=top_trash_y)
        time.sleep(0.2)
        pyautogui.click(x=int(rect.right - 55), y=top_trash_y)
        time.sleep(0.2)

        bottom_trash_x = int(rect.right - 85)
        bottom_trash_y = int(rect.bottom - 45)
        pyautogui.click(x=bottom_trash_x, y=bottom_trash_y)
        time.sleep(0.3)

        # 4. Confirm WhatsApp 'Delete message?' modal ('Delete for me' / 'Delete for everyone'):
        center_x = int(rect.left + w * 0.5)
        center_y = int(rect.top + h * 0.5)
        delete_btn_x = int(center_x + 80)
        delete_btn_y = int(center_y + 45)
        pyautogui.click(x=delete_btn_x, y=delete_btn_y)
        time.sleep(0.2)

        # Keyboard confirmation: Tab moves focus from Cancel to Delete button, then Enter confirms
        pyautogui.press("tab")
        time.sleep(0.1)
        pyautogui.press("enter")
        time.sleep(0.2)
        pyautogui.press("enter")
        time.sleep(0.2)

        return {
            "success": True,
            "contact": contact,
            "message": f"Successfully deleted message for '{contact}' on WhatsApp."
        }

    def interact_with_file_dialog(self, file_path: str, action: str = "open") -> Dict[str, Any]:
        """
        Automate Windows native file picker dialogs (Open/Save As).
        Handles the common file dialog (#32770) by typing path directly into the filename field.

        Args:
            file_path: Full path to file (for Open) or desired filename (for Save)
            action: "open" or "save" - determines which button to click

        Returns:
            Dict with success status and message
        """
        if not IS_WINDOWS or not pyautogui:
            return {"success": False, "message": "File dialog automation requires Windows and pyautogui."}

        try:
            import pywinauto
            from pywinauto import Desktop
            from pathlib import Path

            # Resolve full path
            target_path = Path(file_path).expanduser().resolve()

            # Wait for file dialog window to appear (common dialog class #32770)
            time.sleep(0.5)
            desktop = Desktop(backend="uia")

            # Find file dialog window by class name or common titles
            dialog_titles = ["Open", "Save As", "Browse", "Select File", "Choose File", "Öffnen", "Guardar"]
            dialog_window = None

            for title_hint in dialog_titles:
                try:
                    windows = desktop.windows()
                    for w in windows:
                        win_title = w.window_text().lower()
                        if title_hint.lower() in win_title or "file" in win_title or "dialog" in win_title:
                            dialog_window = w
                            break
                    if dialog_window:
                        break
                except Exception:
                    continue

            if not dialog_window:
                # Fallback: try to find by class name #32770
                try:
                    dialog_window = desktop.window(class_name="#32770")
                except Exception:
                    return {"success": False, "message": "File dialog window not found. Please open the file picker first."}

            # Find the filename input field (Edit control with "File name:" label nearby)
            filename_edit = None
            try:
                # Try multiple strategies to find filename field
                for ctrl in dialog_window.descendants():
                    ctrl_type = ctrl.element_info.control_type
                    if ctrl_type == "Edit":
                        # Check if it's the filename field (usually labeled "File name:" or has AutomationId)
                        auto_id = ctrl.element_info.automation_id
                        if auto_id and ("filename" in auto_id.lower() or "1148" in auto_id):
                            filename_edit = ctrl
                            break
                        # Also try by checking nearby labels
                        try:
                            parent = ctrl.parent()
                            for sibling in parent.children():
                                if sibling.window_text().lower() in ["file name:", "filename:", "nombre:", "dateiname:"]:
                                    filename_edit = ctrl
                                    break
                        except Exception:
                            pass

                # Fallback: just use the first visible Edit control
                if not filename_edit:
                    filename_edit = dialog_window.child_window(control_type="Edit", found_index=0)

            except Exception as e:
                return {"success": False, "message": f"Could not locate filename input field: {e}"}

            # Type the full file path into the filename field
            filename_edit.set_focus()
            time.sleep(0.1)
            filename_edit.set_edit_text(str(target_path))
            time.sleep(0.2)

            # Find and click the appropriate button (Open/Save)
            button_text = "Open" if action.lower() == "open" else "Save"
            button_alternatives = {
                "open": ["Open", "OK", "Abrir", "Öffnen", "開く"],
                "save": ["Save", "OK", "Guardar", "Speichern", "保存"]
            }

            button = None
            for btn_text in button_alternatives.get(action.lower(), [button_text]):
                try:
                    button = dialog_window.child_window(title=btn_text, control_type="Button")
                    if button.exists():
                        break
                except Exception:
                    continue

            if not button or not button.exists():
                # Fallback: try by automation ID (1 = OK/Open button typically)
                try:
                    button = dialog_window.child_window(auto_id="1", control_type="Button")
                except Exception:
                    return {"success": False, "message": f"Could not find '{button_text}' button in file dialog."}

            # Click the button
            button.click()
            time.sleep(0.3)

            # Handle "File already exists" confirmation if saving
            if action.lower() == "save":
                try:
                    confirm_dlg = desktop.window(title_re=".*[Cc]onfirm.*|.*[Rr]eplace.*|.*[Oo]verwrite.*")
                    if confirm_dlg.exists(timeout=1):
                        yes_btn = confirm_dlg.child_window(title_re="Yes|OK|Replace|Overwrite", control_type="Button")
                        if yes_btn.exists():
                            yes_btn.click()
                except Exception:
                    pass  # No confirmation needed

            return {
                "success": True,
                "file_path": str(target_path),
                "action": action,
                "message": f"Successfully {'opened' if action == 'open' else 'saved'} file: {target_path.name}"
            }

        except Exception as e:
            return {"success": False, "message": f"File dialog automation failed: {e}"}


# Singleton instance
windows_ui_tools = WindowsUITools()
