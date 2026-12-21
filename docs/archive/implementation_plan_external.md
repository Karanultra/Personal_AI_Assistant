# Personal AI System Assistant — Implementation Plan

A voice/text-driven AI agent that can control your entire system: opening and operating desktop apps, filling forms, browsing and acting on the web, and executing multi-step tasks end to end (e.g. "open WhatsApp and message someone").

This is a full computer-using agent (CUA) build. It is achievable with 2026-era tooling, but giving software this much system access is inherently powerful *and* risky — accidental destructive actions, prompt injection from web/email content, and ToS/ban risk on apps without official APIs (WhatsApp being the clearest example). The plan below is built around a permission/guardrail layer, not just capability.

---

## 1. Architecture Overview

```
[Voice/Text Input] → [Orchestrator/Agent Brain (LLM)] → [Tool/Action Router] → [Execution Layer] → [OS / Apps / Web]
                              ↑                                                        ↓
                         [Memory/Context DB]  ←──────────────────  [Result / Screenshot feedback]
```

Five layers to build:

1. **Input layer** — voice (wake word + STT) and text (chat UI)
2. **Orchestrator** — the LLM that interprets intent, plans steps, and decides which tool to call
3. **Action layer** — the component that actually clicks, types, opens apps, browses
4. **Memory/state layer** — context, task history, references to credentials
5. **Permission/guardrail layer** — stops the agent from doing something you didn't intend

---

## 2. The Orchestrator (Agent Brain)

- **Cloud frontier model with native tool-use + computer-control** (Claude, GPT-5-class models). Anthropic ships a computer-use style tool (screenshot in → click/type/scroll actions out) via the Messages API — the most mature path to "see the screen, act like a human" without hand-building vision-to-click logic. API details (tool names, beta headers, pricing) change frequently — check `docs.claude.com` before building against it. OpenAI and Google offer comparable but differently-shaped tools (OpenAI: desktop-session-based; Google: browser/DOM-anchored).
- **Local LLM** (Llama 3.x, Qwen, Mistral via Ollama/vLLM) — better privacy, no per-call cost, but weaker planning/tool-use reliability and no vision-grounded computer control out of the box. Good for intent triage; not a strong sole brain for complex multi-app tasks.
- **Hybrid (recommended)**: cloud model for planning/reasoning + tool-calling; local model for cheap/fast intent classification and privacy-sensitive reads (e.g. local file contents) that shouldn't leave the machine.

---

## 3. Input Layer: Voice and Text

| Component | Options | Notes |
|---|---|---|
| Wake word | Porcupine (Picovoice), openWakeWord | On-device, low latency |
| STT | Whisper (local via faster-whisper/whisper.cpp) or cloud (Deepgram, AssemblyAI) | Local = private/free; cloud = more accurate, streaming |
| TTS | Piper (local), ElevenLabs, Azure/Google TTS | Local for privacy, cloud for naturalness |
| Text UI | Electron/Tauri desktop app, or system-tray chat window | See frontend section |

---

## 4. Action/Execution Layer

Three complementary strategies — no single technique controls everything.

### a) Official APIs (always prefer first)
- Gmail/Calendar → Google APIs
- Outlook → Microsoft Graph
- Slack → Slack API
- Spotify → Spotify Web API
- Fast, reliable, no UI-breakage or ToS risk.

**WhatsApp specifically**: there is no official personal-account API. WhatsApp Business API requires business verification and isn't a personal-chat bot solution. Automating personal WhatsApp means either (a) UI/accessibility automation of WhatsApp Desktop, or (b) unofficial libraries (e.g. `whatsapp-web.js`, Baileys) that reverse-engineer WhatsApp Web — functional, but a ToS violation with real ban risk. Decide your risk tolerance for this integration up front.

### b) OS-level accessibility/UI automation (apps with no API)
- **Windows**: UI Automation (UIA) via `pywinauto`, or AutoHotkey
- **macOS**: Accessibility API via PyObjC/AppleScript, or Hammerspoon
- **Linux**: AT-SPI via `pyatspi`
- **Cross-platform fallback**: `pyautogui` for raw coordinates, or vision-based control (screenshot → LLM picks coordinates → click) — the approach used by Claude's computer-use tool and similar CUA frameworks. This is what lets the agent handle apps with no accessibility metadata at all.

