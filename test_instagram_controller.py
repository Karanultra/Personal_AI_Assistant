"""
Dedicated Verification Suite for Native Instagram Auto-Scroll Controller & Manual Reel Controls.
"""

import sys
import threading
import unittest
from unittest.mock import patch, MagicMock

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class TestInstagramControllerSuite(unittest.TestCase):

    def setUp(self):
        from platform_tools import platform_tools
        self.tools = platform_tools
        # Reset state variables
        self.tools.native_instagram_autoscroll_enabled = False
        self.tools.reel_playback_paused = False

    def test_01_no_custom_autoscroll_artifacts(self):
        """Verify complete removal of custom timers, background threads, and autoscroll helper methods."""
        self.assertFalse(hasattr(self.tools, "_autoscroll_thread"), "Obsolete _autoscroll_thread still exists!")
        self.assertFalse(hasattr(self.tools, "_autoscroll_stop_event"), "Obsolete _autoscroll_stop_event still exists!")
        self.assertFalse(hasattr(self.tools, "_autoscroll_reset_event"), "Obsolete _autoscroll_reset_event still exists!")
        self.assertFalse(hasattr(self.tools, "start_reels_autoscroll"), "Obsolete start_reels_autoscroll still exists!")
        self.assertFalse(hasattr(self.tools, "stop_reels_autoscroll"), "Obsolete stop_reels_autoscroll still exists!")
        self.assertFalse(hasattr(self.tools, "reset_reels_autoscroll"), "Obsolete reset_reels_autoscroll still exists!")
        print("[Pass] Zero custom auto-scroll timer/thread artifacts in PlatformAutomation.")

    def test_02_native_autoscroll_pattern_routing(self):
        """Verify all native Auto-Scroll voice/text commands route exclusively to control_instagram_native_autoscroll."""
        from agent_engine import agent_engine

        test_cases = [
            ("turn on auto scroll", True),
            ("enable auto scroll", True),
            ("start auto scroll", True),
            ("turn on reels auto scroll", True),
            ("turn on instagram auto scroll", True),
            ("auto scroll on", True),
            ("turn off auto scroll", False),
            ("disable auto scroll", False),
            ("stop auto scroll", False),
            ("turn off reels auto scroll", False),
            ("turn off instagram auto scroll", False),
            ("auto scroll off", False),
            ("auto scroll", True),
        ]

        for query, expected_enable in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to evaluate")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls produced for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, "control_instagram_native_autoscroll", f"Query '{query}' routed to wrong tool: {resp.tool_calls[0].tool_name}")
            print(f"[Routing Match] '{query}' -> Tool: {resp.tool_calls[0].tool_name}")

    def test_03_manual_reel_controls_routing(self):
        """Verify manual Reel controls (next, prev, pause, resume, like, mute) route to control_instagram_reels."""
        from agent_engine import agent_engine

        manual_cases = [
            ("next reel", "control_instagram_reels"),
            ("next", "control_instagram_reels"),
            ("scroll down", "control_instagram_reels"),
            ("skip", "control_instagram_reels"),
            ("previous reel", "control_instagram_reels"),
            ("previous", "control_instagram_reels"),
            ("scroll up", "control_instagram_reels"),
            ("back", "control_instagram_reels"),
            ("pause reel", "control_instagram_reels"),
            ("pause the reel", "control_instagram_reels"),
            ("stop reel", "control_instagram_reels"),
            ("resume reel", "control_instagram_reels"),
            ("resume the reel", "control_instagram_reels"),
            ("play reel", "open_instagram_reels"),
            ("like reel", "control_instagram_reels"),
            ("mute reel", "control_instagram_reels"),
        ]

        for query, expected_tool in manual_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool, f"Query '{query}' routed to {resp.tool_calls[0].tool_name} instead of {expected_tool}")
            print(f"[Manual Routing Match] '{query}' -> Tool: {expected_tool}")

    def test_04_native_autoscroll_unavailability_reporting(self):
        """Verify that when native Auto-Scroll cannot be accessed, a clear unavailability message is returned with no simulation."""
        with patch.object(self.tools, "_find_and_activate_instagram_window", return_value=(12345, 0, 0, 1920, 1080)), \
             patch.object(self.tools, "_find_native_instagram_autoscroll_ui", return_value=None):
            res_on = self.tools.control_native_instagram_autoscroll(enable=True)
            self.assertFalse(res_on.success)
            self.assertIn("unavailable", res_on.output.lower())
            self.assertIn("not simulated", res_on.output.lower())
            print(f"[Native Unavailability Reporting] Result: {res_on.output}")

            res_off = self.tools.control_native_instagram_autoscroll(enable=False)
            self.assertFalse(res_off.success)
            self.assertIn("unavailable", res_off.output.lower())
            self.assertIn("not simulated", res_off.output.lower())

    def test_05_native_autoscroll_ui_interaction_success(self):
        """Verify that when native Auto-Scroll setting is found in the UI, it is toggled and updates state."""
        with patch.object(self.tools, "_find_and_activate_instagram_window", return_value=(12345, 0, 0, 1920, 1080)), \
             patch.object(self.tools, "_find_native_instagram_autoscroll_ui", return_value=(500, 300)), \
             patch("pyautogui.click"), \
             patch("pyautogui.moveTo"):
            res = self.tools.control_native_instagram_autoscroll(enable=True)
            self.assertTrue(res.success)
            self.assertTrue(self.tools.native_instagram_autoscroll_enabled)
            self.assertIn("enabled", res.output.lower())

            res_off = self.tools.control_native_instagram_autoscroll(enable=False)
            self.assertTrue(res_off.success)
            self.assertFalse(self.tools.native_instagram_autoscroll_enabled)
            self.assertIn("disabled", res_off.output.lower())

    def test_06_manual_reel_controls_state_independence(self):
        """Verify manual Reel controls work independently of Auto-Scroll and do not spawn threads."""
        from agent_engine import agent_engine

        # Mock pyautogui clicks and keypresses for pure unit validation
        with patch("pyautogui.click"), patch("pyautogui.press"), patch("pyautogui.moveTo"):
            # Execute next reel
            res_next = self.tools.control_instagram_reels("next")
            self.assertTrue(res_next.success)
            self.assertIn("next", res_next.output.lower())

            # Execute prev reel
            res_prev = self.tools.control_instagram_reels("prev")
            self.assertTrue(res_prev.success)
            self.assertIn("previous", res_prev.output.lower())

            # Execute pause
            res_pause = self.tools.control_instagram_reels("pause")
            self.assertTrue(res_pause.success)
            self.assertTrue(self.tools.reel_playback_paused)
            self.assertIn("paused", res_pause.output.lower())

            # Execute resume
            res_resume = self.tools.control_instagram_reels("resume")
            self.assertTrue(res_resume.success)
            self.assertFalse(self.tools.reel_playback_paused)
            self.assertIn("resumed", res_resume.output.lower())

            # Confirm no background threads were started
            thread_names = [t.name for t in threading.enumerate()]
            self.assertNotIn("Reels-AutoScroll", thread_names)
            print("[Pass] Manual Reel controls execute independently with zero background threads.")


if __name__ == "__main__":
    unittest.main()
