"""
Unified Dynamic Tool Registry for Personal AI Assistant.
Central dispatcher with 3-tier guardrail enforcement and SQLite audit logging
per Section 5 & 6 of personal-ai-assistant-final-plan.md.
"""

from dataclasses import dataclass
import json
import time
from typing import Any, Callable, Dict, List, Optional

from guardrails import ConfirmationTier, guardrail_manager
from memory import assistant_memory
from tools import (
    app_lifecycle_tools,
    windows_ui_tools,
    web_playwright_tools,
    vision_fallback_tools,
    system_tools,
)


@dataclass
class ToolResult:
    """Standardized tool execution output."""
    tool_name: str
    success: bool
    output: str
    data: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tool_name": self.tool_name,
            "success": self.success,
            "output": self.output,
            "data": self.data
        }


class ToolRegistry:
    """
    Central tool registry mapping LLM function calls to tool implementations
    with mandatory guardrail pass and audit logging.
    """

    def __init__(self):
        self._handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
            # 1. App Lifecycle Category (Plan Section 5)
            "open_app": lambda args: app_lifecycle_tools.open_app(args.get("name", args.get("app_name", ""))),
            "close_app": lambda args: app_lifecycle_tools.close_app(args.get("name", args.get("app_name", ""))),
            "focus_app": lambda args: app_lifecycle_tools.focus_app(args.get("name", args.get("app_name", ""))),
            "list_running_apps": lambda args: app_lifecycle_tools.list_running_apps(),

            "get_ui_tree": lambda args: windows_ui_tools.get_ui_tree(args.get("app_name", args.get("hwnd", None))),
            "click_element": lambda args: windows_ui_tools.click_element(args.get("id", args.get("name", "")), args.get("app_name")),
            "right_click_element": lambda args: windows_ui_tools.right_click_element(args.get("id", args.get("name", "")), args.get("app_name")),
            "double_click_element": lambda args: windows_ui_tools.double_click_element(args.get("id", args.get("name", "")), args.get("app_name")),
            "type_text": lambda args: windows_ui_tools.type_text(args.get("id", args.get("name", "")), args.get("text", ""), args.get("app_name")),
            "send_keys": lambda args: windows_ui_tools.send_keys(args.get("keys", args.get("text", "")), args.get("app_name")),
            "get_element_state": lambda args: windows_ui_tools.get_element_state(args.get("id", args.get("name", "")), args.get("app_name")),

            # 3. Web Interaction Category (Plan Section 5)
            "navigate": lambda args: web_playwright_tools.navigate(args.get("url", "")),
            "open_browser_tab": lambda args: windows_ui_tools.open_browser_tab(args.get("url", ""), args.get("browser")),
            "open_browser_tabs": lambda args: windows_ui_tools.open_browser_tabs(args.get("urls", []), args.get("browser")),
            "get_page_snapshot": lambda args: web_playwright_tools.get_page_snapshot(),
            "click": lambda args: web_playwright_tools.click(args.get("selector", "")),
            "fill": lambda args: web_playwright_tools.fill(args.get("selector", ""), args.get("text", "")),

            # 4. Vision Fallback Category (Plan Section 5)
            "screenshot": lambda args: vision_fallback_tools.screenshot(args.get("filename_hint", "screenshot")),
            "click_at": lambda args: vision_fallback_tools.click_at(int(args.get("x", 0)), int(args.get("y", 0)), args.get("button", "left")),

            # 5. System & File Category (Plan Section 5)
            "get_system_metrics": lambda args: system_tools.get_system_metrics(),
            "set_timer": lambda args: system_tools.set_timer(int(args.get("duration_seconds", 60)), args.get("message", "Timer finished!")),
            "get_clipboard": lambda args: system_tools.get_clipboard(),
            "set_clipboard": lambda args: system_tools.set_clipboard(args.get("text", "")),
            "read_file": lambda args: system_tools.read_file(args.get("path", "")),
            "write_file": lambda args: system_tools.write_file(args.get("path", ""), args.get("content", "")),
            "create_folder": lambda args: system_tools.create_folder(args.get("path", args.get("folder_path", args.get("name", "")))),
            "list_directory": lambda args: system_tools.list_directory(args.get("path", None)),
            "control_media_volume": lambda args: system_tools.control_media_volume(args.get("action", "up"), args.get("level"), args.get("step")),
            "control_screen_brightness": lambda args: system_tools.control_screen_brightness(args.get("action", "set_pct"), args.get("level"), args.get("step")),
        }

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> ToolResult:
        """
        Execute a tool by name, passing through 3-tier guardrails and recording to SQLite audit log.
        """
        handler = self._handlers.get(tool_name)
        if not handler:
            return ToolResult(tool_name, False, f"Unknown tool '{tool_name}'.", {})

        # Step 1: Guardrail authorization check
        is_auth, auth_msg, tier = guardrail_manager.check_and_authorize(tool_name, arguments)
        if not is_auth:
            # Record unauthorized attempt in audit log
            assistant_memory.record_audit(
                tool_name=tool_name,
                parameters=arguments,
                confirmation_tier=tier.value,
                user_approved=False,
                success=False,
                output_summary="",
                error_message=auth_msg
            )
            return ToolResult(tool_name, False, f"ðŸ›‘ [BLOCKED BY GUARDRAIL] {auth_msg}", {"tier": tier.value})

        # Step 2: Tool execution
        t0 = time.time()
        try:
            raw_res = handler(arguments)
            success = bool(raw_res.get("success", True))
            output_msg = str(raw_res.get("message") or raw_res.get("summary") or json.dumps(raw_res))

            # Step 3: Record successful or failed execution to SQLite audit log
            assistant_memory.record_audit(
                tool_name=tool_name,
                parameters=arguments,
                confirmation_tier=tier.value,
                user_approved=True,
                success=success,
                output_summary=output_msg,
                error_message="" if success else output_msg
            )

            return ToolResult(tool_name, success, output_msg, raw_res)

        except Exception as e:
            err_msg = str(e)
            assistant_memory.record_audit(
                tool_name=tool_name,
                parameters=arguments,
                confirmation_tier=tier.value,
                user_approved=True,
                success=False,
                output_summary="",
                error_message=err_msg
            )
            return ToolResult(tool_name, False, f"Execution failed for '{tool_name}': {err_msg}", {"error": err_msg})

    @staticmethod
    def get_openai_tools_schema() -> List[Dict[str, Any]]:
        """Standardized OpenAI / Ollama function tool schemas per Section 5."""
        return [
            # App Lifecycle
            {
                "type": "function",
                "function": {
                    "name": "open_app",
                    "description": "Open or focus a Windows desktop or web application by name.",
                    "parameters": {
                        "type": "object",
                        "properties": {"name": {"type": "string", "description": "Name of application (e.g. 'Notepad', 'Chrome', 'Calculator')"}},
                        "required": ["name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "close_app",
                    "description": "Close a running application or window.",
                    "parameters": {
                        "type": "object",
                        "properties": {"name": {"type": "string", "description": "Name of application to close."}},
                        "required": ["name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "focus_app",
                    "description": "Bring an already running application window to the foreground.",
                    "parameters": {
                        "type": "object",
                        "properties": {"name": {"type": "string", "description": "Name or title of application."}},
                        "required": ["name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_running_apps",
                    "description": "List all active visible desktop windows and processes.",
                    "parameters": {
                        "type": "object",
                        "properties": {"filter": {"type": "string", "description": "Optional search term."}},
                        "required": []
                    }
                }
            },

            # Windows UI Interaction
            {
                "type": "function",
                "function": {
                    "name": "get_ui_tree",
                    "description": "Get compact text representation of the live Windows UI Automation (UIA) tree for the active window.",
                    "parameters": {
                        "type": "object",
                        "properties": {"app_name": {"type": "string", "description": "Optional application name or window title."}},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "click_element",
                    "description": "Click a Windows UI control identified in the UIA tree by element ID or name.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "description": "Runtime element ID (e.g. 'elem_1') or name from UIA tree."},
                            "app_name": {"type": "string", "description": "Optional application name."}
                        },
                        "required": ["id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "type_text",
                    "description": "Type text into a Windows UI input field or editor.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "description": "Target element ID or name."},
                            "text": {"type": "string", "description": "The exact text to type."},
                            "app_name": {"type": "string", "description": "Optional application name."}
                        },
                        "required": ["id", "text"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_keys",
                    "description": "Send keyboard keystrokes or text directly to the active focused window (e.g. '2^8=', '25*4=', 'hello world', 'enter', 'ctrl+s').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "keys": {"type": "string", "description": "The text or key sequence to send."},
                            "app_name": {"type": "string", "description": "Optional application name."}
                        },
                        "required": ["keys"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "right_click_element",
                    "description": "Right-click a Windows UI control identified in the UIA tree (e.g. to open context menus, delete items, copy).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "description": "Runtime element ID (e.g. 'elem_1') or name from UIA tree."},
                            "app_name": {"type": "string", "description": "Optional application name."}
                        },
                        "required": ["id"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "double_click_element",
                    "description": "Double-click a Windows UI element (e.g. to open a file, launch item, or select word).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string", "description": "Runtime element ID or name."},
                            "app_name": {"type": "string", "description": "Optional application name."}
                        },
                        "required": ["id"]
                    }
                }
            },

            # Web Interaction (Playwright)
            {
                "type": "function",
                "function": {
                    "name": "navigate",
                    "description": "Navigate browser to a URL (e.g. 'https://youtube.com', 'https://google.com', 'https://www.youtube.com/results?search_query=...').",
                    "parameters": {
                        "type": "object",
                        "properties": {"url": {"type": "string", "description": "Target web URL."}},
                        "required": ["url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_browser_tab",
                    "description": "Open a website URL in a new browser tab (e.g. 'https://twitter.com', 'https://facebook.com'). Supports specifying target browser like 'edge' or 'chrome'.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "Target web URL to open in new tab."},
                            "browser": {"type": "string", "description": "Target browser (e.g. 'edge', 'chrome', 'firefox')."}
                        },
                        "required": ["url"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_browser_tabs",
                    "description": "Open multiple website URLs simultaneously in separate tabs of the specified browser.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "urls": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "List of URLs to open in tabs (e.g. ['https://facebook.com', 'https://twitter.com', 'https://instagram.com'])."
                            },
                            "browser": {"type": "string", "description": "Target browser (e.g. 'edge', 'chrome', 'firefox')."}
                        },
                        "required": ["urls"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_page_snapshot",
                    "description": "Extract text-first DOM and accessibility tree of the current web page.",
                    "parameters": {
                        "type": "object",
                        "properties": {"selector": {"type": "string", "description": "Optional root selector."}},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "click",
                    "description": "Click a web element on the current browser page by CSS selector or text.",
                    "parameters": {
                        "type": "object",
                        "properties": {"selector": {"type": "string", "description": "Target CSS selector or accessibility text."}},
                        "required": ["selector"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "fill",
                    "description": "Fill a form input field on the current web page.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "selector": {"type": "string", "description": "CSS selector for input field."},
                            "text": {"type": "string", "description": "Text to fill into field."}
                        },
                        "required": ["selector", "text"]
                    }
                }
            },

            # Vision Fallback
            {
                "type": "function",
                "function": {
                    "name": "screenshot",
                    "description": "Capture screen pixel image strictly when accessibility trees are unexposed.",
                    "parameters": {
                        "type": "object",
                        "properties": {"region": {"type": "string", "description": "Optional bounding box."}},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "click_at",
                    "description": "Click screen coordinate fallback (X, Y).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "x": {"type": "integer", "description": "X coordinate."},
                            "y": {"type": "integer", "description": "Y coordinate."}
                        },
                        "required": ["x", "y"]
                    }
                }
            },

            # System & Hardware Tools
            {
                "type": "function",
                "function": {
                    "name": "get_system_metrics",
                    "description": "Get host CPU, RAM, Disk, and Battery hardware metrics.",
                    "parameters": {
                        "type": "object",
                        "properties": {"metric": {"type": "string", "description": "Optional metric filter (e.g. 'cpu', 'ram')."}},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_timer",
                    "description": "Set a background countdown timer with an audio/visual notification.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "duration_seconds": {"type": "integer", "description": "Duration in seconds."},
                            "message": {"type": "string", "description": "Reminder text."}
                        },
                        "required": ["duration_seconds"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_clipboard",
                    "description": "Read text from the OS system clipboard.",
                    "parameters": {
                        "type": "object",
                        "properties": {"filter": {"type": "string", "description": "Optional format."}},
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "set_clipboard",
                    "description": "Copy text to system clipboard.",
                    "parameters": {
                        "type": "object",
                        "properties": {"text": {"type": "string", "description": "Text to copy."}},
                        "required": ["text"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read content from a text file on disk.",
                    "parameters": {
                        "type": "object",
                        "properties": {"path": {"type": "string", "description": "Absolute or relative file path."}},
                        "required": ["path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "write_file",
                    "description": "Write text content to a local file.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "File path."},
                            "content": {"type": "string", "description": "Text to write."}
                        },
                        "required": ["path", "content"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_folder",
                    "description": "Create a new folder or nested directory path on the local filesystem (e.g. path='project/sem 4/project_4' or path='C:/sem 4/Project/project_4'). NEVER open File Explorer to create folders; ALWAYS use this tool directly.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "Folder or directory path to create."}
                        },
                        "required": ["path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_directory",
                    "description": "List all files and subfolders within a directory path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "Directory path to inspect (defaults to current directory)."}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "control_media_volume",
                    "description": "Control host OS master volume (up, down, mute, unmute, set_pct).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "action": {"type": "string", "enum": ["up", "down", "mute", "unmute", "set_pct"]},
                            "level": {"type": "integer", "description": "Percentage 0-100."}
                        },
                        "required": ["action"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "control_screen_brightness",
                    "description": "Control display brightness.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "action": {"type": "string", "enum": ["set_pct", "increase", "decrease"]},
                            "level": {"type": "integer", "description": "Percentage 0-100."}
                        },
                        "required": ["action"]
                    }
                }
            },
        ]


# Singleton instance
tool_registry = ToolRegistry()
