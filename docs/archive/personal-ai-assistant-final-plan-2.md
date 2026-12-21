# Personal AI System Assistant — Final Implementation Plan

A fully dynamic voice/text-driven agent that controls web and Windows desktop applications end to end — opening/closing apps, filling forms, clicking, typing, and completing multi-step tasks — built to run within a ₹500/month budget using API-only inference (no local model training required to start).

---

## 0. North-Star Requirements (Canonical Scope — Do Not Narrow)

This section is the authoritative spec. Any implementation, plan, or self-reported "acceptance test" must be checked against this list before being trusted.

- **Universal, not app-specific.** The agent must operate *any* Windows application and *any* website/web application — including but never limited to WhatsApp, Instagram, Google Classroom, ChatGPT, or any other named example. Named apps in this document are illustrations, not the target scope. **No per-app or per-feature code may be written for any application, ever.** If a task can't be done generically, the fix is a better generic capability (better UI-tree parsing, better vision fallback, a new generic primitive) — never a new function for that one app.
- **Full feature reach.** Anything a human can do manually in an application — sending/deleting messages, filling forms, making calls, uploading files, changing settings — the agent must be able to do by discovering the relevant control at runtime, not by having that specific action pre-coded.
- **Cross-user.** Must run correctly for any Windows user account on the machine — no hardcoded paths, credentials, or screen assumptions tied to one user/profile.
- **Cross-version.** Must work across supported Windows versions (10 and 11 at minimum) by relying on stable OS APIs (UI Automation, Win32), not version-specific hacks.
- **Cross-browser.** Web control must work through whichever browser the user actually uses and is already logged into (Chrome, Edge, Brave, and, where feasible, others) — not a blank, logged-out automation-only browser instance.
- **Autonomous, with mandatory checkpoints on destructive actions.** The agent completes multi-step tasks without step-by-step hand-holding, but any irreversible action (delete, send, pay, submit) always requires an explicit confirmation step *and* a post-action verification that the action actually happened as intended.
- **Fully dynamic execution.** Every action is grounded at runtime from what's actually on screen/in the DOM — never from a hardcoded coordinate, a hardcoded selector list, or a hardcoded phrase-to-function map baked into a prompt.

---

## 1. Architecture Diagram

```mermaid
flowchart TD
    A[Voice / text input] --> B[Planning orchestrator<br/>Cheap API LLM]
    B --> C[Action tool layer<br/>Custom action functions]
    C --> D[Web automation<br/>Playwright + DOM tree]
    C --> E[Windows automation<br/>UIA via pywinauto]
    D --> F[Windows apps & websites]
    E --> F
    M[Memory & skill library] --> B
    G[Guardrail layer<br/>Confirmation tiers, audit log] --> C
```

