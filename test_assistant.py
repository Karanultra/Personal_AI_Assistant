"""
Comprehensive Verification Test Suite for Universal Agentic Personal AI Assistant.
Tests Wake Word ("Hello Alexa"), Stop Command ("Stop Alexa"), Continuous Voice Stripping,
YouTube playback controls, forward/backward precision, and WhatsApp/Instagram workflows.
"""

import sys
import unittest

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


class TestAssistantCore(unittest.TestCase):

    def test_01_imports(self):
        """Verify all core modules import without error."""
        import config
        import platform_tools
        import voice_engine
        import agent_engine
        import main
        self.assertIsNotNone(config.config)
        self.assertIsNotNone(platform_tools.platform_tools)
        self.assertIsNotNone(voice_engine.voice_manager)
        self.assertIsNotNone(agent_engine.agent_engine)
        print("[Imports Test] All modules imported successfully.")

    def test_02_wake_word_and_stop_commands(self):
        """Test wake words ('Hello Alexa') and stop listening ('Stop Alexa')."""
        from agent_engine import agent_engine

        wake_cases = ["hello alexa", "Hello, Alexa", "Hello, Alexa!", "hi alexa", "Hi, Alexa!", "hey alexa", "alexa", "hello agent"]
        for query in wake_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed")
            self.assertIn("listening", resp.response_text.lower())
            print(f"[Wake Word Match] '{query}' -> Output: {resp.response_text.splitlines()[0]}")

        stop_cases = ["stop alexa", "Stop, Alexa", "stop, alexa!", "alexa stop", "stop listening", "bye alexa", "goodbye alexa"]
        for query in stop_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed")
            self.assertIn("stopped", resp.response_text.lower())
            print(f"[Stop Listening Match] '{query}' -> Output: {resp.response_text.splitlines()[0]}")

    def test_03_wake_word_compound_commands(self):
        """Test continuous speech with leading wake words ('Alexa play...', 'Hi Alexa open WhatsApp...')."""
        from agent_engine import agent_engine

        test_cases = [
            ("hello alexa play barbaad on youtube", "play_youtube_video"),
            ("alexa pause song", "control_youtube_playback"),
            ("alexa move song forward for 5 seconds", "control_youtube_playback"),
            ("alexa move song backward for 10 seconds", "control_youtube_playback"),
            ("hi alexa open WhatsApp and send hi to Karan", "send_whatsapp_message"),
            ("hello Alexa open WhatsApp and send hi to", "launch_application"),
            ("open WhatsApp and send hi", "launch_application"),
            ("open WhatsApp and send to Karan message Good Morning", "send_whatsapp_message"),
            ("open WhatsApp and send to Karan", "open_whatsapp_chat"),
            ("open WhatsApp", "launch_application"),
            ("hey alexa open Instagram and play the reel", "open_instagram_reels"),
            ("hello Alexa open Instagram and play the Rio", "open_instagram_reels"),
            ("open Instagram and play the real", "open_instagram_reels"),
            ("open Instagram and play the Re", "open_instagram_reels"),
            ("open reels", "open_instagram_reels"),
            ("play reels", "open_instagram_reels"),
            ("open Instagram and play the", "open_instagram_reels"),
            ("next reel", "control_instagram_reels"),
            ("next", "control_instagram_reels"),
            ("next read", "control_instagram_reels"),
            ("next wheel", "control_instagram_reels"),
            ("scroll down", "control_instagram_reels"),
            ("previous reel", "control_instagram_reels"),
            ("previous read", "control_instagram_reels"),
            ("previous", "control_instagram_reels"),
            ("scroll up", "control_instagram_reels"),
            ("pause reel", "control_instagram_reels"),
            ("stop reel", "control_instagram_reels"),
            ("pause the reel", "control_instagram_reels"),
            ("resume reel", "control_instagram_reels"),
            ("play reel", "open_instagram_reels"),
            ("auto scroll", "control_instagram_native_autoscroll"),
            ("turn on auto scroll", "control_instagram_native_autoscroll"),
            ("turn off auto scroll", "control_instagram_native_autoscroll"),
            ("enable auto scroll", "control_instagram_native_autoscroll"),
            ("disable auto scroll", "control_instagram_native_autoscroll"),
            ("like reel", "control_instagram_reels"),
            ("mute reel", "control_instagram_reels"),
        ]

        for query, expected_tool in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            print(f"[Wake + Command Match] '{query}' -> Tool: {expected_tool}")

    def test_04_forward_backward_controls(self):
        """Test forward and backward playback controls with exact seconds."""
        from agent_engine import agent_engine

        test_cases = [
            ("move song forward for 5 seconds", "control_youtube_playback", "5"),
            ("move song forward 10 seconds", "control_youtube_playback", "10"),
            ("move song backward for 5 seconds", "control_youtube_playback", "5"),
            ("move song backward 10 seconds", "control_youtube_playback", "10"),
            ("pause song", "control_youtube_playback", None),
            ("resume song", "control_youtube_playback", None),
            ("play the song", "control_youtube_playback", None),
            ("play the video", "control_youtube_playback", None),
            ("play video", "control_youtube_playback", None),
            ("play song", "control_youtube_playback", None),
            ("resume the song", "control_youtube_playback", None),
            ("resume the video", "control_youtube_playback", None),
            ("resume song", "control_youtube_playback", None),
            ("resume video", "control_youtube_playback", None),
            ("pause the song", "control_youtube_playback", None),
            ("pause the video", "control_youtube_playback", None),
            ("pause song", "control_youtube_playback", None),
            ("pause video", "control_youtube_playback", None),
            ("stop the video", "control_youtube_playback", None),
            ("stop the song", "control_youtube_playback", None),
            ("stop song", "control_youtube_playback", None),
            ("stop video", "control_youtube_playback", None),
        ]

        for query, expected_tool, expected_sec in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            if expected_sec:
                self.assertIn(f"{expected_sec} seconds", resp.response_text)
            print(f"[Playback Match] '{query}' -> Tool: {expected_tool}")

    def test_05_volume_controls(self):
        """Test accurate volume increase, decrease, set percentage, max, min, mute, unmute."""
        from agent_engine import agent_engine

        test_cases = [
            ("decrease the volume", "control_media_volume", "Decreased volume"),
            ("decrease volume", "control_media_volume", "Decreased volume"),
            ("lower the volume", "control_media_volume", "Decreased volume"),
            ("volume down", "control_media_volume", "Decreased volume"),
            ("increase the volume", "control_media_volume", "Increased volume"),
            ("increase volume", "control_media_volume", "Increased volume"),
            ("volume up", "control_media_volume", "Increased volume"),
            ("set volume to 50%", "control_media_volume", "Volume set to 50%"),
            ("increase volume to 80%", "control_media_volume", "Volume set to 80%"),
            ("set volume to max", "control_media_volume", "Volume set to Maximum"),
            ("mute", "control_media_volume", "Volume muted"),
            ("unmute", "control_media_volume", "Volume unmuted"),
        ]

        for query, expected_tool, expected_str in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            self.assertIn(expected_str.lower(), resp.response_text.lower())
            print(f"[Volume Match] '{query}' -> Tool: {expected_tool}, Output: {resp.response_text.strip()}")

    def test_06_brightness_controls(self):
        """Test accurate brightness increase, decrease, set percentage, max, min."""
        from agent_engine import agent_engine

        test_cases = [
            ("decrease the brightness", "control_screen_brightness", "Decreased brightness"),
            ("decrease brightness", "control_screen_brightness", "Decreased brightness"),
            ("lower the brightness", "control_screen_brightness", "Decreased brightness"),
            ("brightness down", "control_screen_brightness", "Decreased brightness"),
            ("dim the screen", "control_screen_brightness", "Decreased brightness"),
            ("increase the brightness", "control_screen_brightness", "Increased brightness"),
            ("increase brightness", "control_screen_brightness", "Increased brightness"),
            ("brightness up", "control_screen_brightness", "Increased brightness"),
            ("set brightness to 50%", "control_screen_brightness", "Brightness set to 50%"),
            ("increase brightness to 80%", "control_screen_brightness", "Brightness set to 80%"),
            ("set brightness to max", "control_screen_brightness", "Brightness set to Maximum"),
            ("set brightness to minimum", "control_screen_brightness", "Brightness set to Minimum"),
        ]

        for query, expected_tool, expected_str in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            self.assertIn(expected_str.lower(), resp.response_text.lower())
            print(f"[Brightness Match] '{query}' -> Tool: {expected_tool}, Output: {resp.response_text.strip()}")

    def test_07_youtube_extended_controls(self):
        """Test speed controls, quality settings, captions, theater, and miniplayer."""
        from agent_engine import agent_engine

        test_cases = [
            ("set speed to 1.5x", "control_youtube_playback", "1.5x"),
            ("set playback speed to 2x", "control_youtube_playback", "2"),
            ("play faster", "control_youtube_playback", "speed"),
            ("slow down the video", "control_youtube_playback", "speed"),
            ("set speed to normal", "control_youtube_playback", "normal"),
            ("turn on captions", "control_youtube_playback", "captions"),
            ("toggle subtitles", "control_youtube_playback", "subtitles"),
            ("open video settings", "control_youtube_playback", "settings"),
            ("change video quality", "control_youtube_playback", "settings"),
            ("theater mode", "control_youtube_playback", "theater"),
            ("mini player", "control_youtube_playback", "miniplayer"),
        ]

        for query, expected_tool, expected_str in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            self.assertIn(expected_str.lower(), resp.response_text.lower())
            print(f"[YouTube Feature Match] '{query}' -> Tool: {expected_tool}, Output: {resp.response_text.strip()}")

    def test_08_close_application_controls(self):
        """Test close WhatsApp, YouTube, Chrome, and general applications."""
        from agent_engine import agent_engine

        test_cases = [
            ("close WhatsApp", "close_whatsapp"),
            ("close whatsapp", "close_whatsapp"),
            ("close YouTube", "close_youtube"),
            ("close youtube", "close_youtube"),
            ("close the video", "close_youtube"),
            ("close Chrome", "close_application"),
            ("exit spotify", "close_application"),
            ("quit discord", "close_application"),
            ("kill notepad", "close_application"),
        ]

        for query, expected_tool in test_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertIn("Closed", resp.response_text)
            print(f"[Close App Match] '{query}' -> Output: {resp.response_text.strip()}")

    def test_09_native_instagram_autoscroll(self):
        """Test Instagram Native Auto-Scroll activation, deactivation, and clear reporting."""
        from agent_engine import agent_engine
        import platform_tools

        autoscroll_cases = [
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
        ]

        for query, expected_enable in autoscroll_cases:
            resp = agent_engine.offline_engine.evaluate(query)
            self.assertIsNotNone(resp, f"Query '{query}' failed to match")
            self.assertTrue(len(resp.tool_calls) > 0, f"No tool calls for '{query}'")
            self.assertEqual(resp.tool_calls[0].tool_name, "control_instagram_native_autoscroll")
            print(f"[Native AutoScroll Match] '{query}' -> Tool: {resp.tool_calls[0].tool_name}, Output: {resp.response_text.strip()}")

    def test_10_manual_reel_controls(self):
        """Test independent manual Reel controls (next, previous, pause, resume, like, mute)."""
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
            self.assertEqual(resp.tool_calls[0].tool_name, expected_tool)
            print(f"[Manual Reel Match] '{query}' -> Tool: {expected_tool}")

    def test_11_autoscroll_independence_and_no_background_threads(self):
        """Verify state independence and that no custom background auto-scroll threads exist."""
        import threading
        from agent_engine import agent_engine
        from platform_tools import platform_tools

        # Ensure no old timer worker attributes exist
        self.assertFalse(hasattr(platform_tools, "_autoscroll_thread"))
        self.assertFalse(hasattr(platform_tools, "start_reels_autoscroll"))

        # Verify state variables exist and are separate
        self.assertTrue(hasattr(platform_tools, "native_instagram_autoscroll_enabled"))
        self.assertTrue(hasattr(platform_tools, "reel_playback_paused"))

        # Execute manual commands and verify no auto-scroll thread is spawned
        agent_engine.offline_engine.evaluate("pause reel")
        self.assertTrue(platform_tools.reel_playback_paused)
        agent_engine.offline_engine.evaluate("resume reel")
        self.assertFalse(platform_tools.reel_playback_paused)

        active_thread_names = [t.name for t in threading.enumerate()]
        self.assertNotIn("Reels-AutoScroll", active_thread_names)
        print("[Decoupling & Thread Independence Verified] Zero auto-scroll background threads created.")


if __name__ == "__main__":
    unittest.main()
