"""
Tools package for Personal AI Assistant.
Strictly maps to the tool categories in Section 5 of personal-ai-assistant-final-plan.md.
"""

from tools.app_lifecycle import app_lifecycle_tools, AppLifecycleTools
from tools.windows_ui import windows_ui_tools, WindowsUITools, ParsedUIElement
from tools.web_playwright import web_playwright_tools, WebPlaywrightTools
from tools.vision_fallback import vision_fallback_tools, VisionFallbackTools
from tools.system_tools import system_tools, SystemTools
from tools.file_search import file_search_engine, FileSearchEngine

__all__ = [
    "app_lifecycle_tools",
    "AppLifecycleTools",
    "windows_ui_tools",
    "WindowsUITools",
    "ParsedUIElement",
    "web_playwright_tools",
    "WebPlaywrightTools",
    "vision_fallback_tools",
    "VisionFallbackTools",
    "system_tools",
    "SystemTools",
    "file_search_engine",
    "FileSearchEngine",
]
