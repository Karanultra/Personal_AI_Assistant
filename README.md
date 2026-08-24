# Universal Agentic Personal AI Assistant

A cross-platform, voice- and text-driven autonomous Personal AI Assistant with native device automation, multi-provider LLM function calling (Google Gemini, OpenAI, Ollama), offline fallback pattern matching, and a modern glassmorphic PySide6 dark GUI.

---

## Key Features

1. **Pure Voice & Text Interface (Zero Hardcoded Buttons)**
   - Minimalist, cyber-dark UI centered around a clean conversational stream.
   - All actions triggered dynamically via natural language—either typed or spoken hands-free.

2. **Universal Native Device Automation**
   - **Cross-Platform**: Dynamic app indexing and launching on Windows, macOS, Linux, and Android.
   - **Non-Destructive Safety**: Safe system operations including app launching, system metrics reporting, timers/reminders, web searches, media controls, screenshots, and clipboard manager.

3. **Multi-Provider LLM & Offline Fallback**
   - **Google Gemini**: Native tool calling using the official `google-genai` SDK.
   - **OpenAI & Ollama**: Tool calling via GPT-4o-mini or local Ollama models (`llama3.2`, `mistral`, `qwen2.5`).
   - **Offline Pattern Engine**: Local regex and intent rule engine that instantly executes commands (opening apps, checking CPU/RAM, setting timers, media control) without internet or API keys.

4. **Speech & Audio Engine**
   - Asynchronous Speech-to-Text (STT) with continuous and push-to-talk modes.
   - Threaded Text-to-Speech (TTS) with real-time audio visualizer states (Listening, Processing, Speaking, Idle).

---

## Quick Start Command

Run the following command in your terminal to install dependencies and launch the assistant:

```bash
python -m pip install -r requirements.txt && python main.py
```

---

## Supported Natural Language Commands

Try typing or speaking any of the following commands:
- **App Launching**: `"Open Google Chrome"`, `"Launch VS Code"`, `"Start Spotify"`, `"Open Calculator"`
- **System Metrics**: `"Check CPU and RAM usage"`, `"Show system stats"`, `"Battery level"`
- **Reminders & Timers**: `"Set a timer for 5 minutes"`, `"Remind me in 30 seconds to stretch"`
- **Web Navigation**: `"Search Google for quantum computing"`, `"Search YouTube for lo-fi beats"`
- **Volume & Media**: `"Mute volume"`, `"Turn up the volume"`, `"Pause music"`
- **Productivity**: `"Take a screenshot"`, `"Copy to clipboard Hello World"`
- **Process Management**: `"Show active running apps"`, `"Close Notepad"`
