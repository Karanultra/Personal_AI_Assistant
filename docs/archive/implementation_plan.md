# Implementation Plan - Universal Agentic Personal AI Assistant

A cross-platform, voice- and text-driven autonomous Personal AI Assistant with native device automation, multi-provider LLM function calling (Gemini, OpenAI, Ollama), offline fallback pattern matching, and a modern PySide6 dark UI.

## User Review Required

> [!IMPORTANT]
> - **Pure Voice & Text Focus**: All static quick-action buttons (such as hardcoded "Launch Chrome" or "5-Min Timer" buttons) are completely removed in favor of a dynamic conversational stream where all actions are triggered via typed or spoken natural language.
> - **Strict Non-Destructive Safety**: All file-cleaning, directory reordering, or file-wiping capabilities are omitted to guarantee host system data safety.
> - **Offline Fallback Guarantee**: If no API key is provided or the device is offline, an integrated regex/intent pattern-matching engine will execute local automation commands (app launching, system metrics, reminders, volume, web browsing) without external dependencies.

---

## Architecture & Component Breakdown

```mermaid
graph TD
    User([User Voice or Text]) --> GUI[PySide6 Modern Dark GUI]
    GUI --> VoiceEngine[Voice Manager - STT & TTS]
    GUI --> AgentEngine[Agent Engine - LLM & Offline Router]
    
    subgraph Intelligence Engine
        AgentEngine --> GeminiAPI[Google Gemini Function Calling]
        AgentEngine --> OpenAIAPI[OpenAI / Ollama Function Calling]
        AgentEngine --> OfflineEngine[Offline Intent Rule Matcher]
    end

    subgraph Native Device Automation
        GeminiAPI --> PlatformTools[Platform Automation Tools]
        OpenAIAPI --> PlatformTools
        OfflineEngine --> PlatformTools
        
        PlatformTools --> WinDesktop[Windows Registry / Shell / Start Menu]
        PlatformTools --> UnixDesktop[macOS & Linux System Handlers]
        PlatformTools --> MobileEnv[Android Intents & Safe Fallbacks]
        PlatformTools --> SysMetrics[psutil / Hardware Metrics]
        PlatformTools --> Reminders[Threaded Timers & Notifications]
    end

    PlatformTools --> AgentEngine
    AgentEngine --> GUI
    AgentEngine --> VoiceEngine
```

---

## Proposed File Structure

1. **`config.py`**
   - Persistent configuration manager (`settings.json`).
   - Manages API keys (Gemini, OpenAI, Ollama URL), default provider, TTS rate/volume/voice, continuous listening settings, and UI preferences.
   - Safe environment variable loading (`GEMINI_API_KEY`, `OPENAI_API_KEY`).

2. **`platform_tools.py`**
   - Universal device automation suite (Windows, macOS, Linux, Android).
   - Dynamic application indexing and discovery (Start Menu `.lnk` scanner, Windows Registry `App Paths`, `/Applications`, `xdg-open`, URI scheme handlers, Android package manager / intent hooks via safe imports).
   - Safe, non-destructive device capabilities:
     - `launch_application(app_name: str)`
     - `close_application(app_name: str)`
     - `get_system_metrics()` (CPU, RAM, Disk, Battery, Uptime, Top Processes)
     - `set_timer_or_reminder(duration_seconds: int, title: str, message: str)`
     - `list_running_applications()`
     - `open_web_browser_or_search(query_or_url: str)`
     - `control_media_volume(action: str, level: int)`
     - `get_battery_power_info()`
     - `take_screenshot(filename_hint: str)`
     - `manage_clipboard(action: str, text: str)`
   - Full Tool Definition Schemas for Gemini `FunctionDeclaration` & OpenAI/Ollama `tools` JSON specs.

3. **`voice_engine.py`**
   - Threaded STT engine (`SpeechRecognition`) with continuous listening and push-to-talk modes.
   - Threaded non-blocking TTS engine (`pyttsx3`) with queue management, voice selection, volume, and rate control.
   - Qt signals integration for real-time speech visualizer states (Listening, Processing, Speaking, Idle).

4. **`agent_engine.py`**
   - Unified AI Agent coordinator supporting:
     - **Google Gemini** (using official `google-genai` SDK with function calling).
     - **OpenAI / Ollama** (using `openai` SDK with function calling).
     - **Offline Rule Fallback Engine** (Fast regex & fuzzy pattern matcher handling app launching, metrics, timers, web search, media control, and math).
   - Multi-turn tool execution loop: executes requested tools, returns outputs to the model, and generates natural verbal/text responses.

5. **`main.py`**
   - Complete PySide6 application with a modern, glassmorphic dark theme.
   - Dynamic message stream with custom styled bubbles, tool execution result cards, and syntax-highlighted responses.
   - Live Glowing Voice Visualizer Orb showing assistant state (Idle, Listening, Processing, Speaking).
   - Speech & Text input bar with real-time mic toggle and keyboard shortcuts (Enter to send, Space/Hotkeys for voice).
   - Full Settings Dialog for API keys, model selection, voice configuration, and diagnostics.
   - Multi-threaded Qt workers (`QThread` / `QObject`) ensuring 60fps UI responsiveness without freezing during network or voice tasks.

6. **`requirements.txt`**
   - Pinned, compatible dependencies (`PySide6`, `google-genai`, `openai`, `speechrecognition`, `pyttsx3`, `psutil`, `plyer`, `pydantic`, `requests`).

---

## Verification Plan

### Automated / Syntax & Integration Tests
- Verify all Python modules load without error using `python -c "import config, platform_tools, voice_engine, agent_engine, main"`.
- Run headless tool execution tests for `platform_tools.py`:
  - Launch & index apps (Windows Start Menu & Registry).
  - Query CPU/RAM/Battery metrics.
  - Test offline fallback pattern matching for queries like `"open notepad"`, `"check system stats"`, `"remind me in 5 seconds"`.

### UI & Live Automation Verification
- Launch the PySide6 application (`python main.py`).
- Test text prompt execution ("Open Notepad", "Show system stats", "Search for weather").
- Test Voice STT toggle and TTS verbal confirmation.
- Test Settings modal configuration persistence and switching between Gemini, OpenAI, Ollama, and Offline modes.
