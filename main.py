"""
Universal Agentic Personal AI Assistant
Pure Voice & Text Interface with Native Device Automation and Multi-Provider Intelligence.
Includes Granular App Feature Permission Controls for WhatsApp and Instagram.
"""

import math
import os
import re
import sys
from typing import Any, Dict, List, Optional

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from PySide6.QtCore import (
    QEasingCurve,
    QObject,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    QThread,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtGui import (
    QBrush,
    QColor,
    QCursor,
    QFont,
    QIcon,
    QKeyEvent,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSlider,
    QSplitter,
    QStackedWidget,
    QStyle,
    QTabWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from agent_engine import AgentResponse, agent_engine
from config import config
from guardrails import guardrail_manager
from platform_tools import ToolExecutionResult
from voice_engine import voice_manager
import threading


# =============================================================================
# WORKER THREAD FOR ASYNCHRONOUS AGENT QUERY PROCESSING
# =============================================================================

class AgentWorker(QObject):
    """Processes queries on a background thread so UI stays fluid."""
    finished = Signal(object)  # Emits AgentResponse
    error = Signal(str)

    def __init__(self, query: str):
        super().__init__()
        self.query = query

    @Slot()
    def run(self):
        try:
            try:
                print(f"[AgentWorker] Processing query: '{self.query}'")
            except Exception:
                pass
            response = agent_engine.process_query(self.query)
            try:
                safe_txt = (response.response_text or "").encode("ascii", "replace").decode("ascii")
                print(f"[AgentWorker] Emitting finished response: '{safe_txt[:30]}...'")
            except Exception:
                pass
            self.finished.emit(response)
        except Exception as e:
            try:
                print(f"[AgentWorker Error] {e}")
            except Exception:
                pass
            self.error.emit(str(e))


# =============================================================================
# GLOWING PULSE / VOICE ORB WIDGET
# =============================================================================

class GlowingVoiceOrb(QWidget):
    """
    Dynamic glowing orb that pulses in real-time according to assistant state:
    - IDLE: Subtle slow glow
    - LISTENING: Rapid pulsing emerald wave
    - PROCESSING: Cyber cyan oscillation
    - SPEAKING: Violet / Indigo rhythmic breath
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(70, 70)
        self._phase = 0.0
        self._state = "idle"

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_animation)
        self._timer.start(30)  # ~33 FPS

    def set_state(self, state: str):
        if self._state != state:
            self._state = state
            self.update()

    def _update_animation(self):
        speed = 0.05
        if self._state == "listening":
            speed = 0.15
        elif self._state == "processing":
            speed = 0.12
        elif self._state == "speaking":
            speed = 0.10

        self._phase += speed
        if self._phase > 2 * math.pi:
            self._phase -= 2 * math.pi
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        center_x = self.width() / 2.0
        center_y = self.height() / 2.0
        pulse = math.sin(self._phase) * 0.15 + 0.85

        if self._state == "listening":
            primary_color = QColor(16, 185, 129, 230)   # Emerald
            glow_color = QColor(16, 185, 129, 60)
            core_color = QColor(52, 211, 153, 255)
        elif self._state == "processing":
            primary_color = QColor(6, 182, 212, 230)    # Cyan
            glow_color = QColor(6, 182, 212, 60)
            core_color = QColor(103, 232, 249, 255)
        elif self._state == "speaking":
            primary_color = QColor(147, 51, 234, 230)   # Violet / Indigo
            glow_color = QColor(147, 51, 234, 60)
            core_color = QColor(192, 132, 252, 255)
        else:  # IDLE
            primary_color = QColor(99, 102, 241, 180)   # Indigo
            glow_color = QColor(99, 102, 241, 35)
            core_color = QColor(129, 140, 248, 220)

        outer_radius = 28 * pulse
        radial_grad = QRadialGradient(center_x, center_y, outer_radius)
        radial_grad.setColorAt(0.0, glow_color)
        radial_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(radial_grad))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(center_x - outer_radius, center_y - outer_radius, outer_radius * 2, outer_radius * 2))

        mid_radius = 18 * (0.95 + 0.05 * math.sin(self._phase * 2))
        painter.setPen(QPen(primary_color, 2.5))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QRectF(center_x - mid_radius, center_y - mid_radius, mid_radius * 2, mid_radius * 2))

        core_radius = 11 * pulse
        core_grad = QRadialGradient(center_x - 2, center_y - 2, core_radius)
        core_grad.setColorAt(0.0, core_color)
        core_grad.setColorAt(1.0, primary_color)
        painter.setBrush(QBrush(core_grad))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(center_x - core_radius, center_y - core_radius, core_radius * 2, core_radius * 2))


# =============================================================================
# MESSAGE CHAT BUBBLES & CARDS
# =============================================================================

class MessageCard(QFrame):
    """Styled bubble for user and assistant messages with tool badges."""

    def __init__(self, text: str, is_user: bool, tool_calls: Optional[List[ToolExecutionResult]] = None, provider: str = "", parent=None):
        super().__init__(parent)
        self.is_user = is_user
        self.setObjectName("UserBubble" if is_user else "AssistantBubble")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(8)

        # Header Info (Role + Timestamp / Provider)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)

        sender_label = QLabel("YOU" if is_user else f"ASSISTANT ({provider.upper() if provider else 'AI'})")
        sender_label.setStyleSheet(
            "font-size: 11px; font-weight: 700; color: #818CF8; letter-spacing: 1px;"
            if is_user else
            "font-size: 11px; font-weight: 700; color: #34D399; letter-spacing: 1px;"
        )
        header_layout.addWidget(sender_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Tool Execution Badges
        if tool_calls:
            for tool in tool_calls:
                badge = QFrame()
                badge.setStyleSheet(
                    "background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.35); "
                    "border-radius: 6px; padding: 4px 8px;"
                    if tool.success else
                    "background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.35); "
                    "border-radius: 6px; padding: 4px 8px;"
                )
                badge_layout = QHBoxLayout(badge)
                badge_layout.setContentsMargins(4, 2, 4, 2)
                icon = "⚡" if tool.success else "⚠️"
                t_label = QLabel(f"{icon} <b>{tool.tool_name}</b>: {tool.output.splitlines()[0] if tool.output else 'Done'}")
                t_label.setStyleSheet("font-size: 12px; color: #A7F3D0;" if tool.success else "font-size: 12px; color: #FCA5A5;")
                t_label.setWordWrap(True)
                badge_layout.addWidget(t_label)
                layout.addWidget(badge)

        # Message Content
        content_label = QLabel(text)
        content_label.setWordWrap(True)
        content_label.setTextFormat(Qt.MarkdownText)
        content_label.setOpenExternalLinks(True)
        content_label.setStyleSheet(
            "font-size: 13.5px; color: #F1F5F9; line-height: 1.5;"
            if is_user else
            "font-size: 13.5px; color: #E2E8F0; line-height: 1.5;"
        )
        layout.addWidget(content_label)


# =============================================================================
# SETTINGS & APP FEATURE PERMISSIONS MODAL
# =============================================================================

class SettingsDialog(QDialog):
    """
    Settings Modal with Granular App Feature Permission Controls for WhatsApp & Instagram.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Assistant Settings & App Feature Permissions")
        self.resize(640, 580)
        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
                color: #F8FAFC;
            }
            QTabWidget::pane {
                border: 1px solid #334155;
                background: #1E293B;
                border-radius: 8px;
            }
            QTabBar::tab {
                background: #0F172A;
                color: #94A3B8;
                padding: 10px 20px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-weight: 600;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background: #1E293B;
                color: #818CF8;
                border-bottom: 2px solid #6366F1;
            }
            QLabel {
                color: #CBD5E1;
                font-size: 13px;
            }
            QLineEdit, QComboBox {
                background-color: #0F172A;
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 8px 12px;
                color: #F8FAFC;
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #6366F1;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #334155;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 14px;
                color: #E2E8F0;
                font-size: 14px;
            }
            QCheckBox {
                color: #E2E8F0;
                font-size: 13px;
                spacing: 8px;
                padding: 3px 0px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 1px solid #64748B;
                background: #0F172A;
            }
            QCheckBox::indicator:checked {
                background: #6366F1;
                border-color: #818CF8;
            }
            QPushButton {
                background: #4F46E5;
                color: white;
                font-weight: 700;
                border: none;
                border-radius: 8px;
                padding: 10px 18px;
                font-size: 13px;
            }
            QPushButton:hover {
                background: #4338CA;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        tabs = QTabWidget()

        # -------------------------------------------------------------
        # TAB 1: APP PERMISSIONS & FEATURE ACCESS
        # -------------------------------------------------------------
        app_tab = QWidget()
        app_layout = QVBoxLayout(app_tab)
        app_layout.setContentsMargins(16, 16, 16, 16)
        app_layout.setSpacing(14)

        app_info = QLabel("🛡️ <b>Control which features the AI agent can access on your device:</b>")
        app_info.setStyleSheet("color: #94A3B8; font-size: 13px; margin-bottom: 4px;")
        app_layout.addWidget(app_info)

        # WhatsApp Group Box
        wa_group = QGroupBox("🟢 WhatsApp Feature Permissions")
        wa_layout = QVBoxLayout(wa_group)
        wa_layout.setSpacing(8)

        self.wa_send_cb = QCheckBox("Send Messages (Direct text & number automation)")
        self.wa_send_cb.setChecked(config.is_feature_permitted("whatsapp", "send_message"))
        wa_layout.addWidget(self.wa_send_cb)

        self.wa_delete_cb = QCheckBox("Delete Messages (Right-click & Delete for Everyone)")
        self.wa_delete_cb.setChecked(config.is_feature_permitted("whatsapp", "delete_message"))
        wa_layout.addWidget(self.wa_delete_cb)

        self.wa_chat_cb = QCheckBox("Open Chat & Navigation (Search contacts & switch chats)")
        self.wa_chat_cb.setChecked(config.is_feature_permitted("whatsapp", "open_chat"))
        wa_layout.addWidget(self.wa_chat_cb)

        self.wa_voice_call_cb = QCheckBox("Voice & Video Calling (Trigger calls with contacts)")
        self.wa_voice_call_cb.setChecked(config.is_feature_permitted("whatsapp", "voice_call"))
        wa_layout.addWidget(self.wa_voice_call_cb)

        self.wa_clear_cb = QCheckBox("Clear Conversations (Wipe chat history)")
        self.wa_clear_cb.setChecked(config.is_feature_permitted("whatsapp", "clear_chat"))
        wa_layout.addWidget(self.wa_clear_cb)

        app_layout.addWidget(wa_group)

        # Instagram Group Box
        ig_group = QGroupBox("🟣 Instagram Feature Permissions")
        ig_layout = QVBoxLayout(ig_group)
        ig_layout.setSpacing(8)

        self.ig_dm_cb = QCheckBox("Send Direct Messages (DMs)")
        self.ig_dm_cb.setChecked(config.is_feature_permitted("instagram", "send_dm"))
        ig_layout.addWidget(self.ig_dm_cb)

        self.ig_search_cb = QCheckBox("Search Users & View Profiles")
        self.ig_search_cb.setChecked(config.is_feature_permitted("instagram", "search_user"))
        ig_layout.addWidget(self.ig_search_cb)

        self.ig_dms_inbox_cb = QCheckBox("Open Direct Messages Inbox")
        self.ig_dms_inbox_cb.setChecked(config.is_feature_permitted("instagram", "open_dms"))
        ig_layout.addWidget(self.ig_dms_inbox_cb)

        self.ig_reels_cb = QCheckBox("Explore Reels & Video Feed")
        self.ig_reels_cb.setChecked(config.is_feature_permitted("instagram", "view_reels"))
        ig_layout.addWidget(self.ig_reels_cb)

        app_layout.addWidget(ig_group)
        app_layout.addStretch()

        tabs.addTab(app_tab, "🛡️ App Permissions")

        # -------------------------------------------------------------
        # TAB 2: AI PROVIDER & SPEECH SETTINGS
        # -------------------------------------------------------------
        ai_tab = QWidget()
        ai_layout = QVBoxLayout(ai_tab)
        ai_layout.setContentsMargins(16, 16, 16, 16)
        ai_layout.setSpacing(12)

        ai_layout.addWidget(QLabel("Primary Intelligence Provider:"))
        self.provider_combo = QComboBox()
        self.provider_combo.addItems([
            "gemini (Google Gemini 2.5 Flash)",
            "openai (OpenAI GPT-4o-mini)",
            "ollama (Local LLM via Ollama)",
            "offline (Built-in Rule Engine)"
        ])
        current_p = config.provider
        idx = 0
        if current_p == "openai": idx = 1
        elif current_p == "ollama": idx = 2
        elif current_p == "offline": idx = 3
        self.provider_combo.setCurrentIndex(idx)
        ai_layout.addWidget(self.provider_combo)

        ai_layout.addWidget(QLabel("Google Gemini API Key:"))
        self.gemini_key_edit = QLineEdit()
        self.gemini_key_edit.setEchoMode(QLineEdit.Password)
        self.gemini_key_edit.setText(config.gemini_api_key)
        self.gemini_key_edit.setPlaceholderText("Paste Gemini API key...")
        ai_layout.addWidget(self.gemini_key_edit)

        ai_layout.addWidget(QLabel("OpenAI API Key:"))
        self.openai_key_edit = QLineEdit()
        self.openai_key_edit.setEchoMode(QLineEdit.Password)
        self.openai_key_edit.setText(config.openai_api_key)
        self.openai_key_edit.setPlaceholderText("Paste OpenAI API key...")
        ai_layout.addWidget(self.openai_key_edit)

        ai_layout.addWidget(QLabel("🗣️ Text-to-Speech (TTS) Speech Rate:"))
        rate_layout = QHBoxLayout()
        self.rate_slider = QSlider(Qt.Horizontal)
        self.rate_slider.setRange(120, 260)
        self.rate_slider.setValue(config.tts_rate)
        self.rate_label = QLabel(f"{config.tts_rate} WPM")
        self.rate_slider.valueChanged.connect(lambda v: self.rate_label.setText(f"{v} WPM"))
        rate_layout.addWidget(self.rate_slider)
        rate_layout.addWidget(self.rate_label)
        ai_layout.addLayout(rate_layout)

        self.continuous_cb = QCheckBox("Enable Continuous Listening Mode (Hands-free)")
        self.continuous_cb.setChecked(config.stt_continuous_mode)
        ai_layout.addWidget(self.continuous_cb)
        ai_layout.addStretch()

        tabs.addTab(ai_tab, "🤖 AI & Voice")
        layout.addWidget(tabs)

        # Action Buttons
        btn_layout = QHBoxLayout()
        test_voice_btn = QPushButton("Test Voice 🔊")
        test_voice_btn.setStyleSheet("background: #334155; color: #E2E8F0;")
        test_voice_btn.clicked.connect(self._test_voice)
        btn_layout.addWidget(test_voice_btn)

        save_btn = QPushButton("Save & Apply Permissions")
        save_btn.clicked.connect(self._save_settings)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _test_voice(self):
        rate = self.rate_slider.value()
        voice_manager.tts.set_rate(rate)
        voice_manager.speak("Assistant permissions verified. All systems ready.")

    def _save_settings(self):
        sel_text = self.provider_combo.currentText().split()[0]
        config.set("provider", sel_text, auto_save=False)
        config.set("gemini_api_key", self.gemini_key_edit.text().strip(), auto_save=False)
        config.set("openai_api_key", self.openai_key_edit.text().strip(), auto_save=False)
        config.set("tts_rate", self.rate_slider.value(), auto_save=False)
        config.set("stt_continuous_mode", self.continuous_cb.isChecked(), auto_save=False)

        # Save WhatsApp permissions
        config.set_feature_permission("whatsapp", "send_message", self.wa_send_cb.isChecked(), auto_save=False)
        config.set_feature_permission("whatsapp", "delete_message", self.wa_delete_cb.isChecked(), auto_save=False)
        config.set_feature_permission("whatsapp", "open_chat", self.wa_chat_cb.isChecked(), auto_save=False)
        config.set_feature_permission("whatsapp", "voice_call", self.wa_voice_call_cb.isChecked(), auto_save=False)
        config.set_feature_permission("whatsapp", "video_call", self.wa_voice_call_cb.isChecked(), auto_save=False)
        config.set_feature_permission("whatsapp", "clear_chat", self.wa_clear_cb.isChecked(), auto_save=False)

        # Save Instagram permissions
        config.set_feature_permission("instagram", "send_dm", self.ig_dm_cb.isChecked(), auto_save=False)
        config.set_feature_permission("instagram", "search_user", self.ig_search_cb.isChecked(), auto_save=False)
        config.set_feature_permission("instagram", "open_dms", self.ig_dms_inbox_cb.isChecked(), auto_save=False)
        config.set_feature_permission("instagram", "view_reels", self.ig_reels_cb.isChecked(), auto_save=False)
        config.set_feature_permission("instagram", "open_profile", self.ig_search_cb.isChecked(), auto_save=False)

        config.save()
        self.accept()


# =============================================================================
# DESTRUCTIVE ACTION TWO-STEP VERIFICATION DIALOG
# =============================================================================

class DestructiveActionConfirmationDialog(QDialog):
    """
    Two-step verification modal for destructive/irreversible actions.
    Requires explicit checkbox acknowledgment + 3-second cooldown before execution.
    """

    def __init__(self, action_desc: str, tool_name: str, arguments: Dict[str, Any], parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚠️ Destructive Action Confirmation Required")
        self.setModal(True)
        self.resize(580, 380)
        self.action_desc = action_desc
        self.tool_name = tool_name
        self.arguments = arguments
        self._cooldown_remaining = 3

        self.setStyleSheet("""
            QDialog {
                background-color: #0F172A;
                color: #F8FAFC;
            }
            QLabel {
                color: #E2E8F0;
                font-size: 13px;
            }
            QCheckBox {
                color: #F87171;
                font-size: 13px;
                font-weight: 600;
                spacing: 8px;
                padding: 6px 0px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border-radius: 4px;
                border: 2px solid #DC2626;
                background: #1E293B;
            }
            QCheckBox::indicator:checked {
                background: #DC2626;
                border-color: #F87171;
            }
            QPushButton {
                font-weight: 700;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-size: 13px;
            }
            QPushButton#confirm_btn {
                background: #DC2626;
                color: white;
            }
            QPushButton#confirm_btn:hover {
                background: #B91C1C;
            }
            QPushButton#confirm_btn:disabled {
                background: #374151;
                color: #6B7280;
            }
            QPushButton#cancel_btn {
                background: #374151;
                color: #E5E7EB;
            }
            QPushButton#cancel_btn:hover {
                background: #4B5563;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Warning icon and header
        header_layout = QHBoxLayout()
        warning_icon = QLabel("⚠️")
        warning_icon.setStyleSheet("font-size: 48px;")
        header_layout.addWidget(warning_icon)

        header_text = QLabel("<b>DESTRUCTIVE ACTION REQUIRES CONFIRMATION</b>")
        header_text.setStyleSheet("font-size: 16px; color: #F87171; font-weight: 700;")
        header_text.setWordWrap(True)
        header_layout.addWidget(header_text, 1)
        layout.addLayout(header_layout)

        # Action description
        desc_label = QLabel(f"<b>Action:</b> {action_desc}")
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("font-size: 14px; color: #FEF3C7; background: rgba(245, 158, 11, 0.1); padding: 12px; border-radius: 6px; border-left: 4px solid #F59E0B;")
        layout.addWidget(desc_label)

        # Tool name and parameters
        details_text = f"<b>Tool:</b> <code>{tool_name}</code><br>"
        if arguments:
            params_str = "<br>".join([f"  • <b>{k}:</b> {v}" for k, v in arguments.items()])
            details_text += f"<b>Parameters:</b><br>{params_str}"
        details_label = QLabel(details_text)
        details_label.setWordWrap(True)
        details_label.setStyleSheet("font-size: 12px; color: #94A3B8; background: #1E293B; padding: 10px; border-radius: 6px;")
        layout.addWidget(details_label)

        # Warning message
        warning_msg = QLabel("⚠️ <b>This action CANNOT be undone.</b> Files will be permanently deleted, messages will be removed, and processes will be terminated.")
        warning_msg.setWordWrap(True)
        warning_msg.setStyleSheet("font-size: 13px; color: #FCA5A5; background: rgba(220, 38, 38, 0.1); padding: 10px; border-radius: 6px;")
        layout.addWidget(warning_msg)

        # Acknowledgment checkbox
        self.acknowledge_cb = QCheckBox("I understand this action is irreversible and cannot be undone")
        self.acknowledge_cb.stateChanged.connect(self._on_checkbox_changed)
        layout.addWidget(self.acknowledge_cb)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("cancel_btn")
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setFixedHeight(42)
        btn_layout.addWidget(self.cancel_btn)

        self.confirm_btn = QPushButton("⏳ Confirm & Execute (3s)")
        self.confirm_btn.setObjectName("confirm_btn")
        self.confirm_btn.setEnabled(False)
        self.confirm_btn.clicked.connect(self.accept)
        self.confirm_btn.setFixedHeight(42)
        btn_layout.addWidget(self.confirm_btn)

        layout.addLayout(btn_layout)

        # Cooldown timer
        self.cooldown_timer = QTimer(self)
        self.cooldown_timer.timeout.connect(self._update_cooldown)

    def _on_checkbox_changed(self, state):
        """Start cooldown when checkbox is checked."""
        if state == Qt.Checked:
            self._cooldown_remaining = 3
            self.cooldown_timer.start(1000)
            self._update_cooldown()
        else:
            self.cooldown_timer.stop()
            self.confirm_btn.setEnabled(False)
            self.confirm_btn.setText("⏳ Confirm & Execute (3s)")

    def _update_cooldown(self):
        """Update cooldown timer display."""
        if self._cooldown_remaining > 0:
            self.confirm_btn.setText(f"⏳ Confirm & Execute ({self._cooldown_remaining}s)")
            self.confirm_btn.setEnabled(False)
            self._cooldown_remaining -= 1
        else:
            self.cooldown_timer.stop()
            self.confirm_btn.setText("🔴 Confirm & Execute NOW")
            self.confirm_btn.setEnabled(True)


# =============================================================================
# MAIN APPLICATION WINDOW
# =============================================================================

class AssistantMainWindow(QMainWindow):
    """
    Main Application Window featuring:
    - Pure Voice & Text conversational stream
    - Real-time pulsating status orb
    - Granular WhatsApp and Instagram feature access control
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Universal Agentic AI Assistant")
        self.setMinimumSize(850, 720)
        self.resize(950, 780)
        self._active_threads: List[QThread] = []

        self._setup_stylesheet()
        self._setup_ui()
        self._connect_voice_signals()
        self._update_engine_badge()

        # Wire Two-Step Verification Confirmation Handler for Guardrails
        guardrail_manager.set_confirmation_handler(self._handle_confirmation_request)

        # Initial Welcome Message
        self._add_assistant_message(
            "👋 **Hello! I am your Universal Agentic Personal Assistant.**\n\n"
            "🎙️ **Wake Word & Voice Control Active**:\n"
            "- Say **'Hello Alexa'** or **'Hi Alexa'** to start talking to me!\n"
            "- Say **'Stop Alexa'** or **'Stop listening'** whenever you want me to pause voice mode.\n\n"
            "🌐 **Chrome & YouTube**:\n"
            "- *'Open YouTube and play Believer'*\n"
            "- *'Pause song'*, *'Resume song'*\n"
            "- *'Move song forward for 10 seconds'*\n"
            "- *'Open Chrome and search best laptops'*\n\n"
            "🟢 **WhatsApp & 🟣 Instagram**:\n"
            "- *'Open WhatsApp and send hi to Karan'*\n"
            "- *'Open Instagram and play the reel'*\n"
            "- *'Send DM to user123 saying Hello on Instagram'*",
            provider="system"
        )

        # Auto-start continuous wake word listening on startup
        QTimer.singleShot(1000, lambda: voice_manager.start_listening(continuous=True))

    def _setup_stylesheet(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0B0F19;
            }
            QWidget {
                font-family: 'Segoe UI', 'Inter', -apple-system, sans-serif;
            }
            #TopBar {
                background-color: #111827;
                border-bottom: 1px solid #1F2937;
                padding: 10px 20px;
            }
            #StatusBadge {
                background: rgba(99, 102, 241, 0.15);
                border: 1px solid rgba(99, 102, 241, 0.4);
                color: #A5B4FC;
                border-radius: 12px;
                padding: 4px 12px;
                font-size: 11px;
                font-weight: 600;
            }
            #ChatScrollArea {
                background-color: #0B0F19;
                border: none;
            }
            #ChatContainer {
                background-color: #0B0F19;
            }
            #UserBubble {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #1E1B4B, stop:1 #312E81);
                border: 1px solid #4338CA;
                border-radius: 14px;
                margin-left: 120px;
                margin-right: 10px;
            }
            #AssistantBubble {
                background-color: #111827;
                border: 1px solid #1F2937;
                border-radius: 14px;
                margin-right: 120px;
                margin-left: 10px;
            }
            #BottomDock {
                background-color: #111827;
                border-top: 1px solid #1F2937;
                padding: 14px 20px;
            }
            #CommandInput {
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 22px;
                padding: 12px 18px;
                color: #F8FAFC;
                font-size: 14px;
            }
            #CommandInput:focus {
                border: 1px solid #6366F1;
                background-color: #0F172A;
            }
            #SendButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4F46E5, stop:1 #6366F1);
                border: none;
                border-radius: 20px;
                color: white;
                font-size: 14px;
                font-weight: 700;
                padding: 10px 20px;
            }
            #SendButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4338CA, stop:1 #4F46E5);
            }
            #MicButton {
                background: #1E293B;
                border: 2px solid #334155;
                border-radius: 22px;
                color: #E2E8F0;
                font-size: 16px;
                padding: 8px 16px;
            }
            #MicButton:hover {
                border-color: #10B981;
                background-color: #111827;
            }
            #MicButton[listening="true"] {
                background: rgba(16, 185, 129, 0.25);
                border-color: #10B981;
                color: #34D399;
            }
            #IconButton {
                background: transparent;
                border: 1px solid #374151;
                border-radius: 8px;
                color: #9CA3AF;
                padding: 6px 12px;
                font-size: 12px;
                font-weight: 600;
            }
            #IconButton:hover {
                background: #1F2937;
                color: #F3F4F6;
                border-color: #4B5563;
            }
        """)

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. TOP HEADER BAR
        top_bar = QFrame()
        top_bar.setObjectName("TopBar")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(18, 10, 18, 10)

        # App Brand & Status Orb
        self.voice_orb = GlowingVoiceOrb(self)
        top_layout.addWidget(self.voice_orb)

        brand_layout = QVBoxLayout()
        title_label = QLabel("UNIVERSAL AGENT")
        title_label.setStyleSheet("font-size: 15px; font-weight: 800; color: #F8FAFC; letter-spacing: 1.5px;")
        
        self.status_label = QLabel("Online • Device Automation Ready")
        self.status_label.setStyleSheet("font-size: 11px; color: #94A3B8;")
        brand_layout.addWidget(title_label)
        brand_layout.addWidget(self.status_label)
        top_layout.addLayout(brand_layout)

        top_layout.addStretch()

        # Engine Provider Badge
        self.provider_badge = QLabel()
        self.provider_badge.setObjectName("StatusBadge")
        top_layout.addWidget(self.provider_badge)

        # Top Action Buttons
        self.tts_mute_btn = QPushButton("🔊 TTS: ON")
        self.tts_mute_btn.setObjectName("IconButton")
        self.tts_mute_btn.clicked.connect(self._toggle_tts_mute)
        top_layout.addWidget(self.tts_mute_btn)

        clear_btn = QPushButton("🗑️ Clear")
        clear_btn.setObjectName("IconButton")
        clear_btn.clicked.connect(self._clear_chat)
        top_layout.addWidget(clear_btn)

        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.setObjectName("IconButton")
        settings_btn.clicked.connect(self._open_settings)
        top_layout.addWidget(settings_btn)

        main_layout.addWidget(top_bar)

        # 2. CONVERSATIONAL STREAM (SCROLLABLE HISTORY)
        self.scroll_area = QScrollArea()
        self.scroll_area.setObjectName("ChatScrollArea")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self.chat_container = QWidget()
        self.chat_container.setObjectName("ChatContainer")
        self.chat_layout = QVBoxLayout(self.chat_container)
        self.chat_layout.setContentsMargins(20, 20, 20, 20)
        self.chat_layout.setSpacing(16)
        self.chat_layout.addStretch()

        self.scroll_area.setWidget(self.chat_container)
        main_layout.addWidget(self.scroll_area, 1)

        # 3. BOTTOM DOCK (VOICE + TEXT INPUT)
        bottom_dock = QFrame()
        bottom_dock.setObjectName("BottomDock")
        bottom_layout = QHBoxLayout(bottom_dock)
        bottom_layout.setContentsMargins(18, 12, 18, 12)
        bottom_layout.setSpacing(12)

        # Dedicated Microphone Button
        self.mic_button = QPushButton("🎙️ Mic")
        self.mic_button.setObjectName("MicButton")
        self.mic_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.mic_button.clicked.connect(self._toggle_speech_recognition)
        bottom_layout.addWidget(self.mic_button)

        # Text Command Line Edit
        self.input_edit = QLineEdit()
        self.input_edit.setObjectName("CommandInput")
        self.input_edit.setPlaceholderText("Type a command (e.g. 'Open WhatsApp', 'Send DM on Instagram', 'Check CPU') or click Mic...")
        self.input_edit.returnPressed.connect(self._handle_text_submit)
        bottom_layout.addWidget(self.input_edit)

        # Send Action Button
        self.send_button = QPushButton("Send ➤")
        self.send_button.setObjectName("SendButton")
        self.send_button.setCursor(QCursor(Qt.PointingHandCursor))
        self.send_button.clicked.connect(self._handle_text_submit)
        bottom_layout.addWidget(self.send_button)

        main_layout.addWidget(bottom_dock)

    def _connect_voice_signals(self):
        voice_manager.signals.stt_listening_started.connect(self._on_listening_started)
        voice_manager.signals.stt_listening_stopped.connect(self._on_listening_finished)
        voice_manager.signals.stt_recognized.connect(self._on_speech_recognized)
        voice_manager.signals.stt_error.connect(self._on_speech_error)
        voice_manager.signals.tts_started.connect(self._on_tts_started)
        voice_manager.signals.tts_finished.connect(self._on_tts_finished)

    def _update_engine_badge(self):
        p = config.provider
        if p == "gemini":
            has_key = bool(config.gemini_api_key)
            self.provider_badge.setText("ENGINE: GEMINI 2.5 FLASH" if has_key else "ENGINE: OFFLINE DEVICE MODE")
            self.provider_badge.setStyleSheet(
                "background: rgba(59, 130, 246, 0.15); border: 1px solid rgba(59, 130, 246, 0.4); color: #93C5FD; border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 600;"
                if has_key else
                "background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(245, 158, 11, 0.4); color: #FCD34D; border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 600;"
            )
        elif p == "openai":
            self.provider_badge.setText("ENGINE: OPENAI GPT-4O")
            self.provider_badge.setStyleSheet("background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.4); color: #6EE7B7; border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 600;")
        elif p == "ollama":
            self.provider_badge.setText("ENGINE: LOCAL OLLAMA")
            self.provider_badge.setStyleSheet("background: rgba(168, 85, 247, 0.15); border: 1px solid rgba(168, 85, 247, 0.4); color: #D8B4FE; border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 600;")
        else:
            self.provider_badge.setText("ENGINE: OFFLINE DEVICE MODE")
            self.provider_badge.setStyleSheet("background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(245, 158, 11, 0.4); color: #FCD34D; border-radius: 12px; padding: 4px 12px; font-size: 11px; font-weight: 600;")

    # =========================================================================
    # EVENT HANDLERS & QUERY DISPATCH
    # =========================================================================

    def _handle_confirmation_request(self, action_desc: str, tool_name: str, args: Dict[str, Any]) -> bool:
        """
        GUI confirmation handler for TIER_3_SENSITIVE destructive actions.
        Shows two-step verification modal dialog with 3-second cooldown.
        Called from guardrail_manager when destructive action is attempted.
        """
        dialog = DestructiveActionConfirmationDialog(action_desc, tool_name, args, self)
        result = dialog.exec()
        return result == QDialog.Accepted

    def _handle_text_submit(self):
        text = self.input_edit.text().strip()
        if not text:
            return
        self.input_edit.clear()
        self._dispatch_user_query(text)

    def _dispatch_user_query(self, query: str):
        self._add_user_message(query)
        self.voice_orb.set_state("processing")
        self.status_label.setText("Thinking & Executing...")

        clean_lower = query.lower().strip()

        # If user spoke or typed a wake word, ensure background listening is activated
        is_wake = any(re.match(pat, clean_lower, re.IGNORECASE) for pat in agent_engine.offline_engine.WAKE_PATTERNS)
        if is_wake:
            voice_manager.start_listening(continuous=True)

        # If user spoke or typed a stop command, stop listening immediately
        is_stop = any(re.match(pat, clean_lower, re.IGNORECASE) for pat in agent_engine.offline_engine.STOP_PATTERNS)
        if is_stop:
            voice_manager.stop_listening()

        self.send_button.setEnabled(False)
        self.input_edit.setEnabled(False)

        worker_thread = QThread(self)
        worker = AgentWorker(query)
        worker.moveToThread(worker_thread)
        worker_thread.worker = worker  # Prevent Python GC from destroying worker while thread runs
        self._active_threads.append(worker_thread)

        worker_thread.started.connect(worker.run)
        worker.finished.connect(self._on_agent_response)
        worker.error.connect(self._on_agent_error)

        worker.finished.connect(worker_thread.quit)
        worker.finished.connect(worker.deleteLater)

        def _cleanup(t=worker_thread):
            if t in self._active_threads:
                self._active_threads.remove(t)
            t.deleteLater()

        worker_thread.finished.connect(_cleanup)
        worker_thread.start()

    @Slot(object)
    def _on_agent_response(self, response: AgentResponse):
        self.send_button.setEnabled(True)
        self.input_edit.setEnabled(True)
        
        # Only pull focus back to the text input if NO external visual app was launched
        external_app_tools = {
            "play_youtube_video", "open_youtube", "search_google_chrome",
            "open_instagram_reels", "launch_application", "open_whatsapp_chat",
            "send_whatsapp_message"
        }
        has_external_app = any(
            tc.tool_name in external_app_tools for tc in (response.tool_calls or [])
        )
        if not has_external_app:
            self.input_edit.setFocus()
        
        self._add_assistant_message(
            text=response.response_text,
            tool_calls=response.tool_calls,
            provider=response.provider_used
        )

        if config.get("auto_speak_responses", True) and response.spoken_text:
            voice_manager.speak(response.spoken_text)
        else:
            if voice_manager.is_listening:
                self.voice_orb.set_state("listening")
                self.status_label.setText("Listening (Say 'Hello Alexa' or any command)...")
            else:
                self.voice_orb.set_state("idle")
                self.status_label.setText("Online • Ready")

    @Slot(str)
    def _on_agent_error(self, err_msg: str):
        self.send_button.setEnabled(True)
        self.input_edit.setEnabled(True)
        self.status_label.setText("Error occurred")
        self.voice_orb.set_state("idle")
        self._add_assistant_message(f"⚠️ **Error**: {err_msg}", provider="system")

    # =========================================================================
    # VOICE ENGINE SIGNALS & SLOTS
    # =========================================================================

    def _toggle_speech_recognition(self):
        if voice_manager.is_listening:
            voice_manager.stop_listening()
        else:
            voice_manager.start_listening(continuous=True)

    @Slot()
    def _on_listening_started(self):
        self.mic_button.setProperty("listening", "true")
        self.mic_button.setText("🔴 Listening...")
        self.mic_button.setStyle(self.mic_button.style())
        self.voice_orb.set_state("listening")
        self.status_label.setText("Listening (Say 'Hello Alexa' or any command)...")

    @Slot()
    def _on_listening_finished(self):
        self.mic_button.setProperty("listening", "false")
        self.mic_button.setText("🎙️ Mic")
        self.mic_button.setStyle(self.mic_button.style())
        if self.voice_orb._state == "listening":
            self.voice_orb.set_state("idle")
            self.status_label.setText("Online • Ready")

    @Slot(str)
    def _on_speech_recognized(self, text: str):
        if not text or not text.strip():
            return
        
        # If user asked to stop listening, stop the engine
        clean_lower = text.lower().strip()
        is_stop = any(re.match(pat, clean_lower, re.IGNORECASE) for pat in agent_engine.offline_engine.STOP_PATTERNS)
        if is_stop:
            voice_manager.stop_listening()

        self._dispatch_user_query(text)

    @Slot(str)
    def _on_speech_error(self, err_text: str):
        self._on_listening_finished()
        self.status_label.setText(f"Mic Notice: {err_text}")

    @Slot()
    def _on_tts_started(self):
        self.voice_orb.set_state("speaking")
        self.status_label.setText("Speaking...")

    @Slot()
    def _on_tts_finished(self):
        if voice_manager.is_listening:
            self.voice_orb.set_state("listening")
            self.status_label.setText("Listening (Say 'Hello Alexa' or any command)...")
        else:
            self.voice_orb.set_state("idle")
            self.status_label.setText("Online • Ready")

    def _toggle_tts_mute(self):
        curr = config.tts_enabled
        new_val = not curr
        config.set("tts_enabled", new_val)
        voice_manager.tts.set_enabled(new_val)
        self.tts_mute_btn.setText("🔊 TTS: ON" if new_val else "🔇 TTS: OFF")

    # =========================================================================
    # UI CHAT MANAGEMENT
    # =========================================================================

    def _add_user_message(self, text: str):
        card = MessageCard(text=text, is_user=True)
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, card)
        self._scroll_to_bottom()

    def _add_assistant_message(self, text: str, tool_calls: Optional[List[ToolExecutionResult]] = None, provider: str = ""):
        card = MessageCard(text=text, is_user=False, tool_calls=tool_calls, provider=provider)
        self.chat_layout.insertWidget(self.chat_layout.count() - 1, card)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        QTimer.singleShot(50, lambda: self.scroll_area.verticalScrollBar().setValue(
            self.scroll_area.verticalScrollBar().maximum()
        ))

    def _clear_chat(self):
        while self.chat_layout.count() > 1:
            item = self.chat_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        agent_engine.clear_history()

    def _open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec():
            self._update_engine_badge()

    def closeEvent(self, event):
        """Clean shutdown of voice background listeners and executing threads."""
        try:
            voice_manager.stop_listening()
            voice_manager.stop_speaking()
            for t in list(self._active_threads):
                if t.isRunning():
                    t.quit()
                    t.wait(400)
        except Exception:
            pass
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = AssistantMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
