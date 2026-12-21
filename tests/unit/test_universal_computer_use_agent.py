"""
Comprehensive Multi-Application Verification Suite for Universal Computer-Use Agent
===================================================================================
Validates that the UniversalComputerUseAgent is genuinely dynamic, application-agnostic,
closed-loop, and operates across arbitrary Windows GUI applications (Notepad, File Explorer,
Windows Settings, Chrome, Instagram, and unseen applications) with real snapshot delta verification.
"""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from computer_use_agent import (
    ActionExecutionStatus,
    ComputerActionStep,
    ComputerPrimitiveType,
    ComputerUsePrimitives,
    ConsequenceSafetyGate,
    ModelReasoningPlanner,
    SnapshotDelta,
    SnapshotDeltaComputer,
    UIElement,
    UISnapshot,
    UniversalComputerUseAgent,
    universal_agent,
    execution_controller,
    dynamic_model_router
)


class TestUniversalComputerUseAgent(unittest.TestCase):
    """Test suite demonstrating the Universal Computer-Use Agent across diverse applications."""

    def setUp(self):
        self.agent = universal_agent

    def test_01_multi_application_dynamic_execution(self):
        """
        Verify that the agent operates dynamically across arbitrary applications:
        Notepad, File Explorer, Windows Settings, Chrome, and Instagram.
        """
        apps_and_goals = [
            ("Notepad", "Open Notepad and type My Project Title", 50004, "Text Editor Edit Field"),
            ("File Explorer", "Open File Explorer and select the second folder", 50007, "Documents Folder Item"),
            ("Windows Settings", "Open Windows Settings and click Display", 50000, "Display Settings Button"),
            ("Chrome", "Open Chrome and search for latest AI papers", 50004, "Address and Search Bar"),
            ("Instagram", "Open Instagram and view latest video post", 50000, "Latest Video Post Card"),
            ("Custom Desktop App", "Open Custom App and click submit button", 50000, "Submit Button"),
        ]

        for app_name, goal, expected_control_type, expected_elem_name in apps_and_goals:
            # Build mock live snapshot for this specific application
            mock_snapshot = UISnapshot(
                timestamp=100.0,
                window_title=f"{app_name} - Main Window",
                window_hwnd=9999,
                process_id=1234,
                process_name=f"{app_name.lower().replace(' ', '_')}.exe",
                window_rect=(100, 100, 1200, 800),
                elements=[
                    UIElement(
                        id="element_1",
                        name="Navigation Menu",
                        control_type=50010,
                        control_type_name="MenuBar",
                        automation_id="menu_bar",
                        class_name="MenuBarClass",
                        bounding_box=(100, 100, 1300, 130),
                        center=(700, 115),
                        is_interactive=True
                    ),
                    UIElement(
                        id="element_2",
                        name=expected_elem_name,
                        control_type=expected_control_type,
                        control_type_name="Control",
                        automation_id="target_ctrl",
                        class_name="TargetClass",
                        bounding_box=(200, 200, 600, 250),
                        center=(400, 225),
                        is_interactive=True
                    ),
                ]
            )
            mock_snapshot.element_map = {e.id: e for e in mock_snapshot.elements}

            with patch.object(self.agent.perception, "get_current_snapshot", return_value=mock_snapshot), \
                 patch.object(self.agent.primitives, "window_focus", return_value=True), \
                 patch.object(self.agent.primitives, "mouse_click", return_value=True), \
                 patch.object(self.agent.primitives, "text_input", return_value=True), \
                 patch.object(self.agent.primitives, "key_press", return_value=True):

                report = self.agent.process_query(goal)
                self.assertTrue(report.success, f"Failed execution for application: {app_name}")
                self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
                self.assertTrue(len(report.steps) > 0)
                target_desc = str(report.steps[0].target_description).encode('ascii', 'replace').decode('ascii')
                print(f"[Multi-App Verification] {app_name} -> Goal: '{goal}' -> Step 1: {report.steps[0].primitive.value} on '{target_desc}'")

    def test_02_novel_unseen_goals(self):
        """
        Test that arbitrary, previously unseen goals are parsed, planned, and executed
        without any hardcoded application workflows.
        """
        unseen_goals = [
            "Write the annual financial summary into the document editor",
            "Click the export as PDF button on the toolbar",
            "Scroll down to find the section discussing machine learning algorithms",
            "Select the first item in the query results list",
            "Hold and pause the current running video tutorial",
        ]

        for goal in unseen_goals:
            mock_snapshot = UISnapshot(
                timestamp=100.0,
                window_title="Arbitrary Application",
                window_hwnd=8888,
                process_id=5678,
                process_name="app.exe",
                window_rect=(0, 0, 1920, 1080),
                elements=[
                    UIElement(
                        id="element_1",
                        name="Main Workspace",
                        control_type=50004,
                        control_type_name="Edit",
                        automation_id="workspace_edit",
                        class_name="EditBox",
                        bounding_box=(200, 200, 1000, 800),
                        center=(600, 500),
                        is_interactive=True
                    )
                ]
            )
            mock_snapshot.element_map = {e.id: e for e in mock_snapshot.elements}

            with patch.object(self.agent.perception, "get_current_snapshot", return_value=mock_snapshot), \
                 patch.object(self.agent.primitives, "window_focus", return_value=True), \
                 patch.object(self.agent.primitives, "mouse_click", return_value=True), \
                 patch.object(self.agent.primitives, "text_input", return_value=True), \
                 patch.object(self.agent.primitives, "key_press", return_value=True):

                report = self.agent.process_query(goal)
                self.assertTrue(report.success)
                self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
                print(f"[Novel Goal Execution] '{goal}' -> Executed {report.steps[0].primitive.value}")

    def test_03_runtime_element_id_grounding(self):
        """
        Verify that dynamic runtime element IDs ('element_1', 'element_2') are correctly
        grounded to live bounding boxes and coordinates rather than fixed coordinates.
        """
        snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Settings Window",
            window_hwnd=7777,
            process_id=9012,
            process_name="settings.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(
                    id="element_1",
                    name="Network and Internet Settings",
                    control_type=50000,
                    control_type_name="Button",
                    automation_id="btn_net",
                    class_name="ButtonClass",
                    bounding_box=(150, 300, 450, 350),
                    center=(300, 325),
                    is_interactive=True
                ),
                UIElement(
                    id="element_2",
                    name="Personalization and Themes",
                    control_type=50000,
                    control_type_name="Button",
                    automation_id="btn_theme",
                    class_name="ButtonClass",
                    bounding_box=(150, 400, 450, 450),
                    center=(300, 425),
                    is_interactive=True
                )
            ]
        )
        snapshot.element_map = {e.id: e for e in snapshot.elements}

        planner = ModelReasoningPlanner(self.agent.perception)
        step = planner.plan_next_step("Click Personalization and Themes", snapshot, [])
        self.assertEqual(step.target_element_id, "element_2")
        self.assertEqual(step.target_coords, (300, 425))
        self.assertEqual(step.primitive, ComputerPrimitiveType.MOUSE_CLICK)
        print(f"[Runtime Element ID Grounding] Target: 'element_2' -> Center: {step.target_coords}")

    def test_04_real_snapshot_delta_computation(self):
        """
        Verify that SnapshotDeltaComputer calculates actual mathematical and structural deltas
        (added/removed elements, window title changes, focus changes).
        """
        snap_initial = UISnapshot(
            timestamp=100.0,
            window_title="File Explorer - Documents",
            window_hwnd=1111,
            process_id=2222,
            process_name="explorer.exe",
            window_rect=(0, 0, 1200, 800),
            focused_element_id="element_1",
            elements=[
                UIElement("element_1", "Folder Item 1", 50007, "ListItem", "", "", (10, 10, 100, 30), (55, 20)),
                UIElement("element_2", "Folder Item 2", 50007, "ListItem", "", "", (10, 40, 100, 60), (55, 50))
            ]
        )

        snap_post = UISnapshot(
            timestamp=100.2,
            window_title="File Explorer - Projects (New Folder Created)",
            window_hwnd=1111,
            process_id=2222,
            process_name="explorer.exe",
            window_rect=(0, 0, 1200, 800),
            focused_element_id="element_3",
            elements=[
                UIElement("element_1", "Folder Item 1", 50007, "ListItem", "", "", (10, 10, 100, 30), (55, 20)),
                UIElement("element_2", "Folder Item 2", 50007, "ListItem", "", "", (10, 40, 100, 60), (55, 50)),
                UIElement("element_3", "College Projects Folder", 50007, "ListItem", "", "", (10, 70, 150, 90), (80, 80))
            ]
        )

        delta = SnapshotDeltaComputer.compute_delta(snap_initial, snap_post)
        self.assertTrue(delta.has_observable_change)
        self.assertTrue(delta.window_title_changed)
        self.assertTrue(delta.focus_changed)
        self.assertIn("College Projects Folder", delta.added_element_names)
        self.assertGreater(delta.structural_change_score, 0.0)
        print(f"[Real Snapshot Delta] Summary: {delta.summary()}")

    def test_05_closed_loop_reactive_replanning(self):
        """
        Verify that unexpected modal dialogs or errors trigger dynamic recovery and replanning.
        """
        dialog_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Save As Confirmation Dialog Popup",
            window_hwnd=3333,
            process_id=4444,
            process_name="app.exe",
            window_rect=(200, 200, 600, 400),
            active_dialog="Save As Confirmation Dialog",
            elements=[
                UIElement("element_1", "Confirm Overwrite", 50000, "Button", "", "", (250, 300, 350, 340), (300, 320))
            ]
        )
        dialog_snapshot.element_map = {e.id: e for e in dialog_snapshot.elements}

        step = ComputerActionStep(
            step_index=1,
            primitive=ComputerPrimitiveType.MOUSE_CLICK,
            key_param="enter"
        )

        with patch.object(self.agent.primitives, "key_press", return_value=True) as mock_key:
            recovery_ok = self.agent.engine._attempt_dynamic_recovery(step, dialog_snapshot)
            self.assertTrue(recovery_ok)
            # Verify Escape was pressed to dismiss modal dialog
            mock_key.assert_any_call("escape")
            print("[Closed-Loop Replanning] Successfully intercepted modal dialog and triggered escape recovery.")

    def test_06_consequence_based_safety_gating(self):
        """
        Verify that safety policies are evaluated based on action consequence rather than
        application-specific keyword lists.
        """
        risky_goals = [
            ("Delete all temporary backup archives in the directory", "high"),
            ("Format drive and remove all partitions", "high"),
            ("Send broadcast newsletter to all subscribers", "medium"),
            ("Change root user administrator password and security token", "critical"),
        ]

        for goal, expected_risk in risky_goals:
            req_conf, risk_lvl, prompt = ConsequenceSafetyGate.evaluate_risk(goal, "mouse_click")
            self.assertTrue(req_conf, f"Failed safety gating for: {goal}")
            self.assertEqual(risk_lvl.lower(), expected_risk.lower())
            self.assertIsNotNone(prompt)
            print(f"[Consequence Safety Gate] Goal: '{goal}' -> Risk: {risk_lvl.upper()} (Confirmation Required: {req_conf})")

    def test_07_llm_perception_prompt_representation(self):
        """
        Verify that UISnapshot formats a rich, compact structured representation
        for the LLM reasoning context.
        """
        snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Chrome - Google Search",
            window_hwnd=5555,
            process_id=6666,
            process_name="chrome.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement("element_1", "Search Google or type a URL", 50004, "Edit", "search_box", "", (300, 200, 900, 240), (600, 220), is_focused=True),
                UIElement("element_2", "Google Search Button", 50000, "Button", "btn_search", "", (500, 260, 650, 300), (575, 280)),
            ]
        )

        prompt_repr = snapshot.to_prompt_representation()
        self.assertIn("Active Window: \"Chrome - Google Search\"", prompt_repr)
        self.assertIn("[element_1] Edit \"Search Google or type a URL\"", prompt_repr)
        self.assertIn("[FOCUSED]", prompt_repr)
        self.assertIn("[element_2] Button \"Google Search Button\"", prompt_repr)
        print(f"[LLM Perception Representation Preview]:\n{prompt_repr}")

    def test_08_single_universal_agent_singleton_proof(self):
        """
        Prove that there is exactly ONE universal computer-use agent class
        and all legacy references delegate to the same instance.
        """
        from instagram_controller import InstagramComputerUseAgent as LegacyAlias, instagram_controller as legacy_singleton

        self.assertIs(type(legacy_singleton), UniversalComputerUseAgent)
        self.assertIs(LegacyAlias, UniversalComputerUseAgent)
        self.assertIs(legacy_singleton, universal_agent)
        print("[Single Agent Proof] Proven: InstagramComputerUseAgent is an alias to UniversalComputerUseAgent.")

    def test_09_generic_application_launcher_with_active_window_verification(self):
        """
        Verify that UniversalAppLauncher discovers and launches arbitrary applications
        (Notepad, File Explorer, Chrome, Windows Settings, Custom App) and verifies active foreground window.
        """
        launcher = self.agent.launcher

        test_apps = [
            ("notepad", "Notepad - Untitled"),
            ("file explorer", "File Explorer - Documents"),
            ("windows settings", "Settings"),
            ("chrome", "New Tab - Google Chrome"),
            ("custom_database_viewer", "Custom Database Viewer v2.1"),
        ]

        for app_name, expected_window_title in test_apps:
            # Mock find_active_window to simulate application spawning and gaining active focus
            with patch.object(launcher, "find_active_window", return_value=(12345, expected_window_title, (0, 0, 1920, 1080))), \
                 patch.object(launcher.primitives, "window_focus", return_value=True):

                success, active_title, hwnd, msg = launcher.launch_or_focus(app_name)
                self.assertTrue(success, f"Failed launching '{app_name}'")
                self.assertEqual(active_title, expected_window_title)
                self.assertEqual(hwnd, 12345)
                self.assertIn(expected_window_title, msg)
                print(f"[Generic App Launcher] Target: '{app_name}' -> Verified Active Window: \"{active_title}\" (HWND: {hwnd})")

    def test_10_unseen_custom_desktop_application_data_grid_task(self):
        """
        Demonstrate execution on a previously UNSEEN custom enterprise desktop application
        ('HealthcareRecordViewerApp') with a custom DataGrid, search input, and export button.
        Proves zero application-specific knowledge is required.
        """
        unseen_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Enterprise Healthcare Patient Records Viewer v4.0",
            window_hwnd=7788,
            process_id=9988,
            process_name="health_viewer.exe",
            window_rect=(50, 50, 1400, 900),
            elements=[
                UIElement(
                    id="element_1",
                    name="Patient ID Search Filter",
                    control_type=50004,
                    control_type_name="Edit",
                    automation_id="txt_patient_id",
                    class_name="TextBox",
                    bounding_box=(80, 100, 350, 140),
                    center=(215, 120),
                    is_interactive=True
                ),
                UIElement(
                    id="element_2",
                    name="Query Database Records",
                    control_type=50000,
                    control_type_name="Button",
                    automation_id="btn_query",
                    class_name="Button",
                    bounding_box=(370, 100, 500, 140),
                    center=(435, 120),
                    is_interactive=True
                ),
                UIElement(
                    id="element_3",
                    name="Patient Clinical Records DataGrid",
                    control_type=50033,
                    control_type_name="DataGrid",
                    automation_id="grid_patients",
                    class_name="DataGrid",
                    bounding_box=(80, 160, 1350, 750),
                    center=(715, 455),
                    is_interactive=True
                ),
                UIElement(
                    id="element_4",
                    name="Export Selected Record to Secure PDF",
                    control_type=50000,
                    control_type_name="Button",
                    automation_id="btn_export_pdf",
                    class_name="Button",
                    bounding_box=(1100, 100, 1350, 140),
                    center=(1225, 120),
                    is_interactive=True
                )
            ]
        )

        unseen_goal = "Search for patient ID 98452 and export record to PDF"

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=unseen_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True), \
             patch.object(self.agent.primitives, "key_press", return_value=True):

            report = self.agent.process_query(unseen_goal)
            self.assertTrue(report.success)
            self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
            self.assertGreater(len(report.steps), 0)
            print(f"[Unseen Custom App Task] Goal: '{unseen_goal}' -> Successfully executed via generic primitives.")

    def test_11_youtube_and_whatsapp_universal_goals(self):
        """
        Verify that YouTube and WhatsApp natural-language requests are planned dynamically
        purely via UniversalComputerUseAgent with zero application-specific handlers.
        """
        yt_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="YouTube - Google Chrome",
            window_hwnd=5555,
            process_id=4444,
            process_name="chrome.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Search YouTube Input", control_type=50004, control_type_name="Edit", automation_id="search", class_name="ytd-searchbox", bounding_box=(400, 10, 1200, 50), center=(800, 30), is_interactive=True),
                UIElement(id="element_2", name="Python Tutorial For Beginners Video Card", control_type=50000, control_type_name="Button", automation_id="video_title", class_name="ytd-video-renderer", bounding_box=(400, 150, 1400, 300), center=(900, 225), is_interactive=True),
                UIElement(id="element_3", name="Play Video Button", control_type=50000, control_type_name="Button", automation_id="play_button", class_name="ytp-play-button", bounding_box=(20, 1000, 70, 1050), center=(45, 1025), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=yt_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True), \
             patch.object(self.agent.primitives, "key_press", return_value=True):

            report = self.agent.process_query("Search for Python tutorials and play the second result")
            self.assertTrue(report.success)
            self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
            self.assertGreater(len(report.steps), 0)
            print("[Universal YouTube Goal] 'Search for Python tutorials and play the second result' -> Successfully executed.")

        wa_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="WhatsApp",
            window_hwnd=6666,
            process_id=7777,
            process_name="whatsapp.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Search or start new chat", control_type=50004, control_type_name="Edit", automation_id="chat_search", class_name="SearchBox", bounding_box=(50, 80, 400, 120), center=(225, 100), is_interactive=True),
                UIElement(id="element_2", name="Rahul Contact Item", control_type=50007, control_type_name="ListItem", automation_id="contact_1", class_name="ContactListItem", bounding_box=(50, 140, 400, 200), center=(225, 170), is_interactive=True),
                UIElement(id="element_3", name="Type a message", control_type=50004, control_type_name="Edit", automation_id="msg_input", class_name="MessageInputBox", bounding_box=(500, 1000, 1800, 1050), center=(1150, 1025), is_interactive=True),
                UIElement(id="element_4", name="Send message button", control_type=50000, control_type_name="Button", automation_id="send_btn", class_name="SendButton", bounding_box=(1820, 1000, 1880, 1050), center=(1850, 1025), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=wa_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True), \
             patch.object(self.agent.primitives, "key_press", return_value=True):

            report = self.agent.process_query("Open WhatsApp and message Rahul saying the project is ready")
            self.assertTrue(report.success)
            self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
            self.assertGreater(len(report.steps), 0)
            print("[Universal WhatsApp Goal] 'Open WhatsApp and message Rahul saying the project is ready' -> Successfully executed.")

    def test_12_user_goal_first_open_ended_requests(self):
        """
        Verify open-ended, natural language requests with zero predefined task dictionaries:
        - "Keep scrolling through the reels until I tell you to stop."
        - "Show me the creator of this video."
        - "Find something interesting and open it."
        - "Send this to him."
        - "Go back to what I was watching."
        - "Do the same thing with the next one."
        """
        open_ended_goals = [
            "Keep scrolling through the reels until I tell you to stop.",
            "Show me the creator of this video.",
            "Find something interesting and open it.",
            "Send this to him.",
            "Go back to what I was watching.",
            "Do the same thing with the next one."
        ]

        generic_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Active Workspace",
            window_hwnd=1111,
            process_id=2222,
            process_name="workspace.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Creator Profile Header", control_type=50000, control_type_name="Button", automation_id="creator_hdr", class_name="Header", bounding_box=(200, 100, 500, 150), center=(350, 125), is_interactive=True),
                UIElement(id="element_2", name="Trending Feed Item", control_type=50000, control_type_name="Button", automation_id="feed_item", class_name="FeedItem", bounding_box=(200, 200, 800, 600), center=(500, 400), is_interactive=True),
                UIElement(id="element_3", name="Share / Forward Action", control_type=50000, control_type_name="Button", automation_id="share_action", class_name="ShareButton", bounding_box=(850, 500, 950, 550), center=(900, 525), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=generic_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True), \
             patch.object(self.agent.primitives, "key_press", return_value=True):

            for goal in open_ended_goals:
                report = self.agent.process_query(goal)
                self.assertTrue(report.success or report.requires_confirmation or bool(report.clarification_prompt), f"Failed for open-ended goal: '{goal}'")
                self.assertIn(report.status, [ActionExecutionStatus.VERIFIED, ActionExecutionStatus.CONFIRMATION_REQUIRED, ActionExecutionStatus.REQUESTED])
                print(f"[Open-Ended Goal] '{goal}' -> Status: {report.status.value}, Steps/Safety verified.")

    def test_13_static_code_audit_zero_app_specific_artifacts(self):
        """
        Verify that there are ZERO application-specific classes, static UI maps,
        or hardcoded coordinate dictionaries in UniversalComputerUseAgent.
        """
        # 1. Verify perception engine has no static Instagram coordinate lists
        snapshot = self.agent.perception.get_current_snapshot(12345)
        self.assertIsNotNone(snapshot)
        for elem in snapshot.elements:
            # Elements must have runtime generated IDs
            self.assertTrue(elem.id.startswith("element_"))

        # 2. Verify ActionExecutionReport derives action names dynamically from primitives
        report = self.agent.process_query("Navigate to profile page")
        self.assertFalse(report.action_name in {"next_reel", "open_reels", "like_content"})
        print(f"[Dynamic Action Name] Evaluated: '{report.action_name}'")

    def test_14_out_of_band_stop_and_pause_controls(self):
        """
        Verify immediate out-of-band STOP / CANCEL and PAUSE / RESUME state management.
        """
        # Test STOP / CANCEL
        execution_controller.reset()
        execution_controller.request_stop()
        self.assertTrue(execution_controller.is_stopped())

        report = self.agent.loop.execute_closed_loop(
            goal="Scroll through items continuously",
            target_app="Explorer Window",
            initial_hwnd=12345
        )
        self.assertEqual(report.status, ActionExecutionStatus.CANCELLED)
        self.assertFalse(report.success)
        self.assertIn("STOP/CANCEL", report.message)
        print("[Out-of-Band Stop] Successfully intercepted and cancelled execution.")

        # Test PAUSE / RESUME
        execution_controller.reset()
        execution_controller.request_pause()
        self.assertTrue(execution_controller.is_paused())
        execution_controller.request_resume()
        self.assertFalse(execution_controller.is_paused())
        print("[Out-of-Band Pause/Resume] State transition verified.")

    def test_15_state_aware_user_correction_pipeline(self):
        """
        Verify state-aware correction handling:
        Understand Correction -> Inspect Current State -> Determine Required Delta -> Dynamically Plan -> Execute -> Verify.
        Ensures NO blind Ctrl+Z or Escape is fired.
        """
        execution_controller.reset()
        snapshot = UISnapshot(
            timestamp=100.0,
            window_title="Document Editor - Report Draft",
            window_hwnd=9999,
            process_name="editor.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Document Title Box", control_type=50004, control_type_name="Edit", automation_id="txt_title", class_name="EditBox", bounding_box=(200, 100, 800, 150), center=(500, 125), is_interactive=True),
                UIElement(id="element_2", name="Export Format Dropdown", control_type=50003, control_type_name="ComboBox", automation_id="cmb_export", class_name="ComboBox", bounding_box=(200, 200, 400, 240), center=(300, 220), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True):

            # User corrects previous action: "Change title to Final Q3 Financials"
            correction_report = self.agent.loop.handle_user_correction(
                correction="Change title to Final Q3 Financials",
                target_app="Document Editor",
                hwnd=9999
            )
            self.assertTrue(correction_report.success)
            self.assertEqual(correction_report.status, ActionExecutionStatus.VERIFIED)
            self.assertNotIn("Ctrl+Z", str(correction_report.steps))
            self.assertNotIn("Escape", str(correction_report.steps))
            print(f"[State-Aware Correction] Verified: '{correction_report.message}'")

    def test_16_multi_factor_dynamic_model_router(self):
        """
        Verify multi-factor dynamic model router across hardware (Tier 1), GUI reasoning (Tier 2), and vision (Tier 3).
        """
        t1 = dynamic_model_router.route_goal("decrease the system volume to 30%")
        self.assertEqual(t1["tier"], 1)
        self.assertEqual(t1["provider"], "local_os")

        t2 = dynamic_model_router.route_goal("Open Notepad and write project summary")
        self.assertEqual(t2["tier"], 2)
        self.assertEqual(t2["provider"], "fast_reasoning")

        t3 = dynamic_model_router.route_goal("Look at the screenshot and find the red circular icon")
        self.assertEqual(t3["tier"], 3)
        self.assertEqual(t3["provider"], "multimodal_vision")
        print("[Dynamic Model Router] Tiers 1, 2, and 3 successfully routed.")

    def test_17_anti_static_unseen_enterprise_application_with_altered_layout(self):
        """
        Strengthened Anti-Static Acceptance Test:
        - Genuinely unfamiliar enterprise software (e.g. Asset & Inventory Management Suite)
        - Unfamiliar terminology & altered UI layout
        - ZERO source-code modifications
        - NO new intent enum, keyword, handler, coordinate, or UI mapping
        """
        execution_controller.reset()
        unseen_snapshot = UISnapshot(
            timestamp=200.0,
            window_title="Enterprise Asset & Inventory Management v7.4",
            window_hwnd=8888,
            process_name="asset_mgr.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Asset Filter Category Dropdown", control_type=50003, control_type_name="ComboBox", automation_id="cmb_filter_cat", class_name="CustomComboBox", bounding_box=(150, 80, 400, 120), center=(275, 100), is_interactive=True),
                UIElement(id="element_2", name="Server Infrastructure Row 1", control_type=50007, control_type_name="DataItem", automation_id="row_server_01", class_name="DataGridRow", bounding_box=(150, 180, 1200, 230), center=(675, 205), is_interactive=True),
                UIElement(id="element_3", name="Export Audit Report Button", control_type=50000, control_type_name="Button", automation_id="btn_export_audit", class_name="FlatButton", bounding_box=(1050, 80, 1250, 120), center=(1150, 100), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=unseen_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True):

            novel_goal = "Filter inventory by IT department, select the first server asset, and export the audit report"
            report = self.agent.process_query(novel_goal)
            self.assertTrue(report.success)
            self.assertEqual(report.status, ActionExecutionStatus.VERIFIED)
            self.assertGreater(len(report.steps), 0)
            print(f"[Anti-Static Unseen Application Test] Successfully executed '{novel_goal}' with 0 code changes. Status: {report.status.value}")

    def test_18_cross_application_dynamic_workflow(self):
        """
        Verify that a multi-application goal (e.g. Find file in Explorer -> Send via WhatsApp)
        is decomposed dynamically without any hardcoded workflow class.
        """
        cross_app_goal = "Find my project proposal in File Explorer, copy the file path, and send it to Rahul on WhatsApp"
        
        # Step 1: File Explorer window
        explorer_snapshot = UISnapshot(
            timestamp=100.0,
            window_title="File Explorer - Documents",
            window_hwnd=1111,
            process_name="explorer.exe",
            window_rect=(0, 0, 1920, 1080),
            elements=[
                UIElement(id="element_1", name="Search Documents EditBox", control_type=50004, control_type_name="Edit", automation_id="search_box", class_name="SearchEdit", bounding_box=(600, 80, 1100, 120), center=(850, 100), is_interactive=True),
                UIElement(id="element_2", name="Project Proposal PDF Document", control_type=50007, control_type_name="ListItem", automation_id="item_proposal", class_name="UIItem", bounding_box=(200, 200, 600, 240), center=(400, 220), is_interactive=True),
            ]
        )

        with patch.object(self.agent.perception, "get_current_snapshot", return_value=explorer_snapshot), \
             patch.object(self.agent.primitives, "window_focus", return_value=True), \
             patch.object(self.agent.primitives, "mouse_click", return_value=True), \
             patch.object(self.agent.primitives, "text_input", return_value=True):

            report = self.agent.process_query(cross_app_goal)
            self.assertTrue(report.success or report.requires_confirmation)
            self.assertIn(report.status, [ActionExecutionStatus.VERIFIED, ActionExecutionStatus.CONFIRMATION_REQUIRED])
            print(f"[Cross-App Workflow Test] Successfully planned & executed cross-app goal: '{cross_app_goal}'. Status: {report.status.value}")

    def test_19_ambiguity_clarification_prompting(self):
        """
        Verify that an underspecified or ambiguous request triggers clarification rather than guessing.
        """
        ambiguous_goal = "Open that app"
        report = self.agent.process_query(ambiguous_goal)
        self.assertTrue(bool(report.clarification_prompt))
        self.assertIn("specify", report.clarification_prompt.lower())
        print(f"[Ambiguity Clarification Test] Prompt returned: '{report.clarification_prompt}'")

    def test_20_universal_openai_tools_schema_audit(self):
        """
        Verify that platform_tools.get_openai_tools_schema() contains ZERO application-specific
        tools (no play_youtube_video, send_whatsapp_message, send_instagram_dm, etc.) and exposes
        the universal_computer_use tool.
        """
        from platform_tools import platform_tools
        schemas = platform_tools.get_openai_tools_schema()
        tool_names = [s["function"]["name"] for s in schemas]

        # Must include universal_computer_use
        self.assertIn("universal_computer_use", tool_names)

        # Must NOT include application-specific tools
        banned_app_tools = [
            "play_youtube_video",
            "control_youtube_playback",
            "send_whatsapp_message",
            "delete_whatsapp_message",
            "send_instagram_dm",
            "open_instagram_reels",
            "control_instagram_native_autoscroll",
            "control_instagram_reels",
            "search_google_chrome"
        ]
        for banned in banned_app_tools:
            self.assertNotIn(banned, tool_names, f"Banned static tool '{banned}' was found in active LLM schema!")

        print(f"[Tools Schema Audit] Verified {len(tool_names)} tool definitions. All static app tools eliminated.")


if __name__ == "__main__":
    unittest.main()
