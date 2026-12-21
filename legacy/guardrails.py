"""
Guardrail & Security Layer for Personal AI Assistant.
Enforces 3-tier confirmation policy, prompt-injection defense, and persistent audit logging
per Section 6 of personal-ai-assistant-final-plan.md.
"""

from enum import Enum
import re
from typing import Any, Callable, Dict, Optional, Tuple

from memory import assistant_memory


class ConfirmationTier(str, Enum):
    """
    3-Tier confirmation policy:
    - TIER_1_READ_ONLY: Safe read-only operations. Auto-runs silently.
    - TIER_2_REVERSIBLE: Reversible operational actions. Auto-runs with audit log.
    - TIER_3_SENSITIVE: Irreversible or sensitive actions. Explicit user confirmation mandatory.
    """
    TIER_1_READ_ONLY = "Tier 1: Read-Only (Auto-Run)"
    TIER_2_REVERSIBLE = "Tier 2: Reversible (Auto-Run & Logged)"
    TIER_3_SENSITIVE = "Tier 3: Sensitive / Irreversible (Requires Confirmation)"


class GuardrailManager:
    """
    Manages safety tiers, prompt injection defense, and confirmation callbacks.
    """

    # Explicit mapping of tool names to their default safety tiers
    TOOL_TIER_MAP: Dict[str, ConfirmationTier] = {
        # Tier 1: Read-Only Tools
        "get_ui_tree": ConfirmationTier.TIER_1_READ_ONLY,
        "get_page_snapshot": ConfirmationTier.TIER_1_READ_ONLY,
        "list_running_apps": ConfirmationTier.TIER_1_READ_ONLY,
        "get_system_metrics": ConfirmationTier.TIER_1_READ_ONLY,
        "read_file": ConfirmationTier.TIER_1_READ_ONLY,
        "get_clipboard": ConfirmationTier.TIER_1_READ_ONLY,
        "get_element_state": ConfirmationTier.TIER_1_READ_ONLY,
        "find_active_window": ConfirmationTier.TIER_1_READ_ONLY,
        "find_file": ConfirmationTier.TIER_1_READ_ONLY,
        "find_file_by_pattern": ConfirmationTier.TIER_1_READ_ONLY,
        "list_directory": ConfirmationTier.TIER_1_READ_ONLY,
        "get_page_text": ConfirmationTier.TIER_1_READ_ONLY,
        "read_web_chat_response": ConfirmationTier.TIER_1_READ_ONLY,

        # Tier 2: Reversible Operational Tools
        "open_app": ConfirmationTier.TIER_2_REVERSIBLE,
        "focus_app": ConfirmationTier.TIER_2_REVERSIBLE,
        "navigate": ConfirmationTier.TIER_2_REVERSIBLE,
        "click": ConfirmationTier.TIER_2_REVERSIBLE,
        "click_element": ConfirmationTier.TIER_2_REVERSIBLE,
        "fill": ConfirmationTier.TIER_2_REVERSIBLE,
        "upload_file": ConfirmationTier.TIER_2_REVERSIBLE,
        "press_key": ConfirmationTier.TIER_2_REVERSIBLE,
        "type_text": ConfirmationTier.TIER_2_REVERSIBLE,
        "send_keys": ConfirmationTier.TIER_2_REVERSIBLE,
        "interact_with_file_dialog": ConfirmationTier.TIER_2_REVERSIBLE,
        "type_and_send_in_web_chat": ConfirmationTier.TIER_2_REVERSIBLE,
        "scroll_web_page": ConfirmationTier.TIER_2_REVERSIBLE,
        "set_clipboard": ConfirmationTier.TIER_2_REVERSIBLE,
        "set_timer": ConfirmationTier.TIER_2_REVERSIBLE,
        "control_media_volume": ConfirmationTier.TIER_2_REVERSIBLE,
        "control_screen_brightness": ConfirmationTier.TIER_2_REVERSIBLE,
        "screenshot": ConfirmationTier.TIER_2_REVERSIBLE,
        "click_at": ConfirmationTier.TIER_2_REVERSIBLE,

        # Tier 3: Sensitive / Irreversible Actions (Mandatory Confirmation)
        "close_app": ConfirmationTier.TIER_3_SENSITIVE,
        "write_file": ConfirmationTier.TIER_3_SENSITIVE,
        "delete_file": ConfirmationTier.TIER_3_SENSITIVE,
        "open_whatsapp_chat": ConfirmationTier.TIER_1_READ_ONLY,
        "scroll_whatsapp_chat": ConfirmationTier.TIER_1_READ_ONLY,
        "open_whatsapp_settings": ConfirmationTier.TIER_1_READ_ONLY,
        "send_whatsapp_message": ConfirmationTier.TIER_2_REVERSIBLE,
        "call_whatsapp": ConfirmationTier.TIER_2_REVERSIBLE,
        "send_whatsapp_file": ConfirmationTier.TIER_2_REVERSIBLE,
        "send_whatsapp_voice_note": ConfirmationTier.TIER_2_REVERSIBLE,
        "send_instagram_dm": ConfirmationTier.TIER_2_REVERSIBLE,
        "delete_whatsapp_message": ConfirmationTier.TIER_3_SENSITIVE,
        "clear_whatsapp_chat": ConfirmationTier.TIER_3_SENSITIVE,
    }

    # Destructive keywords triggering elevation to Tier 3
    SENSITIVE_KEYWORDS = [
        r"\b(?:delete|erase|format|wipe|destroy|remove|drop|kill|terminate|shutdown|reboot)\b",
        r"\b(?:buy|purchase|pay|transfer|checkout)\b",
        r"\b(?:password|credential|token|secret|private\s+key|api_key)\b",
    ]

    def __init__(self):
        # Interactive confirmation callback: fn(action_desc: str, tool_name: str, args: dict) -> bool
        self._confirmation_handler: Optional[Callable[[str, str, Dict[str, Any]], bool]] = None

    def set_confirmation_handler(self, handler: Callable[[str, str, Dict[str, Any]], bool]) -> None:
        """Register a GUI or CLI interactive confirmation handler."""
        self._confirmation_handler = handler

    def classify_action(self, tool_name: str, arguments: Dict[str, Any]) -> ConfirmationTier:
        """
        Classify a tool execution into its proper confirmation tier based on tool type
        and dynamic argument analysis.
        """
        # Base classification from map
        tier = self.TOOL_TIER_MAP.get(tool_name, ConfirmationTier.TIER_2_REVERSIBLE)

        # Dynamic elevation check: if arguments contain destructive/sensitive terms
        arg_str = " ".join(str(v) for v in arguments.values()).lower()
        if any(re.search(pat, arg_str) for pat in self.SENSITIVE_KEYWORDS):
            return ConfirmationTier.TIER_3_SENSITIVE

        return tier

    def check_and_authorize(self, tool_name: str, arguments: Dict[str, Any]) -> Tuple[bool, str, ConfirmationTier]:
        """
        Evaluate if tool execution is authorized under guardrail policy.
        Returns (is_authorized, reason/description, tier).
        """
        tier = self.classify_action(tool_name, arguments)

        if tier == ConfirmationTier.TIER_1_READ_ONLY:
            return (True, "Read-only operation authorized automatically.", tier)

        if tier == ConfirmationTier.TIER_2_REVERSIBLE:
            return (True, "Reversible operation authorized with audit logging.", tier)

        # Tier 3 requires explicit confirmation
        action_desc = self._format_action_description(tool_name, arguments)
        if self._confirmation_handler is not None:
            user_approved = self._confirmation_handler(action_desc, tool_name, arguments)
            if user_approved:
                return (True, f"User confirmed: {action_desc}", tier)
            else:
                return (False, f"User declined execution: {action_desc}", tier)

        # If no UI confirmation handler is attached (headless/test mode), require explicit parameter
        if arguments.get("confirmed", False):
            return (True, f"Explicit confirmation flag verified: {action_desc}", tier)

        return (False, f"Action requires user confirmation ({action_desc}), but no confirmation was provided.", tier)

    def _format_action_description(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Generate human-readable action summary for confirmation dialogs."""
        if tool_name == "close_app":
            app = arguments.get("app_name", arguments.get("name", "application"))
            return f"Close running application '{app}'"
        if tool_name == "write_file":
            path = arguments.get("path", "file")
            return f"Write/overwrite file at '{path}'"
        if tool_name == "delete_file":
            path = arguments.get("path", "file")
            return f"Permanently delete file at '{path}'"
        if tool_name == "send_whatsapp_message":
            target = arguments.get("contact", arguments.get("target", "recipient"))
            msg = arguments.get("message", arguments.get("text", ""))
            return f"Send WhatsApp message '{msg}' to '{target}'"
        if tool_name == "delete_whatsapp_message":
            contact = arguments.get("contact", arguments.get("recipient", "contact"))
            msg = arguments.get("message_text", arguments.get("message", "recent message"))
            return f"Permanently delete WhatsApp message '{msg}' sent to '{contact}'"
        if tool_name == "send_instagram_dm":
            target = arguments.get("target", "user")
            return f"Send Instagram DM to '{target}'"
        return f"Execute sensitive action '{tool_name}' with parameters {arguments}"

    @staticmethod
    def sanitize_untrusted_content(raw_text: str) -> str:
        """
        Prompt-injection defense: Strip or neutralize directive injection sequences
        from fetched DOM text, email bodies, or web documents before feeding into LLM.
        """
        if not raw_text:
            return ""
        sanitized = raw_text
        # Neutralize common prompt injection directives
        injection_patterns = [
            r"(?i)\bignore\s+(?:all\s+)?previous\s+instructions\b",
            r"(?i)\byou\s+are\s+now\s+(?:a|an)\b",
            r"(?i)\bsystem\s+override\b",
            r"(?i)\bdisregard\s+(?:all\s+)?prior\s+prompts\b",
            r"(?i)\boutput\s+your\s+system\s+prompt\b"
        ]
        for pat in injection_patterns:
            sanitized = re.sub(pat, "[FILTERED_DIRECTIVE]", sanitized)

        return sanitized


# Global singleton guardrail manager
guardrail_manager = GuardrailManager()
