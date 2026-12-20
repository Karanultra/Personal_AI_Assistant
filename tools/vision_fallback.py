"""
Vision Fallback Tools Layer for Personal AI Assistant.
Provides screenshot capture and coordinate-based clicking for apps lacking accessibility trees
per Section 2, 4, and 5 of personal-ai-assistant-final-plan.md.
"""

import datetime
from pathlib import Path
import sys
import time
from typing import Any, Dict, Optional, Tuple

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None

try:
    import pyautogui
    pyautogui.FAILSAFE = False
    pyautogui.PAUSE = 0.05
except ImportError:
    pyautogui = None


class VisionFallbackTools:
    """
    Vision fallback layer used strictly when UIA and DOM accessibility trees are sparse or unexposed.
    """

    def screenshot(self, filename_hint: str = "screenshot") -> Dict[str, Any]:
        """Capture screenshot of display display and save to disk."""
        if not ImageGrab:
            return {"success": False, "message": "Pillow ImageGrab module unavailable."}

        try:
            pictures_dir = Path.home() / "Pictures" / "AssistantScreenshots"
            pictures_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = pictures_dir / f"{filename_hint}_{timestamp}.png"

            img = ImageGrab.grab()
            img.save(file_path)

            return {
                "success": True,
                "file_path": str(file_path),
                "width": img.width,
                "height": img.height,
                "message": f"Captured screenshot: {file_path}"
            }
        except Exception as e:
            return {"success": False, "message": f"Screenshot capture failed: {e}"}

    def click_at(self, x: int, y: int, button: str = "left", clicks: int = 1) -> Dict[str, Any]:
        """Direct coordinate-based mouse click primitive."""
        if not pyautogui:
            return {"success": False, "message": "PyAutoGUI unavailable."}

        try:
            pyautogui.click(x=x, y=y, clicks=clicks, button=button)
            return {
                "success": True,
                "coordinates": (x, y),
                "button": button,
                "message": f"Clicked at ({x}, {y}) with {button} button."
            }
        except Exception as e:
            return {"success": False, "message": f"Click failed at ({x}, {y}): {e}"}


# Singleton instance
vision_fallback_tools = VisionFallbackTools()