**Flow summary**: input (voice or text) reaches the planning orchestrator (a cheap hosted LLM), which decides what to do and calls into a custom-built action tool layer. That layer routes to either web automation (Playwright, reading the page's accessibility/DOM tree) or Windows automation (UI Automation via `pywinauto`), both of which act directly on real apps and websites. A memory/skill library feeds prior successful action sequences back into the orchestrator, and a guardrail layer sits in front of every action the tool layer executes, enforcing confirmation on anything irreversible.

---

## 2. Technology Stack

| Layer | Recommended | Alternative | Notes |
|---|---|---|---|
| Planning/orchestrator LLM | DeepSeek V4-Flash or similar cheap API (~$0.14/$0.28 per 1M tokens) | Gemini Flash-Lite, GPT-5.6 Luna | 10–20x cheaper than frontier models; sufficient for planning/tool-calling |
| Voice STT | Whisper (local, via faster-whisper) | Cloud STT (Deepgram) | Local avoids per-call cost |
| Voice TTS | Piper (local) | ElevenLabs, Azure TTS | Local for zero recurring cost |
| Web automation | Playwright (Python) | Puppeteer, Browser Use (framework) | Accessibility-tree-first, not screenshot-first |
| Windows automation | `pywinauto` (UI Automation) | AutoHotkey, UFO³ patterns | Text-based UIA tree, cheap and reliable |
| Vision fallback (rare cases) | UI-TARS (self-hosted, open-source) | Vision call via the same cheap API | Only for apps with no accessible UI tree |
| Backend | Python + FastAPI | Node.js + NestJS | Best fit with pywinauto/Playwright/Whisper, all Python-native |
| Task orchestration | asyncio task queue, or Celery for longer tasks | — | Keeps voice/UI responsive during multi-step tasks |
| Structured data | SQLite | PostgreSQL | SQLite is sufficient for single-user; Postgres if scaling to multiple users |
| Memory/skill library | SQLite table + simple embedding search, or Chroma | pgvector | Stores reusable action sequences per app |
| Secrets | OS keychain (Keychain/DPAPI/libsecret) | HashiCorp Vault (multi-user/product stage only) | Never plaintext `.env` for tokens |
| Frontend | Electron or Tauri (system tray + chat/voice window) | Simple local web UI | Tauri is lighter-weight if binary size matters |
| Training compute (later, optional) | Free-tier Colab/Kaggle GPUs | Rented RunPod/Vast.ai A100 (~$0.60–1.39/hr) | Only needed once you decide to fine-tune a grounding model for high-frequency apps |

---

## 3. Full Dynamism — Generalized Agent Design

- **Vision loop as fallback, accessibility tree as default.** Default execution reads the DOM (web) or UI Automation tree (Windows) as compact text — cheap, reliable, and works with any well-built app without pre-configuration. Screenshot-based vision calls are reserved for apps with no usable accessibility tree.
- **Dynamic tool/plugin registry.** Tools are registered at runtime from config, not hardcoded — new integrations can be added without a redeploy.
- **Dynamic task planning.** The LLM plans fresh per request rather than matching fixed intents, so it can handle tasks nobody explicitly programmed for.
- **Runtime UI introspection.** The agent reads the current app's accessibility tree live, at execution time, adapting automatically to UI changes or entirely new apps.
- **Dynamic API discovery.** For web services, the agent can fetch OpenAPI docs at runtime rather than requiring a pre-built connector per service.
- **Growing skill library.** Successful action sequences are cached and reused before falling back to full exploration again — this is what keeps the system fast over time without sacrificing generality.

---

## 4. Web + Windows Execution Strategy

**Practical fallback order per action:**
1. Official API, if one exists for the target service (fastest, most reliable, no ToS risk)
2. Accessibility tree (DOM for web, UIA for Windows) → cheap text-only LLM call
3. Cached selector from a previous successful run → no LLM call at all
4. Screenshot → vision model (UI-TARS or general vision API) — fallback only

**Relevant existing tools for reference/reuse** (not required, but worth studying or building on top of):

| Tool | Covers | Use for |
|---|---|---|
| UI-TARS | Vision-based control, web + native Windows apps | Vision fallback model, or reference architecture |
| Browser Use | Model-driven browser automation on Playwright | Web automation layer reference |
| Agent S3 | Cross-platform desktop agent framework | Alternative to building your own Windows layer |
| UFO³ (Microsoft) | Windows-centered agent orchestration | Reference for Windows-native design patterns |
| OpenAdapt | Demonstration-based automation with verification | Reference for the skill-library/replay design |
| Stagehand / Playwright MCP | AI-assisted Playwright wrappers | Deterministic steps mixed with AI-chosen actions |

**Windows-specific caveat**: Win32, WPF/UWP, and Electron apps expose automation differently. UIA covers most cases; expect some legacy Win32 apps to need the vision fallback.

**WhatsApp caveat** (unchanged from earlier discussion): no official personal-account API exists. Automating it means UI automation of WhatsApp Desktop, or unofficial libraries carrying real ToS/ban risk — decide this deliberately, later, not as part of the initial build.

**Browser control must attach to the user's real, logged-in browser, not a fresh automation instance.** Playwright's default `launch()` creates a blank, logged-out profile — unusable for tasks like submitting to Google Classroom, which require the user's existing Google session. Instead:
- For Chromium-based browsers (Chrome, Edge, Brave): connect to the user's already-running browser via `connect_over_cdp` (Chrome DevTools Protocol attach), using the browser's `--remote-debugging-port`, so the agent operates the real, already-authenticated session.
- For non-Chromium browsers (Firefox, Safari): no equivalent universal attach exists; fall back to UIA-based automation of the browser window itself (same accessibility-tree approach used for native apps), treating the browser as just another Windows application.

**File discovery must use indexed search, not manual folder crawling.** "Find this assignment file" should query the Windows Search API (`search-ms:` protocol or the Windows Search COM interface) rather than walking the file system — faster, and works regardless of where the user saved the file.

**Scheduled/future-time tasks require a persistent scheduler**, since the agent must still act after the current session ends. Store `{task description, trigger time}` and re-enter the agent loop when it fires, via APScheduler for in-process scheduling, or registration with Windows Task Scheduler for reliability across reboots and logoffs.

---

## 5. Do You Need to Build Custom Tools? — Yes, This Is the Core Engineering Work

The LLM orchestrator cannot act on the system by itself — it only decides *what* should happen. A layer of custom, purpose-built "tools" (functions exposed to the model via function-calling) is required to translate decisions into real actions. This tool layer is not optional and not something you can buy off the shelf — **it is the actual product you're building.**

Minimum required tool categories:

| Category | Example tools | Backing library |
|---|---|---|
| App lifecycle | `open_app(name)`, `close_app(name)`, `focus_app(name)`, `list_running_apps()` | `pywinauto`, OS process APIs |
| Windows UI interaction | `get_ui_tree(app)`, `click_element(id)`, `type_text(id, text)`, `get_element_state(id)` | `pywinauto` (UIA) |
| Web interaction | `navigate(url)`, `click(selector)`, `fill(selector, text)`, `get_page_snapshot()` | Playwright |
| Vision fallback | `screenshot()`, `click_at(x, y)` | UI-TARS or vision API, used only when tree-based tools fail |
| System/file | file read/write, clipboard access | OS-native APIs |
| Guardrail | `request_confirmation(action_description)`, `log_action(action, result)` | Custom, backed by the confirmation-tier and audit-log design |

Each tool needs: a clear function signature (name, parameters, description) that the LLM can call reliably, error handling that reports failure back to the orchestrator so it can retry or ask for help, and — for anything irreversible — a mandatory pass through the guardrail layer before execution.

---

## 6. Authentication & Security

- OAuth2 per third-party integration; refresh tokens encrypted, minimum required scope
- Local OS-session auth gating the assistant itself
- Sandboxing for risky/experimental actions (VM or containerized session)
- **Confirmation tiers**: read-only → auto-run; reversible → auto-run with visible log; irreversible/sensitive → always requires explicit confirmation
- Full audit log of every action taken
- Treat all fetched web/email content as untrusted data, never as instructions (prompt-injection defense)

---

## 7. Budget Strategy (₹500/month)

- Stay **API-only** until real usage data justifies training anything — training is an optimization for a system that already works, not a starting point.
- Cheap API model (DeepSeek/Gemini-Flash class) for planning; accessibility-tree text (not screenshots) for most actions keeps token usage low.
- Log usage as you go — this becomes free training data later.
- Set a hard daily spend cap at the API provider, plus a per-task max-step limit in the orchestrator, to avoid runaway costs on a tight budget.
- Only fine-tune a small grounding model (via free-tier Colab/Kaggle GPUs, later rented GPU if needed) once specific apps show repeated, high-frequency usage that justifies the engineering investment.

---

## 8. Phased Build Order

1. **Phase 1** — Text-only assistant on cheap APIs; 2–3 official API integrations (calendar, email, one Playwright web task). No OS control yet.
2. **Phase 2** — Add voice (wake word, Whisper, TTS).
3. **Phase 3** — Add Windows app control for 2–3 daily-use apps via `pywinauto`/UIA.
4. **Phase 4** — Add generic vision-based fallback control for apps without a usable accessibility tree, with the guardrail/confirmation system fully in place first.
5. **Phase 5** — WhatsApp and other API-less messaging apps, only after deliberately deciding on the ToS trade-off. Built exclusively through generic UIA primitives — no per-app functions.
6. **Phase 6** — Add file search (Windows Search API), the scheduler component, and CDP-attach browser control.
7. **Phase 7** — Cross-user support: per-user config/credential isolation, remove any single-machine assumptions.
8. **Phase 8 (optional, later)** — Fine-tune a small grounding model for your highest-frequency apps once usage data justifies it; consider productization (multi-user, pricing, legal review) as a separate track if extending to other users.

---

## 9. Codebase Audit Findings & Corrective Directives (Current Build)

A review of the uploaded project found the intended architecture partially implemented, but not the code path that actually runs. These are the concrete corrections needed:

- **Two execution engines exist; only one matches this spec.** `main.py` runs `agent_engine.py` → `tool_registry.py` → `tools/windows_ui.py`, which contains ~40+ hardcoded, percentage-of-window coordinate clicks specifically for WhatsApp, plus phrase-to-function mappings baked into the system prompt — a direct violation of Section 0. A separate, mostly-unused module, `computer_use_agent.py`, already implements the correct generic, UIA-first, closed-loop-verified design. **Directive: make `main.py` run `computer_use_agent.universal_agent` as the only engine; delete the hardcoded WhatsApp functions and the phrase-mapping entirely.**
- **Self-reported acceptance tests are not trustworthy as-is.** The project's own audit/acceptance reports test `computer_use_agent.py` directly, not the `main.py` entry point users actually launch — so "100% pass" claims don't reflect the shipped app. **Directive: re-run acceptance tests by launching `python main.py`, and require the raw execution transcript, not a summary.**
- **A live API key was found stored in plaintext in a committed file (`settings.json`).** **Directive: rotate the key immediately, remove the file from git tracking and history, and move all keys to environment variables or the OS keychain.**
- **No cross-user support exists.** No per-user config/credential isolation was found anywhere in the codebase. **Directive: treat this as unstarted work, not a small fix — see Phase 7.**
- **Guardrail tiers are reasonably well implemented** (`guardrails.py`'s 3-tier confirmation system) and can stay as the security layer once wired to the single correct engine.
