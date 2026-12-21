# 🚀 Universal Agentic Personal AI Assistant - Quick Start Guide

## 📋 Prerequisites

- **Windows 10/11** (required for UI Automation features)
- **Python 3.10 or higher** (currently tested with Python 3.13.2)
- **Microphone** (for voice commands)
- **Chrome/Edge browser** (for web automation)

---

## ⚡ Quick Installation (5 Minutes)

### Step 1: Install Dependencies

Open PowerShell in the project directory and run:

```powershell
python -m pip install -r requirements.txt
```

**Important**: If `pyaudio` fails to install, download the pre-built wheel for your Python version:
- Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
- Download the `.whl` file matching your Python version (e.g., `PyAudio‑0.2.14‑cp313‑cp313‑win_amd64.whl` for Python 3.13)
- Install with: `python -m pip install path\to\downloaded.whl`

### Step 2: Configure API Key (Optional)

**The assistant works in OFFLINE mode without any API keys!** For advanced AI reasoning:

1. Get a **FREE Groq API key** (fastest option):
   - Visit: https://console.groq.com/keys
   - Sign up and generate an API key
   - The key is already configured in `config.py` (or you can replace it with yours)

2. Alternative providers (optional):
   - **Gemini**: https://aistudio.google.com/apikey
   - **OpenAI**: https://platform.openai.com/api-keys

3. Edit `settings.json` or use the GUI Settings panel to update keys

### Step 3: Launch the Assistant

```powershell
python main.py
```

The GUI will open with a glowing voice orb and chat interface.

---

## 🎙️ Voice Commands

### Wake Word Activation
Say **"Hello Alexa"** or **"Hi Alexa"** to activate continuous listening mode.

### Example Voice Commands

**System Control:**
- "Check CPU and RAM usage"
- "Set volume to 50%"
- "Increase brightness"
- "Set a timer for 5 minutes"

**App Launching:**
- "Open Google Chrome"
- "Launch Notepad"
- "Start Calculator"
- "Open File Explorer"

**Web Browsing:**
- "Open YouTube and search for lo-fi music"
- "Search Google for quantum computing"
- "Navigate to GitHub"

**WhatsApp Control:** *(requires WhatsApp Desktop installed)*
- "Open WhatsApp and send hi to John"
- "Make a video call to Sarah on WhatsApp"
- "Open WhatsApp settings"

**Instagram Control:** *(web-based)*
- "Open Instagram and search for nasa"
- "View reels on Instagram"

**AI Chat Integration:**
- "Open ChatGPT and ask what is quantum entanglement"
- "Ask Gemini about black holes"
- "Say to Claude explain neural networks"

**File Operations:**
- "Find assignment.pdf" *(searches all drives)*
- "Create a folder named project_4 inside sem 4"
- "List files in Documents"

**Complex Workflows:**
- "Find my resume and send it to john@example.com"
- "Open Notepad, type Hello World, and save as test.txt in Documents"
- "Calculate 847 times 23 plus 156"

### Stop Listening
Say **"Stop Alexa"** or **"Stop listening"** to pause voice mode.

---

## ⚙️ Settings & Permissions

Click the **⚙️ Settings** button in the top-right corner to access:

