"""
Intelligence Agent Engine for Personal AI Assistant.
Orchestrates:
1. Fast-Path Offline Matching ($0.00 cost, <1ms)
2. Skill Library Cache Replay (SQLite assistant.db)
3. Cheap LLM Function Calling (Groq Llama 3.3 70B / Gemini 2.5 Flash / GPT-4o-mini / Ollama)
4. Standardized Tool Registry with 3-Tier Guardrail Enforcement
per Section 1, 3, 4, 5, 6, 7 of personal-ai-assistant-final-plan.md.
"""

from dataclasses import dataclass, field
import datetime
import json
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple

from config import config
from guardrails import guardrail_manager
from memory import assistant_memory
from tool_registry import ToolResult, tool_registry
from tools import app_lifecycle_tools, windows_ui_tools, web_playwright_tools, system_tools

# Import Universal Computer Use Agent for complex desktop automation
try:
    from computer_use_agent import universal_agent
    COMPUTER_USE_AVAILABLE = True
except ImportError:
    universal_agent = None
    COMPUTER_USE_AVAILABLE = False

# Safe Gemini SDK import
try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

# Safe OpenAI SDK import (used for OpenAI, Groq, and Ollama)
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


@dataclass
class AgentResponse:
    """Standardized response from the agent engine."""
    response_text: str
    spoken_text: str
    tool_calls: List[ToolResult] = field(default_factory=list)
    provider_used: str = "offline"
    is_offline_fallback: bool = False
    is_skill_replay: bool = False


