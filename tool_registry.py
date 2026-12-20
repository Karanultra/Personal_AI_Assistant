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
    file_search_engine,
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
            "interact_with_file_dialog": lambda args: windows_ui_tools.interact_with_file_dialog(args.get("file_path", ""), args.get("action", "open")),
            "send_whatsapp_message": lambda args: windows_ui_tools.send_whatsapp_message(args.get("contact", args.get("recipient", "")), args.get("message", args.get("text", ""))),
            "delete_whatsapp_message": lambda args: windows_ui_tools.delete_whatsapp_message(args.get("contact", args.get("recipient", "")), args.get("message_text", args.get("message"))),
            "call_whatsapp": lambda args: windows_ui_tools.call_whatsapp(args.get("contact", args.get("recipient", "")), args.get("call_type", args.get("type", "video"))),
            "send_whatsapp_file": lambda args: windows_ui_tools.send_whatsapp_file(args.get("contact", args.get("recipient", "")), args.get("file_path", args.get("path", "")), args.get("caption")),
            "send_whatsapp_voice_note": lambda args: windows_ui_tools.send_whatsapp_voice_note(args.get("contact", args.get("recipient", "")), int(args.get("duration_seconds", args.get("duration", 5)))),
            "open_whatsapp_chat": lambda args: windows_ui_tools.open_whatsapp_chat(args.get("contact", args.get("recipient", ""))),
            "scroll_whatsapp_chat": lambda args: windows_ui_tools.scroll_whatsapp_chat(args.get("direction", "up"), int(args.get("amount", 5))),
            "open_whatsapp_settings": lambda args: windows_ui_tools.open_whatsapp_settings(),
            "get_element_state": lambda args: windows_ui_tools.get_element_state(args.get("id", args.get("name", "")), args.get("app_name")),

            # 3. Web Interaction Category (Plan Section 5)
            "navigate": lambda args: web_playwright_tools.navigate(
                args.get("url", ""),
                args.get("browser", "chrome"),
                args.get("use_existing_session", True)
            ),
            "open_browser_tab": lambda args: windows_ui_tools.open_browser_tab(args.get("url", ""), args.get("browser")),
            "open_browser_tabs": lambda args: windows_ui_tools.open_browser_tabs(args.get("urls", []), args.get("browser")),
            "get_page_snapshot": lambda args: web_playwright_tools.get_page_snapshot(args.get("max_elements", 50)),
            "click": lambda args: web_playwright_tools.click(args.get("selector", "")),
            "fill": lambda args: web_playwright_tools.fill(args.get("selector", ""), args.get("text", "")),
            "upload_file": lambda args: web_playwright_tools.upload_file(args.get("selector", "input[type='file']"), args.get("file_path", "")),
            "press_key": lambda args: web_playwright_tools.press_key(args.get("key", "Enter")),
            "type_and_send_in_web_chat": lambda args: web_playwright_tools.type_and_send_in_web_chat(args.get("prompt", ""), args.get("press_enter", True)),
            "get_page_text": lambda args: web_playwright_tools.get_page_text(args.get("selector", "body"), args.get("max_length", 5000)),
            "read_web_chat_response": lambda args: web_playwright_tools.read_web_chat_response(args.get("wait_seconds", 15), args.get("max_length", 4000)),
            "scroll_web_page": lambda args: web_playwright_tools.scroll_web_page(args.get("direction", "down"), args.get("amount", 3)),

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

            # 6. File Search Category (Universal Multi-Drive Search)
            "find_file": lambda args: file_search_engine.find_file_fuzzy(
                args.get("name", ""),
                args.get("drives"),
                args.get("max_results", 10),
                args.get("search_priority_only", False)
            ),
            "find_file_by_pattern": lambda args: file_search_engine.find_file_by_pattern(
                args.get("pattern", ""),
                args.get("start_path"),
                args.get("max_results", 20),
                args.get("use_regex", False)
            ),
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
            return ToolResult(tool_name, False, f"🛑 [BLOCKED BY GUARDRAIL] {auth_msg}", {"tier": tier.value})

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
            {
                "type": "function",
                "function": {
                    "name": "interact_with_file_dialog",
                    "description": "Automate Windows native file picker dialogs (Open/Save As) for file selection and attachment. Use after clicking 'Browse', 'Attach', or 'Upload' buttons.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Full path to file to select (for Open) or filename for Save As."},
                            "action": {"type": "string", "enum": ["open", "save"], "description": "Dialog action: 'open' (default) or 'save'."}
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_whatsapp_message",
                    "description": "Send a NEW chat message to a contact on WhatsApp. Strictly DO NOT call this tool if the user is asking to delete, remove, or unsend a message.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact or person name to send message to (e.g. 'Ashraf Ahmed')."},
                            "message": {"type": "string", "description": "The exact new message text to send (e.g. 'hi')."}
                        },
                        "required": ["contact", "message"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_whatsapp_message",
                    "description": "Delete, unsend, or remove a message in a WhatsApp chat (e.g. 'delete hi sent to Ashraf', 'remove message on whatsapp', 'delete the message').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact or person name whose chat contains the message to delete (e.g. 'Ashraf Ahmed')."},
                            "message_text": {"type": "string", "description": "Optional text of the message to delete (e.g. 'hi')."}
                        },
                        "required": ["contact"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "call_whatsapp",
                    "description": "Make a video call or voice/audio call to any contact on WhatsApp Desktop (e.g. 'make a video call to Ashraf on WhatsApp', 'call Karan on WhatsApp').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact or person name to call (e.g. 'Ashraf')."},
                            "call_type": {"type": "string", "enum": ["video", "voice"], "description": "Type of call: 'video' or 'voice'."}
                        },
                        "required": ["contact"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_whatsapp_file",
                    "description": "Send a document, PDF, photo, image, video, or file to a contact on WhatsApp Desktop (e.g. 'send project.pdf to Ashraf on WhatsApp', 'send screenshot to Karan').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact name on WhatsApp."},
                            "file_path": {"type": "string", "description": "Local path of the file/document/image to send."},
                            "caption": {"type": "string", "description": "Optional text caption to accompany the file."}
                        },
                        "required": ["contact", "file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "send_whatsapp_voice_note",
                    "description": "Record and send an audio message / voice note to a contact on WhatsApp Desktop (e.g. 'send voice note to Ashraf', 'send audio message to Karan').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact name on WhatsApp."},
                            "duration_seconds": {"type": "integer", "description": "Length of audio recording in seconds (default: 5)."}
                        },
                        "required": ["contact"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_whatsapp_chat",
                    "description": "Open conversation with a contact on WhatsApp Desktop (e.g. 'open Ashraf chat on WhatsApp', 'go to Ashraf chat').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "contact": {"type": "string", "description": "Contact or person name whose chat to open (e.g. 'Ashraf')."}
                        },
                        "required": ["contact"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "scroll_whatsapp_chat",
                    "description": "Scroll up or down through messages in the currently open WhatsApp chat (e.g. 'scroll up on WhatsApp', 'scroll down').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "direction": {"type": "string", "enum": ["up", "down"], "description": "Direction to scroll: 'up' or 'down'."},
                            "amount": {"type": "integer", "description": "Number of scroll steps (default: 5)."}
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "open_whatsapp_settings",
                    "description": "Open WhatsApp settings page or options (e.g. 'open WhatsApp settings').",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            },

            # Web Interaction (Playwright)
            {
                "type": "function",
                "function": {
                    "name": "navigate",
                    "description": "Navigate browser to a URL with persistent session support (preserves Google Classroom, ChatGPT logins). Use 'use_existing_session=True' to leverage existing user authentication.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {"type": "string", "description": "Target web URL."},
                            "browser": {"type": "string", "description": "Browser to use (chrome, edge, firefox). Default: chrome."},
                            "use_existing_session": {"type": "boolean", "description": "Use persistent profile with saved logins (default: True)."}
                        },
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
            {
                "type": "function",
                "function": {
                    "name": "upload_file",
                    "description": "Upload a file to a web form or Google Classroom assignment submission input.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "selector": {"type": "string", "description": "Target file input selector (defaults to 'input[type=file]')."},
                            "file_path": {"type": "string", "description": "Full path to file on disk to upload."}
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "press_key",
                    "description": "Send a keyboard key press to the active browser page (e.g. 'Enter', 'Escape', 'Tab', 'ArrowDown').",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "key": {"type": "string", "description": "Key name (e.g. 'Enter', 'Tab', 'Escape')."}
                        },
                        "required": ["key"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "type_and_send_in_web_chat",
                    "description": "Type a prompt into any web-based AI chatbot (ChatGPT, Gemini, Claude, Copilot, Perplexity, etc.) and press Enter to send it. Use AFTER navigating to the AI chatbot page. This auto-detects the correct input field for all major AI chatbots.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "prompt": {"type": "string", "description": "The prompt text to type and send to the AI chatbot."},
                            "press_enter": {"type": "boolean", "description": "Whether to press Enter after typing (default: True)."}
                        },
                        "required": ["prompt"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_page_text",
                    "description": "Read ALL visible text content from the current web page. Use this to read what any web application is showing: AI chatbot responses, articles, emails, search results, social media posts, dashboards, news, etc. Can target a specific section with a CSS selector.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "selector": {"type": "string", "description": "CSS selector to read text from (default: 'body' for entire page). Example: 'article', 'main', 'div.content'."},
                            "max_length": {"type": "integer", "description": "Maximum characters to return (default: 5000)."}
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_web_chat_response",
                    "description": "Wait for an AI chatbot (ChatGPT, Gemini, Claude, Copilot, Perplexity) to finish generating its response, then read and return the full response text. ALWAYS call this AFTER type_and_send_in_web_chat() to read what the AI replied. Supports ChatGPT, Gemini, Claude, Copilot, Perplexity.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "wait_seconds": {"type": "integer", "description": "Maximum seconds to wait for response generation (default: 15)."},
                            "max_length": {"type": "integer", "description": "Maximum characters to return (default: 4000)."}
                        },
                        "required": []
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "scroll_web_page",
                    "description": "Scroll the current web page up or down to see more content, read longer articles, or load more items.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "direction": {"type": "string", "enum": ["up", "down"], "description": "Scroll direction: 'up' or 'down'."},
                            "amount": {"type": "integer", "description": "Number of page scrolls (default: 3)."}
                        },
                        "required": []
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

            # Universal File Search Tools
            {
                "type": "function",
                "function": {
                    "name": "find_file",
                    "description": "Find files anywhere on Windows drives using fuzzy name matching. Use this when the user mentions an assignment, document, file, picture, or video without providing an exact path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "description": "Filename or fuzzy name to search for (e.g. 'assignment.pdf', 'math_notes', 'resume')."},
                            "drives": {"type": "array", "items": {"type": "string"}, "description": "Optional list of drives to search (e.g. ['C:\\', 'D:\\']). Defaults to all available drives."},
                            "max_results": {"type": "integer", "description": "Maximum results to return (default 10)."},
                            "search_priority_only": {"type": "boolean", "description": "If True, searches only user folders (Desktop, Documents, Downloads) for speed."}
                        },
                        "required": ["name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "find_file_by_pattern",
                    "description": "Find files matching a glob wildcard pattern (e.g. '*.pdf', 'assignment*.*') or regex pattern.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "pattern": {"type": "string", "description": "Glob wildcard pattern (e.g. '*.docx', 'hw3*.py') or regex."},
                            "start_path": {"type": "string", "description": "Optional directory to start search from. Defaults to user home/priority directories."},
                            "max_results": {"type": "integer", "description": "Maximum results to return (default 20)."},
                            "use_regex": {"type": "boolean", "description": "Set to True if pattern is a regular expression."}
                        },
                        "required": ["pattern"]
                    }
                }
            },
        ]


# Singleton instance
tool_registry = ToolRegistry()
