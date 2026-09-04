"""
Config and Settings Manager for Universal Agentic Personal AI Assistant.
Handles persistent JSON settings, environment variables, and granular App Feature Permissions.
Supports Groq (Llama 3.3 70B), Gemini, OpenAI, Ollama, and Offline providers.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class AppConfig:
    """Manages application configuration with persistence to settings.json."""

    CONFIG_FILE = Path(__file__).parent / "settings.json"

    DEFAULT_APP_PERMISSIONS: Dict[str, Dict[str, bool]] = {
        "whatsapp": {
            "send_message": True,
            "delete_message": True,
            "open_chat": True,
            "voice_call": True,
            "video_call": True,
            "clear_chat": True,
        },
        "instagram": {
            "send_dm": True,
            "search_user": True,
            "open_dms": True,
            "view_reels": True,
            "open_profile": True,
            "like_post": True,
        }
    }

    DEFAULT_SETTINGS: Dict[str, Any] = {
        # AI Provider Settings
        "provider": "groq",  # "groq", "gemini", "openai", "ollama", "offline"
        
        # Groq Settings (Extremely fast & budget friendly)
        "groq_api_key": "",
        "groq_model": "openai/gpt-oss-20b",
        "groq_base_url": "https://api.groq.com/openai/v1",

        # Google Gemini Settings
        "gemini_api_key": "",
        "gemini_model": "gemini-2.5-flash",
        
        # OpenAI & Ollama Settings
        "openai_api_key": "",
        "openai_model": "gpt-4o-mini",
        "ollama_base_url": "http://localhost:11434/v1",
        "ollama_model": "llama3.2",
        
        # Voice & Speech Settings
        "stt_enabled": True,
        "stt_continuous_mode": False,
        "stt_energy_threshold": 300,
        "tts_enabled": True,
        "tts_rate": 185,
        "tts_volume": 0.95,
        "tts_voice_id": "",
        
        # Behavior & Safety
        "auto_speak_responses": True,
        "confirm_destructive_actions": True,
        "theme": "dark_cyber",
        "sound_effects": True,

        # Granular App Permissions (WhatsApp & Instagram)
        "app_permissions": {
            "whatsapp": {
                "send_message": True,
                "delete_message": True,
                "open_chat": True,
                "voice_call": True,
                "video_call": True,
                "clear_chat": True,
            },
            "instagram": {
                "send_dm": True,
                "search_user": True,
                "open_dms": True,
                "view_reels": True,
                "open_profile": True,
                "like_post": True,
            }
        }
    }

    def __init__(self):
        self._settings: Dict[str, Any] = self.DEFAULT_SETTINGS.copy()
        self.load()

    def load(self) -> None:
        """Load settings from JSON file and populate with environment fallbacks."""
        if self.CONFIG_FILE.exists():
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    self._settings.update(loaded)
            except Exception as e:
                print(f"[Config] Error loading settings.json: {e}")

        # Ensure app_permissions exists and is structured
        if "app_permissions" not in self._settings:
            self._settings["app_permissions"] = json.loads(json.dumps(self.DEFAULT_APP_PERMISSIONS))
        else:
            for app_key, default_perms in self.DEFAULT_APP_PERMISSIONS.items():
                if app_key not in self._settings["app_permissions"]:
                    self._settings["app_permissions"][app_key] = default_perms.copy()
                else:
                    for feat_key, val in default_perms.items():
                        if feat_key not in self._settings["app_permissions"][app_key]:
                            self._settings["app_permissions"][app_key][feat_key] = val

        # Check environment variables as fallbacks
        if not self._settings.get("groq_api_key"):
            env_groq = os.environ.get("GROQ_API_KEY", "")
            if env_groq:
                self._settings["groq_api_key"] = env_groq

        if not self._settings.get("gemini_api_key"):
            env_gemini = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY", "")
            if env_gemini:
                self._settings["gemini_api_key"] = env_gemini

        if not self._settings.get("openai_api_key"):
            env_openai = os.environ.get("OPENAI_API_KEY", "")
            if env_openai:
                self._settings["openai_api_key"] = env_openai

    def save(self) -> bool:
        """Save current settings to JSON file."""
        try:
            with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self._settings, f, indent=4)
            return True
        except Exception as e:
            print(f"[Config] Error saving settings.json: {e}")
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self._settings.get(key, default)

    def set(self, key: str, value: Any, auto_save: bool = True) -> None:
        """Set configuration value and optionally persist."""
        self._settings[key] = value
        if auto_save:
            self.save()

    def update(self, new_data: Dict[str, Any], auto_save: bool = True) -> None:
        """Update multiple settings at once."""
        self._settings.update(new_data)
        if auto_save:
            self.save()

    def is_feature_permitted(self, app_name: str, feature_key: str) -> bool:
        """Check if a specific sub-feature for an application is permitted by the user."""
        perms = self._settings.get("app_permissions", {})
        app_perms = perms.get(app_name.lower(), {})
        return bool(app_perms.get(feature_key, True))

    def set_feature_permission(self, app_name: str, feature_key: str, enabled: bool, auto_save: bool = True) -> None:
        """Update permission for a specific app sub-feature."""
        if "app_permissions" not in self._settings:
            self._settings["app_permissions"] = {}
        app_clean = app_name.lower()
        if app_clean not in self._settings["app_permissions"]:
            self._settings["app_permissions"][app_clean] = {}
        self._settings["app_permissions"][app_clean][feature_key] = enabled
        if auto_save:
            self.save()

    @property
    def provider(self) -> str:
        return self._settings.get("provider", "groq")

    @property
    def groq_api_key(self) -> str:
        return self._settings.get("groq_api_key", "")

    @property
    def groq_model(self) -> str:
        return self._settings.get("groq_model", "openai/gpt-oss-20b")

    @property
    def groq_base_url(self) -> str:
        return self._settings.get("groq_base_url", "https://api.groq.com/openai/v1")

    @property
    def gemini_api_key(self) -> str:
        return self._settings.get("gemini_api_key", "")

    @property
    def openai_api_key(self) -> str:
        return self._settings.get("openai_api_key", "")

    @property
    def ollama_base_url(self) -> str:
        return self._settings.get("ollama_base_url", "http://localhost:11434/v1")

    @property
    def tts_rate(self) -> int:
        return int(self._settings.get("tts_rate", 185))

    @property
    def tts_volume(self) -> float:
        return float(self._settings.get("tts_volume", 0.95))

    @property
    def tts_enabled(self) -> bool:
        return bool(self._settings.get("tts_enabled", True))

    @property
    def tts_voice_id(self) -> str:
        return self._settings.get("tts_voice_id", "")

    @property
    def stt_continuous_mode(self) -> bool:
        return bool(self._settings.get("stt_continuous_mode", False))

    @property
    def app_permissions(self) -> Dict[str, Dict[str, bool]]:
        return self._settings.get("app_permissions", self.DEFAULT_APP_PERMISSIONS)


# Global singleton instance
config = AppConfig()