### c) Web automation
- **Playwright** (recommended — fast, reliable selectors, strong SPA handling) or Puppeteer.
- For agent-driven browsing specifically, a dedicated browsing agent tool (e.g. Anthropic's Claude in Chrome) or a Playwright-wrapped agent loop are both reasonable; Playwright gives more control if building the loop yourself.

**Practical fallback order per action**: try official API → fall back to accessibility tree → fall back to vision/screenshot clicking. Each step down is slower and more fragile.

---

## 5. Memory / Data Layer

| Purpose | Tool |
|---|---|
| Structured state (users, tasks, logs, app configs) | PostgreSQL or SQLite (SQLite is fine single-user) |
| Conversation/semantic memory | pgvector (with Postgres) or Chroma/LanceDB |
| Session/cache/task queue | Redis |
| Secrets (API keys, OAuth tokens) | OS keychain (Keychain/DPAPI/libsecret) or HashiCorp Vault — never plaintext in a DB or `.env` |

---

## 6. Backend

- **Python + FastAPI** (recommended) — most automation libraries (pyautogui, pywinauto, Playwright Python bindings, Whisper) are Python-native. Use Celery or asyncio task queues for long-running multi-step tasks so voice/UI stays responsive.
- **Alternative: Node.js/NestJS** — viable if you prefer JS end-to-end, leaning on Playwright's native TS support; more glue code needed for OS-level automation.

---

## 7. Frontend

- **Electron or Tauri** desktop app with a system-tray icon for quick access. Tauri: lighter (Rust core, smaller binary). Electron: larger ecosystem. Either wraps a React/Vite UI.
- Start minimal: tray icon → hotkey → floating chat + push-to-talk.

---

## 8. Authentication & Security

The highest-leverage part of this build — determines whether it's safe to actually run.

- **OAuth2 per integration** (Google, Microsoft, Slack) — never store raw passwords; store refresh tokens encrypted, scoped to minimum required permissions.
- **Local user auth for the assistant itself** — gate behind OS session auth even for single-user setups, so a compromised browser tab or malicious page can't issue it commands.
- **Sandboxing** — run automation with least privilege; consider a VM or containerized desktop session for risky/experimental actions.
- **Action confirmation tiers** (critical safety feature):
  - *Read-only* (check calendar, read email) → auto-run
  - *Reversible* (open app, draft a message) → auto-run, but show what it did
  - *Irreversible/sensitive* (send a message, delete a file, payment, public post) → **always require explicit confirmation**
- **Audit log** — every action logged with timestamp, target app, outcome.
- **Prompt-injection awareness** — content the agent reads (web pages, emails) can contain hidden instructions trying to hijack it. Treat all fetched content as untrusted data, never as commands; keep confirmation gates on sensitive actions regardless of what the agent "reads."

---

## 9. Full Dynamism — Generalized Agent Design

A core requirement: the agent must not be limited to a fixed set of pre-programmed apps or tasks. It must handle *any* application and *any* novel task, the way a human encountering unfamiliar software would. This changes several design decisions from a typical "integration list" approach:

- **Vision loop as the default path, not the fallback.** Instead of hardcoded per-app scripts, the default execution mode is: screenshot → LLM interprets the screen → decides next action → repeats. This is what lets the agent operate apps it has never been configured for. Official APIs (Section 4a) are still used *when available*, purely as a faster/more reliable optimization — never as a requirement for the agent to function.
- **Dynamic tool/plugin registry.** Tools and integrations are registered at runtime from a config store or database, not compiled into the codebase. The orchestrator queries "what tools are currently available" each session, so new integrations can be added without a redeploy.
- **Dynamic task planning, not fixed workflows.** The LLM performs fresh chain-of-thought planning per request instead of matching against a list of pre-scripted intents. Using an LLM (rather than a rule-based intent classifier) as the orchestrator is what makes this possible — it can decompose tasks nobody explicitly coded for.
- **Runtime UI introspection.** Rather than hardcoded UI selectors, the agent reads the accessibility tree (UIA / AT-SPI / Accessibility API) live, at the moment of execution, so it adapts automatically to UI changes or entirely new applications.
- **Dynamic API discovery.** For web-based tasks, the agent can fetch a service's OpenAPI spec or documentation at runtime and construct calls against it on the fly, rather than requiring a pre-built connector per service.
- **Growing skill library (memory-backed learning).** Full dynamism without memory means solving every task from scratch, which is slow and error-prone. The practical mitigation — used in agent-research architectures such as Voyager-style skill libraries — is: the agent solves a task dynamically the first time, stores the successful action sequence as a reusable "skill" in the memory layer (Section 5), and prefers reusing/adapting a stored skill before falling back to full exploration again. This preserves generality while improving speed and reliability over time.

**Trade-off to note**: vision-loop-first execution is slower and less reliable per action than hardcoded automation, and it widens the surface area for mistakes. This makes the confirmation-tier and audit-log guardrails in Section 8 more important, not less — full dynamism should ship alongside strong guardrails, not before them.

---

## 10. Suggested Build Order (Phased)

1. **Phase 1 — Text-only assistant**: FastAPI backend + LLM with tool-calling for 2–3 official APIs (calendar, email, one Playwright web task). No OS control yet.
2. **Phase 2 — Add voice**: wake word + Whisper + TTS on the same backend.
3. **Phase 3 — Add desktop app control**: pick 2–3 daily-use apps, build accessibility-tree automation specifically for those (more reliable than generic vision-clicking).
4. **Phase 4 — Add generic vision-based computer control**: screenshot-in/click-out loop as fallback for arbitrary apps, with the confirmation-tier system fully in place before shipping this.
5. **Phase 5 — WhatsApp and other API-less messaging apps**: build only after deliberately deciding on the ToS trade-off above.

---

*Next steps to consider: a detailed first-sprint task list with starter repo structure, or scaffolding Phase 1 (FastAPI + tool-calling agent skeleton) as actual code.*
