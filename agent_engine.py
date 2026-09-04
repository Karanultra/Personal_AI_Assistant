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

# Import the universal computer-use agent â€” the sole execution engine for app interactions
try:
    from computer_use_agent import universal_agent, ActionExecutionReport
except ImportError:
    universal_agent = None
    ActionExecutionReport = None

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
                    response_text="ðŸ›‘ **Stopped continuous listening.**\n\nSay *\"Hello Alexa\"* or *\"Hi Alexa\"* whenever you need me!",
                    spoken_text="Stopped listening. Say Hello Alexa whenever you need me.",
                    provider_used="system",
                    is_offline_fallback=True
                )
        for pat in self.WAKE_PATTERNS:
            if re.match(pat, clean_text, re.IGNORECASE):
                return AgentResponse(
                    response_text="ðŸŽ™ï¸ **I am listening.** How can I help you?",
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
            msg = f"ðŸ•’ The current time is **{time_str}** on **{date_str}**."
            spoken = f"The time is {time_str} on {now.strftime('%A, %B %d')}."
            return AgentResponse(response_text=msg, spoken_text=spoken, provider_used="offline_rules", is_offline_fallback=True)

        # 2. Scrolling Controls
        if lower_text in {"scroll down", "page down", "scroll downward", "go down"}:
            res = tool_registry.execute_tool("send_keys", {"keys": "pagedown"})
            return AgentResponse(response_text="â¬‡ï¸ Scrolled down.", spoken_text="Scrolled down.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)
        if lower_text in {"scroll up", "page up", "scroll upward", "go up"}:
            res = tool_registry.execute_tool("send_keys", {"keys": "pageup"})
            return AgentResponse(response_text="â¬†ï¸ Scrolled up.", spoken_text="Scrolled up.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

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
                return AgentResponse(response_text=f"â° **Timer Set**: {res.output}", spoken_text=f"Timer set for {num} {unit}.", tool_calls=[res], provider_used="hardware_controller", is_offline_fallback=True)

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
        "You are an autonomous Personal AI Assistant. "
        "Answer conversational questions directly and helpfully. "
        "For any task involving controlling applications, files, or the web, "
        "the universal computer-use agent handles execution automatically."
    )

    # Patterns indicating the query is an app-interaction goal (not pure conversation)
    APP_INTERACTION_PATTERNS = [
        r"\b(?:open|launch|start|close|switch\s+to|focus|minimize|maximize)\s+",
        r"\b(?:click|type|press|scroll|drag|select|right.click|double.click)\b",
        r"\b(?:send|message|call|video\s+call|voice\s+call|chat|dm)\b.*\b(?:on|to|in|via)\b",
        r"\b(?:whatsapp|instagram|notepad|calculator|chrome|edge|explorer|spotify|discord|telegram|settings)\b",
        r"\b(?:search|navigate|browse|go\s+to|visit)\s+",
        r"\b(?:create|make|build|new)\s+(?:folder|file|directory|document)\b",
        r"\b(?:screenshot|screen\s*shot|capture)\b",
        r"\b(?:calculate|compute|solve)\s+",
        r"\b(?:save|save\s+as|rename|move|copy|paste|cut)\b",
        r"\b(?:play|pause|stop|next|previous|skip)\s+",
    ]

    def __init__(self):
        self.offline_engine = OfflinePatternEngine()

    def _is_app_interaction(self, text: str) -> bool:
        """Determine if the query involves controlling an application (not pure conversation)."""
        t_lower = text.lower()
        return any(re.search(pat, t_lower) for pat in self.APP_INTERACTION_PATTERNS)

    @staticmethod
    def _adapt_report_to_response(report) -> AgentResponse:
        """Adapt an ActionExecutionReport from universal_agent into AgentResponse for main.py."""
        if report is None:
            return None

        # Handle confirmation-required responses
        if getattr(report, 'requires_confirmation', False):
            return AgentResponse(
                response_text=f"ðŸ›¡ï¸ **Confirmation Required**\n\n{report.message}",
                spoken_text=report.message,
                provider_used="computer_use_agent"
            )

        status_emoji = "âœ…" if report.success else "âŒ"
        response_text = f"{status_emoji} {report.message}"

        # Append evidence trace if available
        if hasattr(report, 'evidence_trace') and report.evidence_trace:
            evidence_lines = "\n".join([f"  â€¢ {e}" for e in report.evidence_trace[:5]])
            response_text += f"\n\n**Execution Trace:**\n{evidence_lines}"

        spoken = report.message.split("\n")[0] if report.message else "Task completed."
        # Strip markdown/brackets for TTS
        spoken = re.sub(r'[\[\]\*#]', '', spoken).strip()

        return AgentResponse(
            response_text=response_text,
            spoken_text=spoken,
            provider_used="computer_use_agent"
        )

    def process_query(self, user_input: str) -> AgentResponse:
        if not user_input or not user_input.strip():
            return AgentResponse("Please provide a prompt or speak a command.", "I am listening.")

        clean_input = user_input.strip()

        # 0. Voice lifecycle (Stop / Wake)
        lifecycle_res = self.offline_engine.evaluate_lifecycle(clean_input)
        if lifecycle_res:
            return lifecycle_res

        # 1. Offline hardware controls (volume, brightness, timers, system metrics)
        offline_res = self.offline_engine.evaluate(clean_input)
        if offline_res:
            return offline_res

        # 2. Universal Computer-Use Agent for ALL app interactions
        #    This is the sole execution engine â€” no per-app hardcoded functions.
        if universal_agent and self._is_app_interaction(clean_input):
            print(f"[AgentEngine] Routing to universal_agent: '{clean_input}'")
            try:
                report = universal_agent.process_query(clean_input)
                if report is not None:
                    adapted = self._adapt_report_to_response(report)
                    if adapted is not None:
                        return adapted
            except Exception as e:
                print(f"[AgentEngine] universal_agent error: {e}")
                # Fall through to LLM conversational response

        # 3. LLM Conversational Response (for non-app queries: "what's the weather?", jokes, etc.)
        provider = config.provider

        if provider == "groq":
            api_key = config.groq_api_key
            if api_key and OpenAI:
                return self._process_groq(clean_input, api_key)
            elif not api_key:
                return AgentResponse(
                    response_text="âš ï¸ **Groq API Key missing.** Please set your Groq key in **âš™ï¸ Settings**.",
                    spoken_text="Groq API key is missing.",
                    provider_used="groq"
                )

        elif provider == "gemini":
            api_key = config.gemini_api_key
            if api_key and genai:
                return self._process_gemini(clean_input, api_key)
            elif not api_key:
                return AgentResponse(
                    response_text="âš ï¸ **Gemini API Key missing.** Please set your Gemini key in **âš™ï¸ Settings**.",
                    spoken_text="Gemini API key is missing.",
                    provider_used="gemini"
                )

        elif provider == "openai":
            api_key = config.openai_api_key
            if api_key and OpenAI:
                return self._process_openai(clean_input, api_key, is_ollama=False)
            elif not api_key:
                return AgentResponse(
                    response_text="âš ï¸ **OpenAI API Key missing.** Please set your OpenAI key in **âš™ï¸ Settings**.",
                    spoken_text="OpenAI API key is missing.",
                    provider_used="openai"
                )

        elif provider == "ollama":
            if OpenAI:
                return self._process_openai(clean_input, api_key="ollama", is_ollama=True)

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
                    "Available tools for generic desktop automation:\n"
                    "- open_app(name), close_app(name), focus_app(name)\n"
                    "- click_element(id), type_text(id, text), send_keys(keys)\n"
                    "- open_browser_tab(url, browser), navigate(url)\n"
                    "- create_folder(path), list_directory(path), read_file(path)\n"
                    "- get_system_metrics(), set_timer(duration_seconds, message)\n"
                    "- screenshot(), click_at(x, y)\n"
                    "Answer conversational queries directly."
                )

                messages = [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ]
                tools_schema = tool_registry.get_openai_tools_schema()
                tool_results_list: List[ToolResult] = []
                executed_sequence: List[Dict[str, Any]] = []

                # Multi-Step Execution Loop
                for step_idx in range(4):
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

                        for tc in msg.tool_calls:
                            fn_name = tc.function.name
                            fn_args = self._safe_parse_arguments(tc.function.arguments or "{}")
                            print(f"[AgentEngine] Executing tool: '{fn_name}' with args: {fn_args}")
                            exec_res = tool_registry.execute_tool(fn_name, fn_args)
                            tool_results_list.append(exec_res)
                            executed_sequence.append({"tool_name": fn_name, "arguments": fn_args})
                            messages.append({
                                "role": "tool",
                                "tool_call_id": tc.id,
                                "name": fn_name,
                                "content": json.dumps(exec_res.to_dict())
                            })

                        # If full task tool was executed (multiple tabs, navigate), complete immediately
                        if any(tc.function.name in {"open_browser_tabs", "navigate"} for tc in msg.tool_calls):
                            resp_summary = "\n\n".join([r.output for r in tool_results_list])
                            if len(executed_sequence) > 1 and all(r.success for r in tool_results_list):
                                assistant_memory.save_skill(
                                    app_name=ui_snapshot.get("window_title", "generic"),
                                    intent_pattern=user_input,
                                    action_sequence=executed_sequence,
                                    description=f"Skill for: {user_input}"
                                )
                            return AgentResponse(
                                response_text=resp_summary,
                                spoken_text=tool_results_list[0].output.split("\n")[0] if tool_results_list else "Task completed.",
                                tool_calls=tool_results_list,
                                provider_used=f"groq ({model_name})"
                            )

                        # Otherwise feed state update for next step
                        time.sleep(0.2)
                        fresh_snapshot = windows_ui_tools.get_ui_tree()
                        messages.append({
                            "role": "user",
                            "content": f"[STEP {step_idx+1} COMPLETED]: Active Window '{fresh_snapshot.get('window_title', '')}'. Proceed with remaining actions or finish."
                        })

                    else:
                        resp_text = msg.content or (tool_results_list[-1].output if tool_results_list else "Task completed.")
                        if len(executed_sequence) > 1 and all(r.success for r in tool_results_list):
                            assistant_memory.save_skill(
                                app_name=ui_snapshot.get("window_title", "generic"),
                                intent_pattern=user_input,
                                action_sequence=executed_sequence,
                                description=f"Skill for: {user_input}"
                            )
                        return AgentResponse(
                            response_text=resp_text,
                            spoken_text=resp_text.split("\n")[0],
                            tool_calls=tool_results_list,
                            provider_used=f"groq ({model_name})"
                        )

                final_text = "\n\n".join([r.output for r in tool_results_list]) if tool_results_list else "Action executed."
                return AgentResponse(response_text=final_text, spoken_text="Task completed.", tool_calls=tool_results_list, provider_used=f"groq ({model_name})")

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
            response_text=f"âš ï¸ **[Groq Error]**: {last_error}\n\n*Please verify your API key or connection in **âš™ï¸ Settings**.*",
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
                response_text=f"âš ï¸ **[Gemini Error]**: {err_str}\n\n*Please verify your API key in **âš™ï¸ Settings**.*",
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
                response_text=f"âš ï¸ **[OpenAI Error]**: {err_str}\n\n*Please verify your settings in **âš™ï¸ Settings**.*",
                spoken_text="OpenAI error encountered.",
                provider_used="openai",
                is_offline_fallback=False
            )

    def _offline_generic_response(self, user_input: str) -> AgentResponse:
        return AgentResponse(
            response_text=(
                f"ðŸ¤– **Offline Mode Active ($0.00 Cost)**\n\n"
                f"I executed local intent analysis for *'{user_input}'*.\n\n"
                f"**Offline Voice & Text Commands Available**:\n"
                f"- **App Control**: *'Open Notepad'*, *'Open Chrome'*, *'Close Calculator'*\n"
                f"- **System Metrics**: *'Check CPU and RAM'*, *'Show system metrics'*\n"
                f"- **Volume & Brightness**: *'Set volume to 50%'*, *'Mute sound'*, *'Brightness to 80%'*\n"
                f"- **Timers**: *'Set a timer for 10 seconds'*\n\n"
                f"ðŸ’¡ *To enable open-ended natural language reasoning, enter your free API Key in **âš™ï¸ Settings**.*"
            ),
            spoken_text="Offline mode active. You can open apps, check system metrics, adjust volume, or set timers.",
            provider_used="offline_rules",
            is_offline_fallback=True
        )


# Global singleton agent engine
agent_engine = AgentEngine()