class OfflinePatternEngine:
    """Lightweight voice lifecycle and date/time helper."""

    WAKE_PATTERNS = [
        r"^(?:hello|hi|hey|ok|okay)?[\s,!\.\-]*(?:alexa|agent)[\s,!\.\-]*(?:how\s+are\s+you|are\s+you\s+there|what\s+can\s+you\s+do)?[\s,!\.\-]*$",
        r"^(?:hello|hi|hey)[\s,!\.\-]*(?:alexa|agent)[\s,!\.\-]*$",
        r"^(?:alexa|agent)[\s,!\.\-]*$",
    ]

    STOP_PATTERNS = [
        r"^(?:stop|bye|goodbye|exit|cancel|sleep|shut\s*down)[\s,!\.\-]*(?:alexa|agent|listening|voice)?[\s,!\.\-]*$",
        r"^(?:alexa|agent)[\s,!\.\-]*(?:stop|bye|goodbye|sleep|exit|cancel)[\s,!\.\-]*$",
        r"^stop[\s,!\.\-]*listening[\s,!\.\-]*$",
    ]

    def evaluate_lifecycle(self, user_input: str) -> Optional[AgentResponse]:
        """Handles immediate stop listening or wake-word acknowledgments."""
        clean_text = user_input.strip()
        for pat in self.STOP_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE):
                return AgentResponse(
                    response_text="🛑 **Stopped continuous listening.**\n\nSay *\"Hello Alexa\"* or *\"Hi Alexa\"* whenever you need me!",
                    spoken_text="Stopped listening. Say Hello Alexa whenever you need me.",
                    provider_used="system",
                    is_offline_fallback=True
                )
        for pat in self.WAKE_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE):
                return AgentResponse(
                    response_text="🎙️ **I am listening.** How can I help you?",
                    spoken_text="Yes, I am listening. How can I help you?",
                    provider_used="system",
                    is_offline_fallback=True
                )
        return None

    VOLUME_PATTERNS = [
        (r"^(?:set|change|put|increase|decrease|turn|adjust)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+to\s+(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>max|maximum|full|100%?)$", "set_max"),
        (r"^(?:volume|sound)\s+(?:to\s+)?(?P<val>max|maximum|full)$", "set_max"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)\s+(?:to\s+)?(?P<val>min|minimum|zero|0%?)$", "set_min"),
        (r"^(?:volume|sound)\s+(?:to\s+)?(?P<val>min|minimum|zero)$", "set_min"),
        (r"^(?:increase|raise|turn\s+up|boost|up)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "increase"),
        (r"^(?:volume|sound|audio)\s+(?:up|raise|boost)$", "increase"),
        (r"^(?:decrease|lower|turn\s+down|reduce|down)\s+(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "decrease"),
        (r"^(?:volume|sound|audio)\s+(?:down|lower|reduce)$", "decrease"),
        (r"^(?:mute|silence)\s*(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)?$", "mute"),
        (r"^(?:unmute)\s*(?:the\s+)?(?:system\s+)?(?:volume|sound|audio)?$", "unmute"),
    ]

    BRIGHTNESS_PATTERNS = [
        (r"^(?:set|change|put|increase|decrease|turn|adjust)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+to\s+(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:brightness|screen\s+brightness|display\s+brightness)\s+(?:to\s+)?(?P<val>\d+)\s*%?$", "set_pct"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+(?:to\s+)?(?P<val>max|maximum|full|100%?)$", "set_max"),
        (r"^(?:set|change|put|turn)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness\s+(?:to\s+)?(?P<val>min|minimum|zero|0%?|lowest)$", "set_min"),
        (r"^(?:increase|raise|turn\s+up|boost|up)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "increase"),
        (r"^(?:decrease|lower|turn\s+down|reduce|down|dim)\s+(?:the\s+)?(?:screen\s+|display\s+)?brightness(?:\s+(?:by\s+)?(?P<val>\d+)\s*%?)?$", "decrease"),
    ]

    SYSTEM_STAT_PATTERNS = [
        r"(?:check|show|get|display|what is|tell me)\s+(?:my\s+)?(?:system\s+)?(?:metrics|stats|status|performance|info|specs|hardware|cpu|ram|memory|disk|battery|usage|use|uses)\b",
        r"\b(?:cpu|ram|memory|disk|battery)\s+(?:usage|uses|use|percent|status|metrics|stats|info|load)\b",
    ]

    TIMER_PATTERNS = [
        r"^(?:set|start)\s+(?:a\s+)?(?:timer|countdown|reminder|alarm)\s+(?:for\s+)?(?P<num>\d+)\s*(?P<unit>seconds?|secs?|minutes?|mins?|hours?|hrs?)(?:\s*(?:to|that|for|about)\s*(?P<msg>.+))?$",
        r"^remind\s+me\s+in\s+(?P<num>\d+)\s*(?P<unit>seconds?|secs?|minutes?|mins?|hours?|hrs?)(?:\s*(?:to|that)\s*(?P<msg>.+))?$",
    ]

    def evaluate(self, user_input: str) -> Optional[AgentResponse]:
        clean_text = user_input.strip()
        stripped = re.sub(r"^(?:hello|hi|hey|ok|okay)?\s*(?:alexa|agent)[,!\s]+", "", clean_text, flags=re.I).strip()
        lower_text = (stripped or clean_text).lower()

        # 1. Real-Time Date & Time Queries
        if any(re.search(pat, lower_text) for pat in [
            r"\b(?:what\s+is\s+the\s+time|what\s+time\s+is\s+it|tell\s+me\s+the\s+time|current\s+time)\b",
            r"\b(?:what\s+is\s+today's\s+date|what\s+is\s+the\s+date|what\s+date\s+is\s+today|today's\s+date|current\s+date)\b"
        ]):
            now = datetime.datetime.now()
            time_str = now.strftime("%I:%M %p")
            date_str = now.strftime("%A, %B %d, %Y")
            msg = f"🕒 The current time is **{time_str}** on **{date_str}**."
            spoken = f"The time is {time_str} on {now.strftime('%A, %B %d')}."
            return AgentResponse(response_text=msg, spoken_text=spoken, provider_used="offline_rules", is_offline_fallback=True)

        # 2. Scrolling Controls
        if lower_text in {"scroll down", "page down", "scroll downward", "go down"}:
            res = tool_registry.execute_tool("send_keys", {"keys": "pagedown"})
            return AgentResponse(response_text="⬇️ Scrolled down.", spoken_text="Scrolled down.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)
        if lower_text in {"scroll up", "page up", "scroll upward", "go up"}:
            res = tool_registry.execute_tool("send_keys", {"keys": "pageup"})
            return AgentResponse(response_text="⬆️ Scrolled up.", spoken_text="Scrolled up.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

        # 3. Media Volume Controls
        for pat, action in self.VOLUME_PATTERNS:
            m = re.match(pat, lower_text)
            if m:
                val = m.groupdict().get("val") if m.groupdict() else None
                step = int(val) if val and val.isdigit() and action in {"increase", "decrease"} else None
                level = int(val) if val and val.isdigit() and action == "set_pct" else None
                res = tool_registry.execute_tool("control_media_volume", {"action": action, "level": level, "step": step})
                return AgentResponse(response_text=res.output, spoken_text=res.output, tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

        # 4. Display Brightness Controls
        for pat, action in self.BRIGHTNESS_PATTERNS:
            m = re.match(pat, lower_text)
            if m:
                val = m.groupdict().get("val") if m.groupdict() else None
                step = int(val) if val and val.isdigit() and action in {"increase", "decrease"} else None
                level = int(val) if val and val.isdigit() and action == "set_pct" else None
                res = tool_registry.execute_tool("control_screen_brightness", {"action": action, "level": level, "step": step})
                return AgentResponse(response_text=res.output, spoken_text=res.output, tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

        # 5. System Metrics
        for pat in self.SYSTEM_STAT_PATTERNS:
            if re.search(pat, lower_text):
                res = tool_registry.execute_tool("get_system_metrics", {})
                return AgentResponse(response_text=f"### System Metrics\n\n{res.output}", spoken_text="Here is your system status.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

        # 6. Timer / Reminder
        for pat in self.TIMER_PATTERNS:
            match = re.match(pat, lower_text)
            if match:
                num = int(match.group("num"))
                unit = match.group("unit").lower()
                msg = match.groupdict().get("msg") or "Timer finished!"
                multiplier = 60 if "min" in unit else (3600 if "hour" in unit or "hr" in unit else 1)
                duration_seconds = num * multiplier
                res = tool_registry.execute_tool("set_timer", {"duration_seconds": duration_seconds, "message": msg})
                return AgentResponse(response_text=f"⏰ **Timer Set**: {res.output}", spoken_text=f"Timer set for {num} {unit}.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

        return None


class AgentEngine:
    """
    Planning Orchestrator for Personal AI Assistant per personal-ai-assistant-final-plan.md.
    Hierarchy:
    1. Skill Library Cache Check in SQLite (0 tokens, $0.00)
    2. Planning Orchestrator LLM (Groq / Gemini / OpenAI / Ollama) with Live UI Perception
    3. Tool Execution & Dynamic Skill Caching
    """

    SYSTEM_INSTRUCTION = (
        "You are an autonomous Personal AI Assistant controlling Windows applications and the web. "
        "Observe the provided live UI Automation (UIA) tree or DOM snapshot. "
        "Select and execute the appropriate tools concisely. "
        "Confirm executed actions clearly."
    )

    def __init__(self):
        self.offline_engine = OfflinePatternEngine()

    def clear_history(self):
        """Clear conversation history / reset state. Called when user clears chat."""
        # Reset any cached state if needed
        pass

    def _should_use_computer_use_agent(self, user_input: str) -> bool:
        """
        Determine if the query should be routed to the Universal Computer Use Agent
        instead of the standard LLM tool-calling flow.

        Computer Use Agent handles:
        - Calculator operations with verification
        - Notepad file save operations with disk verification
        - Cross-application workflows requiring precise UI automation
        - Tasks explicitly mentioning specific apps like Calculator, Notepad, Paint
        """
        lower_input = user_input.lower()

        # Calculator tasks (with or without verification)
        if any(keyword in lower_input for keyword in ["calculate", "calculator", "compute", "solve"]):
            return True

        # Notepad file operations (save as, type and save)
        if "notepad" in lower_input:
            if any(op in lower_input for op in ["save as", "save it as", "type", "write", "create"]):
                return True

        # Explicit app mentions that need precise UI control
        if any(app in lower_input for app in ["paint", "mspaint", "registry editor", "regedit"]):
            return True

        # Cross-application workflows (find + open + action)
        if "and" in lower_input:
            has_file_search = any(term in lower_input for term in ["find", "locate", "search for"])
            has_app_action = any(term in lower_input for term in ["open", "submit", "send", "upload"])
            if has_file_search and has_app_action:
                return True

        return False

    def process_query(self, user_input: str) -> AgentResponse:
        if not user_input or not user_input.strip():
            return AgentResponse("Please provide a prompt or speak a command.", "I am listening.")

        clean_input = user_input.strip()

        # 0. Voice lifecycle (Stop / Wake)
        lifecycle_res = self.offline_engine.evaluate_lifecycle(clean_input)
        if lifecycle_res:
            return lifecycle_res

        # 0.5. Check if this is a complex desktop automation task that should use Universal Computer Use Agent
        # Tasks involving: calculations with verification, multi-app workflows, notepad file operations
        if COMPUTER_USE_AVAILABLE and self._should_use_computer_use_agent(clean_input):
            try:
                report = universal_agent.process_query(clean_input)
                if report:
                    return AgentResponse(
                        response_text=report.message,
                        spoken_text=report.message.split('\n')[0][:200],
                        tool_calls=[],  # Computer use agent manages its own execution
                        provider_used="universal_computer_use_agent"
                    )
            except Exception as e:
                print(f"[AgentEngine] Computer use agent error: {e}")
                # Fall through to normal LLM processing

        # 1. SQLite Skill Cache Lookup (§4 Fallback Order: Step 1)
        cached_skill = assistant_memory.find_matching_skill(clean_input)
        if cached_skill:
            print(f"[Skill Library] Replaying cached skill for: '{clean_input}'")
            tool_results = []
            for step in cached_skill.get("action_sequence", []):
                fn = step.get("tool_name")
                args = step.get("arguments", {})
                res = tool_registry.execute_tool(fn, args)
                tool_results.append(res)
                if not res.success:
                    break

            summary = f"⚡ **Replayed from Skill Cache** ({len(tool_results)} actions executed):\n" + "\n".join([f"- {r.output}" for r in tool_results])
            return AgentResponse(
                response_text=summary,
                spoken_text="Executed cached skill sequence.",
                tool_calls=tool_results,
                provider_used="skill_library",
                is_skill_replay=True
            )

        # 2. Planning Orchestrator LLM with Function Calling (§4 Fallback Order: Step 2)
        provider = config.provider

        if provider == "groq":
            api_key = config.groq_api_key
            if api_key and OpenAI:
                return self._process_groq(clean_input, api_key)
            elif not api_key:
                return AgentResponse(
                    response_text="⚠️ **Groq API Key missing.** Please set your Groq key in **⚙️ Settings**.",
                    spoken_text="Groq API key is missing.",
                    provider_used="groq"
                )

        elif provider == "gemini":
            api_key = config.gemini_api_key
            if api_key and genai:
                return self._process_gemini(clean_input, api_key)
            elif not api_key:
                return AgentResponse(
                    response_text="⚠️ **Gemini API Key missing.** Please set your Gemini key in **⚙️ Settings**.",
                    spoken_text="Gemini API key is missing.",
                    provider_used="gemini"
                )

        elif provider == "openai":
            api_key = config.openai_api_key
            if api_key and OpenAI:
                return self._process_openai(clean_input, api_key, is_ollama=False)
            elif not api_key:
                return AgentResponse(
                    response_text="⚠️ **OpenAI API Key missing.** Please set your OpenAI key in **⚙️ Settings**.",
                    spoken_text="OpenAI API key is missing.",
                    provider_used="openai"
                )

        elif provider == "ollama":
            if OpenAI:
                return self._process_openai(clean_input, api_key="ollama", is_ollama=True)

        # 3. Offline rule fallback (only if no LLM provider is active)
        offline_res = self.offline_engine.evaluate(clean_input)
        if offline_res:
            return offline_res

        return self._offline_generic_response(clean_input)

    _groq_models_cache: List[str] = []
    _groq_cache_timestamp: float = 0.0

    def _get_available_groq_models(self, client: OpenAI) -> List[str]:
        """Fetch live available model IDs with 5-minute memory cache."""
        now = time.time()
        if self._groq_models_cache and (now - self._groq_cache_timestamp < 300):
            return self._groq_models_cache

        try:
            model_objs = client.models.list()
            available = [m.id for m in model_objs.data if m.id]
            
            # Keep ONLY true tool-calling chat models (exclude guard, audio, compound, safeguard)
            def _is_usable_chat_model(m_id: str) -> bool:
                m_low = m_id.lower()
                for bad in ["guard", "whisper", "embed", "tts", "orpheus", "safeguard", "compound", "allam"]:
                    if bad in m_low:
                        return False
                return True

            usable = [m for m in available if _is_usable_chat_model(m)]
            
            priorities = [
                "qwen/qwen3.8-27b",
                "openai/gpt-oss-20b",
                "qwen/qwen3.6-27b",
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant"
            ]
            ordered: List[str] = []
            for p in priorities:
                if p in usable and p not in ordered:
                    ordered.append(p)
            for m in usable:
                if m not in ordered:
                    ordered.append(m)

            res = ordered if ordered else ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "llama-3.1-8b-instant"]
            self._groq_models_cache = res
            self._groq_cache_timestamp = now
            print(f"[AgentEngine] Cached active Groq tool models: {res[:4]}")
            return res
        except Exception as e:
            print(f"[AgentEngine] Warning: Could not query /v1/models: {e}. Using fast fallbacks.")
            return ["qwen/qwen3.8-27b", "openai/gpt-oss-20b", "llama-3.1-8b-instant"]

    @staticmethod
    def _safe_parse_arguments(args_str: str) -> Dict[str, Any]:
        """Safely parse LLM function arguments preventing malformed JSON crashes."""
        if not args_str or not args_str.strip():
            return {}
        try:
            return json.loads(args_str)
        except Exception:
            try:
                cleaned = re.sub(r'{\s*""\s*}', '{}', args_str)
                cleaned = re.sub(r',\s*}', '}', cleaned)
                return json.loads(cleaned)
            except Exception:
                return {}

    def _process_groq(self, user_input: str, api_key: str) -> AgentResponse:
        """Call Groq API with ultra-fast multi-step execution and minimal token footprint."""
        base_url = config.groq_base_url
        client = OpenAI(base_url=base_url, api_key=api_key)

        available_models = self._get_available_groq_models(client)
        last_error = None

        for model_name in available_models:
            try:
                ui_snapshot = windows_ui_tools.get_ui_tree()
                context_str = ui_snapshot.get("tree_text", "")
                sanitized_context = guardrail_manager.sanitize_untrusted_content(context_str)

                system_prompt = (
                    f"{self.SYSTEM_INSTRUCTION}\n\n"
                    f"[LIVE ACTIVE WINDOW]: {ui_snapshot.get('window_title', 'Desktop')}\n"
                    f"[LIVE UI CONTEXT]:\n{sanitized_context}\n\n"
                    "Guidance for Desktop Automation & Multi-Step Tasks:\n"
                    "1. WhatsApp Ecosystem Control:\n"
                    "   - Extract the EXACT contact name requested by the user. Do NOT invent or append last names (e.g. if user says 'Ashraf', use contact='Ashraf').\n"
                    "   - Open Chat: when user says 'open <contact> chat on whatsapp' or 'go to <contact> chat': call `open_whatsapp_chat(contact='<contact>')`.\n"
                    "   - Scroll Chat: when user says 'scroll up' or 'scroll down' on WhatsApp: call `scroll_whatsapp_chat(direction='up'|'down', amount=5)`.\n"
                    "   - Open Settings: when user says 'open whatsapp settings': call `open_whatsapp_settings()`.\n"
                    "   - Video Call: when user says 'make a video call to <contact>' or 'video call <contact> on whatsapp': ALWAYS call `call_whatsapp(contact='<contact>', call_type='video')`.\n"
                    "   - Voice / Audio Call: when user says 'call <contact> on whatsapp' or 'make a voice call to <contact>': ALWAYS call `call_whatsapp(contact='<contact>', call_type='voice')`.\n"
                    "   - Send Document / Photo / File: when user asks to send a document, PDF, photo, or file on WhatsApp: call `send_whatsapp_file(contact='<contact>', file_path='<path>', caption='...')`.\n"
                    "   - Send Voice Note / Audio Message: when user asks to send a voice note or record audio: call `send_whatsapp_voice_note(contact='<contact>', duration_seconds=5)`.\n"
                    "   - Send Text Message: when user says 'send message <text> to <contact>' or 'say <text> to <contact>': call `send_whatsapp_message(contact='<contact>', message='<text>')`.\n"
                    "   - Delete / Unsend Message: when user asks to 'delete', 'remove', or 'unsend' a message: ALWAYS call `delete_whatsapp_message(contact='<contact>', message_text='<text>')`.\n"
                    "2. General Desktop Automation Across Any App (Notepad, Calculator, Discord, Explorer, etc.):\n"
                    "   - To open/focus apps: use `open_app(name)` or `focus_app(name)`.\n"
                    "   - To inspect & click controls: use `click_element(id_or_name)`, `right_click_element`, `double_click_element`.\n"
                    "   - To type or send hotkeys: use `type_text(id, text)` or `send_keys(keys='...')`.\n"
                    "3. Browser & Tabs:\n"
                    "   - To open specific browsers with tabs: use `open_browser_tabs(urls=[...], browser='edge')`.\n"
                    "   - To navigate or search: use `navigate(url='https://www.youtube.com/results?search_query=...')`.\n"
                    "   - For authenticated web apps (Google Classroom, ChatGPT): navigate with persistent session enabled (default behavior).\n"
                    "   - To upload files on web (assignments, forms): use `upload_file(file_path='/path/to/file.pdf')` after navigating to upload page.\n"
                    "4. File & Folder Management:\n"
                    "   - If user asks to create, make, or build a folder or directory (e.g. 'create a folder name project_4 inside sem 4 inside project'): ALWAYS call `create_folder(path='sem 4/project/project_4')` directly! NEVER open File Explorer or get UI trees to create directories.\n"
                    "   - If user asks where a folder is created or to list files: call `list_directory(path='...')`.\n"
                    "   - If user mentions finding, locating, or searching for a file WITHOUT providing exact path (e.g. 'find assignment.pdf', 'locate my resume', 'where is homework3.docx'): ALWAYS use `find_file(name='assignment.pdf')` to search across all drives.\n"
                    "   - If user wants to find multiple files by pattern (e.g. 'find all PDFs', 'locate all .docx files'): use `find_file_by_pattern(pattern='*.pdf')`.\n"
                    "5. Multi-Application Cross-Platform Workflows:\n"
                    "   - For complex tasks spanning multiple apps (e.g. 'find assignment.pdf and submit it to Google Classroom'):\n"
                    "     (1) First locate required resources: use `find_file()` for files, `open_app()` for applications\n"
                    "     (2) Switch between apps with `focus_app()` when needed\n"
                    "     (3) Use `navigate()` for web apps with persistent session (auto-login preserved)\n"
                    "     (4) For file uploads on web: use `upload_file(file_path='/full/path')` after finding the file\n"
                    "     (5) Verify each step result before proceeding to next\n"
                    "     (6) When goal is achieved, explicitly state 'Task Complete' in your response\n"
                    "6. AI Chatbot Interaction (ChatGPT, Gemini, Claude, Copilot, Perplexity):\n"
                    "   - When the user asks to 'say something to ChatGPT', 'ask Gemini about X', 'type in ChatGPT', 'send a prompt to Claude', etc.:\n"
                    "     (1) First navigate to the chatbot: `navigate(url='https://chatgpt.com')` or `navigate(url='https://gemini.google.com')` or `navigate(url='https://claude.ai')`\n"
                    "     (2) Use `type_and_send_in_web_chat(prompt='your question here')` to type and send the prompt\n"
                    "     (3) Use `read_web_chat_response(wait_seconds=15)` to wait for and READ the AI's response\n"
                    "     (4) Report the AI's response back to the user\n"
                    "   - For follow-up questions: just call `type_and_send_in_web_chat()` again with the new prompt, then `read_web_chat_response()` again\n"
                    "   - NEVER try to use `fill()` for AI chatbot inputs — they use contenteditable divs. ALWAYS use `type_and_send_in_web_chat()` instead.\n"
                    "   - This works for ALL AI chatbots: ChatGPT, Gemini, Claude, Copilot, Perplexity, DeepSeek, Mistral, etc.\n"
                    "7. Full Web Application Reading & Interaction:\n"
                    "   - To read ANY text on a web page (articles, emails, search results, social media, news, dashboards): use `get_page_text()`\n"
                    "   - To scroll web pages for more content: use `scroll_web_page(direction='down')` or `scroll_web_page(direction='up')`\n"
                    "   - To read a specific section: use `get_page_text(selector='article')` or `get_page_text(selector='main')`\n"
                    "   - You have COMPLETE ACCESS to any web application — you can navigate, click, type, read, scroll, upload files, and interact with any element.\n"
                    "8. If conversational query or feedback: answer directly and conversationally."
                )

                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ]
                tools_schema = tool_registry.get_openai_tools_schema()
                tool_results_list: List[ToolResult] = []
                executed_sequence: List[Dict[str, Any]] = []
                consecutive_failures = 0
                opened_apps = set()

                # Extended Multi-Step Autonomous Execution Loop (12 steps for complex cross-app workflows)
                for step_idx in range(12):
                    completion = client.chat.completions.create(
                        model=model_name,
                        messages=messages,
                        tools=tools_schema,
                        temperature=0.0
                    )

                    msg = completion.choices[0].message
                    if getattr(msg, "tool_calls", None):
                        assistant_msg = {
                            "role": "assistant",
                            "content": msg.content or ""
                        }
                        assistant_msg["tool_calls"] = [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments or "{}"
                                }
                            }
                            for tc in msg.tool_calls
                        ]
                        messages.append(assistant_msg)

                        step_failed = False
                        for tc in msg.tool_calls:
                            fn_name = tc.function.name
                            fn_args = self._safe_parse_arguments(tc.function.arguments or "{}")
                            print(f"[AgentEngine] Step {step_idx+1}: Executing '{fn_name}' with args: {fn_args}")
                            exec_res = tool_registry.execute_tool(fn_name, fn_args)
                            tool_results_list.append(exec_res)
                            executed_sequence.append({"tool_name": fn_name, "arguments": fn_args})

                            # Track opened applications
                            if fn_name == "open_app" and exec_res.success:
                                opened_apps.add(fn_args.get("name", ""))

                            # Track failures
                            if not exec_res.success:
                                step_failed = True

                            messages.append({
                                "role": "tool",
                                "tool_call_id": tc.id,
                                "name": fn_name,
                                "content": json.dumps(exec_res.to_dict())
                            })

                        # Update consecutive failure counter
                        if step_failed:
                            consecutive_failures += 1
                        else:
                            consecutive_failures = 0

                        # Failure recovery: if 2 consecutive failures, prompt for alternative strategy
                        if consecutive_failures >= 2:
                            messages.append({
                                "role": "user",
                                "content": "[FAILURE RECOVERY]: Previous approach failed twice. Diagnose root cause and try a fundamentally different strategy or report inability to proceed."
                            })
                            consecutive_failures = 0  # Reset after recovery prompt

                        # Dynamic replanning prompt with goal-state verification
                        time.sleep(0.3 if fn_name == "open_app" else 0.15)
                        fresh_snapshot = windows_ui_tools.get_ui_tree()
                        active_window = fresh_snapshot.get('window_title', 'Unknown')

                        messages.append({
                            "role": "user",
                            "content": (
                                f"[STEP {step_idx+1} STATUS]: Active window is '{active_window}'. "
                                f"Verify goal progress. If goal is achieved, explicitly state 'Task Complete' in your response. "
                                f"If blocked or error persists, replan with alternative approach. Otherwise continue with next action."
                            )
                        })

                    else:
                        # LLM returned text response instead of tool calls
                        resp_text = msg.content or (tool_results_list[-1].output if tool_results_list else "Task completed.")

                        # Check if LLM explicitly signaled completion
                        completion_phrases = ["task complete", "goal achieved", "successfully finished", "done", "completed successfully"]
                        if any(phrase in resp_text.lower() for phrase in completion_phrases):
                            # Save multi-step skill to memory
                            if len(executed_sequence) > 1 and any(r.success for r in tool_results_list):
                                assistant_memory.save_skill(
                                    app_name=ui_snapshot.get("window_title", "generic"),
                                    intent_pattern=user_input,
                                    action_sequence=executed_sequence,
                                    description=f"Multi-step workflow: {user_input}"
                                )
                            return AgentResponse(
                                response_text=resp_text,
                                spoken_text=resp_text.split("\n")[0][:200],
                                tool_calls=tool_results_list,
                                provider_used=f"groq ({model_name})"
                            )

                        # If no tools and no completion signal, treat as end
                        if len(executed_sequence) > 1:
                            assistant_memory.save_skill(
                                app_name=ui_snapshot.get("window_title", "generic"),
                                intent_pattern=user_input,
                                action_sequence=executed_sequence,
                                description=f"Skill for: {user_input}"
                            )
                        return AgentResponse(
                            response_text=resp_text,
                            spoken_text=resp_text.split("\n")[0][:200],
                            tool_calls=tool_results_list,
                            provider_used=f"groq ({model_name})"
                        )

                # Reached step limit without completion signal
                final_text = "\n\n".join([r.output for r in tool_results_list]) if tool_results_list else "Multi-step execution completed."
                return AgentResponse(
                    response_text=final_text,
                    spoken_text="Multi-step task completed.",
                    tool_calls=tool_results_list,
                    provider_used=f"groq ({model_name})"
                )

            except Exception as e:
                err_str = str(e)
                last_error = err_str
                if any(x in err_str for x in ["model_not_found", "does not exist", "404", "terms_required", "decommissioned", "tool_use_failed", "429", "rate_limit", "tokens per minute"]):
                    print(f"[AgentEngine] Groq model '{model_name}' skipped ({err_str[:60]}...), instantly switching to next available model...")
                    continue
                else:
                    print(f"[AgentEngine] Groq model '{model_name}' error: {err_str}")
                    break

        print(f"[AgentEngine] Groq API final failure: {last_error}")
        return AgentResponse(
            response_text=f"⚠️ **[Groq Error]**: {last_error}\n\n*Please verify your API key or connection in **⚙️ Settings**.*",
            spoken_text="Groq API error encountered.",
            provider_used="groq",
            is_offline_fallback=False
        )

    def _process_gemini(self, user_input: str, api_key: str) -> AgentResponse:
        """Call Gemini 2.5 Flash API with tool declarations and live UI context."""
        try:
            client = genai.Client(api_key=api_key)
            model_name = config.get("gemini_model", "gemini-2.5-flash")
            openai_tools = tool_registry.get_openai_tools_schema()
            gemini_declarations = []

            for t in openai_tools:
                fn = t["function"]
                gemini_declarations.append(
                    types.FunctionDeclaration(
                        name=fn["name"],
                        description=fn["description"],
                        parameters=fn.get("parameters")
                    )
                )

            ui_snapshot = windows_ui_tools.get_ui_tree()
            context_str = ui_snapshot.get("tree_text", "")
            sanitized_context = guardrail_manager.sanitize_untrusted_content(context_str)

            live_instruction = f"{self.SYSTEM_INSTRUCTION}\n\n[LIVE UI PERCEPTION CONTEXT]:\n{sanitized_context}"
            tools_config = [types.Tool(function_declarations=gemini_declarations)]
            gen_config = types.GenerateContentConfig(
                system_instruction=live_instruction,
                tools=tools_config,
                temperature=0.2
            )

            tool_results_list: List[ToolResult] = []
            executed_sequence: List[Dict[str, Any]] = []
            contents: List[Any] = [user_input]

            for _ in range(3):
                response = client.models.generate_content(model=model_name, contents=contents, config=gen_config)
                if response.function_calls:
                    function_call_parts = []
                    for call in response.function_calls:
                        fn_name = call.name
                        fn_args = dict(call.args) if call.args else {}
                        exec_result = tool_registry.execute_tool(fn_name, fn_args)
                        tool_results_list.append(exec_result)
                        executed_sequence.append({"tool_name": fn_name, "arguments": fn_args})
                        function_call_parts.append(
                            types.Part.from_function_response(name=fn_name, response={"result": exec_result.to_dict()})
                        )
                    contents.append(response.candidates[0].content)
                    contents.append(types.Content(parts=function_call_parts, role="tool"))
                else:
                    resp_text = response.text or "Done."
                    if len(executed_sequence) > 1 and all(r.success for r in tool_results_list):
                        assistant_memory.save_skill(
                            app_name=ui_snapshot.get("window_title", "generic"),
                            intent_pattern=user_input,
                            action_sequence=executed_sequence,
                            description=f"Generated skill for: {user_input}"
                        )

                    return AgentResponse(
                        response_text=resp_text,
                        spoken_text=resp_text.split("\n")[0],
                        tool_calls=tool_results_list,
                        provider_used="gemini"
                    )

            final_text = "\n\n".join([r.output for r in tool_results_list]) if tool_results_list else "Task completed."
            return AgentResponse(response_text=final_text, spoken_text="Task completed.", tool_calls=tool_results_list, provider_used="gemini")

        except Exception as e:
            err_str = str(e)
            print(f"[AgentEngine] Gemini API error: {err_str}")
            return AgentResponse(
                response_text=f"⚠️ **[Gemini Error]**: {err_str}\n\n*Please verify your API key in **⚙️ Settings**.*",
                spoken_text="Gemini API error encountered.",
                provider_used="gemini",
                is_offline_fallback=False
            )

    def _process_openai(self, user_input: str, api_key: str, is_ollama: bool = False) -> AgentResponse:
        """Call OpenAI or local Ollama with function calling."""
        try:
            base_url = config.ollama_base_url if is_ollama else None
            model_name = config.get("ollama_model", "llama3.2") if is_ollama else config.get("openai_model", "gpt-4o-mini")
            client = OpenAI(base_url=base_url, api_key=api_key)

            ui_snapshot = windows_ui_tools.get_ui_tree()
            context_str = ui_snapshot.get("tree_text", "")
            sanitized_context = guardrail_manager.sanitize_untrusted_content(context_str)

            messages = [
                {"role": "system", "content": f"{self.SYSTEM_INSTRUCTION}\n\n[LIVE UI PERCEPTION CONTEXT]:\n{sanitized_context}"},
                {"role": "user", "content": user_input}
            ]
            tools_schema = tool_registry.get_openai_tools_schema()
            tool_results_list: List[ToolResult] = []
            executed_sequence: List[Dict[str, Any]] = []

            for _ in range(3):
                completion = client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    tools=tools_schema,
                    temperature=0.2
                )
                msg = completion.choices[0].message
                if msg.tool_calls:
                    assistant_msg = {
                        "role": "assistant",
                        "content": msg.content or ""
                    }
                    assistant_msg["tool_calls"] = [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in msg.tool_calls
                    ]
                    messages.append(assistant_msg)

                    for tc in msg.tool_calls:
                        fn_name = tc.function.name
                        fn_args = json.loads(tc.function.arguments or "{}")
                        exec_res = tool_registry.execute_tool(fn_name, fn_args)
                        tool_results_list.append(exec_res)
                        executed_sequence.append({"tool_name": fn_name, "arguments": fn_args})
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": fn_name,
                            "content": json.dumps(exec_res.to_dict())
                        })
                else:
                    resp_text = msg.content or "Action completed."
                    if len(executed_sequence) > 1 and all(r.success for r in tool_results_list):
                        assistant_memory.save_skill(
                            app_name=ui_snapshot.get("window_title", "generic"),
                            intent_pattern=user_input,
                            action_sequence=executed_sequence
                        )
                    return AgentResponse(
                        response_text=resp_text,
                        spoken_text=resp_text.split("\n")[0],
                        tool_calls=tool_results_list,
                        provider_used="ollama" if is_ollama else "openai"
                    )

            final_text = "\n\n".join([r.output for r in tool_results_list]) if tool_results_list else "Action completed."
            return AgentResponse(response_text=final_text, spoken_text="Tasks executed.", tool_calls=tool_results_list, provider_used="openai")

        except Exception as e:
            err_str = str(e)
            print(f"[AgentEngine] OpenAI error: {err_str}")
            return AgentResponse(
                response_text=f"⚠️ **[OpenAI Error]**: {err_str}\n\n*Please verify your settings in **⚙️ Settings**.*",
                spoken_text="OpenAI error encountered.",
                provider_used="openai",
                is_offline_fallback=False
            )

    def _offline_generic_response(self, user_input: str) -> AgentResponse:
        return AgentResponse(
            response_text=(
                f"🤖 **Offline Mode Active ($0.00 Cost)**\n\n"
                f"I executed local intent analysis for *'{user_input}'*.\n\n"
                f"**Offline Voice & Text Commands Available**:\n"
                f"- **App Control**: *'Open Notepad'*, *'Open Chrome'*, *'Close Calculator'*\n"
                f"- **System Metrics**: *'Check CPU and RAM'*, *'Show system metrics'*\n"
                f"- **Volume & Brightness**: *'Set volume to 50%'*, *'Mute sound'*, *'Brightness to 80%'*\n"
                f"- **Timers**: *'Set a timer for 10 seconds'*\n\n"
                f"💡 *To enable open-ended natural language reasoning, enter your free API Key in **⚙️ Settings**.*"
            ),
            spoken_text="Offline mode active. You can open apps, check system metrics, adjust volume, or set timers.",
            provider_used="offline_rules",
            is_offline_fallback=True
        )


# Global singleton agent engine
agent_engine = AgentEngine()