### 🤖 AI Provider Selection
- **Groq** (default - ultra-fast, budget-friendly)
- **Gemini** (Google's latest model)
- **OpenAI** (GPT-4o-mini)
- **Ollama** (local LLM)
- **Offline** (rule-based, zero API cost)

### 🛡️ App Feature Permissions

Control exactly what the AI can do:

**WhatsApp Permissions:**
- ✅ Send Messages
- ✅ Delete Messages
- ✅ Open Chats
- ✅ Voice/Video Calling
- ✅ Clear Conversations

**Instagram Permissions:**
- ✅ Send Direct Messages
- ✅ Search Users & Profiles
- ✅ Open DMs Inbox
- ✅ Explore Reels

### 🗣️ Voice Settings
- Adjust TTS speech rate (120-260 WPM)
- Enable/disable continuous listening mode
- Test voice output

---

## 🔒 Security Features

### Two-Step Verification for Destructive Actions

Any irreversible action (deleting files, clearing chats, etc.) requires:
1. ✅ Checkbox acknowledgment: "I understand this is irreversible"
2. ⏳ 3-second mandatory cooldown
3. 🔴 Explicit "Confirm & Execute NOW" button click

### Audit Logging
All actions are logged to `assistant.db` with:
- Timestamp
- Tool name and parameters
- User approval status
- Success/failure result

---

## 🎯 Real-World Use Case Examples

### Example 1: Homework Submission
**Task**: "Find assignment.pdf and submit it to Google Classroom CS101"

**What the AI does:**
1. 🔍 Searches all drives (C:\, D:\, Desktop, Downloads, Documents)
2. 📂 Locates `assignment.pdf`
3. 🌐 Opens Chrome with your existing Google login (session persisted)
4. 🎓 Navigates to Google Classroom
5. 📤 Uploads the file
6. ✅ Verifies submission

### Example 2: Quick Message
**Voice**: "Open WhatsApp and send 'Running 10 minutes late' to Sarah"

**What the AI does:**
1. 🟢 Opens WhatsApp Desktop
2. 🔍 Searches for contact "Sarah"
3. 💬 Types the message
4. ✉️ Sends it
5. ✅ Confirms delivery

### Example 3: Research Assistant
**Voice**: "Open ChatGPT and ask about quantum computing applications"

**What the AI does:**
1. 🌐 Opens https://chatgpt.com with your login
2. ⌨️ Types the question
3. 📩 Submits it
4. ⏳ Waits for response
5. 📖 Reads the answer back to you

---

## 🐛 Troubleshooting

### Voice Recognition Not Working
- **Check microphone**: Ensure your microphone is connected and set as default in Windows Sound Settings
- **Test STT**: Click the **Test Voice** button in Settings
- **Energy threshold**: Increase `stt_energy_threshold` in `settings.json` if background noise is high (default: 300)

### "Groq API Error" or "Gemini API Error"
- **Verify API key**: Open Settings and check that your API key is entered correctly
- **Fallback to offline**: The assistant will automatically use offline rule-based mode if API fails
- **Check internet**: Ensure you have an active internet connection

### WhatsApp/Instagram Not Working
- **WhatsApp**: Install WhatsApp Desktop from https://www.whatsapp.com/download
- **Browser login**: Make sure you're logged into Instagram/Google in your default browser
- **Permissions**: Verify feature permissions are enabled in Settings → App Permissions

### File Search Not Finding Files
- **Drive access**: Ensure the assistant has read permissions for all drives
- **Exact name**: Try using the exact filename including extension (e.g., "assignment.pdf" not just "assignment")
- **Pattern search**: Use `find_file_by_pattern` for wildcards (e.g., "*.pdf")

### UI Automation Fails
- **Run as Administrator**: Some apps require elevated permissions
- **DPI scaling**: The system is DPI-aware but extreme scaling (>200%) may cause issues
- **App compatibility**: Some apps (games, certain UWP apps) may not expose UI Automation elements

---

## 📊 System Requirements

**Minimum:**
- 4GB RAM
- Dual-core processor
- 500MB disk space
- Windows 10 (version 1809+)

**Recommended:**
- 8GB+ RAM
- Quad-core processor
- 1GB disk space
- Windows 11
- SSD for faster file search

---

## 🔄 Updating

Pull the latest changes from the repository and reinstall dependencies:

```powershell
git pull origin main
python -m pip install -r requirements.txt --upgrade
```

---

## 💡 Tips & Best Practices

1. **Start simple**: Begin with basic commands like "Check CPU" or "Open Chrome" before trying complex workflows
2. **Use wake word**: Say "Hello Alexa" to activate hands-free mode instead of clicking the Mic button
3. **Be specific**: "Send message to John" works better than just "message John"
4. **Wait for completion**: Give multi-step tasks time to finish before issuing a new command
5. **Check permissions**: Review App Permissions in Settings to understand what the AI can access
6. **Review before destructive actions**: Always read the two-step verification dialog carefully

---

## 📞 Support & Documentation

- **Full Implementation Guide**: `UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md`
- **Architecture Details**: `personal-ai-assistant-final-plan.md`
- **Tool Registry**: Check `tool_registry.py` for all available tools
- **Memory System**: All conversations and skills saved in `assistant.db`

---

## ⚠️ Important Notes

### Privacy & Security
- **Local-first**: Voice processing happens on your machine (except when using cloud STT)
- **API keys**: Stored in `settings.json` - keep this file secure
- **Browser sessions**: Login cookies stored in `%LOCALAPPDATA%/UniversalAI/BrowserProfile`
- **Audit trail**: All actions logged - review `assistant.db` for accountability

### Terms of Service Awareness
- **WhatsApp**: Automation violates WhatsApp ToS - use at your own risk
- **Instagram**: Automated actions may trigger rate limits or account restrictions
- **Web services**: Respect robots.txt and terms of service

### Limitations
- **Windows-only**: Core UI Automation features require Windows
- **English-focused**: Voice recognition optimized for English (other languages may work with reduced accuracy)
- **Internet required**: For cloud LLM providers and web automation
- **App availability**: Target apps must be installed and accessible

---

## 🎉 You're Ready!

Launch the assistant with `python main.py` and say **"Hello Alexa, check CPU usage"** to verify everything works.

Enjoy your Universal Agentic Personal AI Assistant! 🚀
