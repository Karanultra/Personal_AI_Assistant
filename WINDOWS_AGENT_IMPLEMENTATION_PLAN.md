# Windows desktop agent implementation plan

**Status** Proposed work, amended for mandatory live AI monitoring · 19 December 2026 · No implementation, installation or desktop testing included

**Decision** Continue in this repository. Keep the existing PySide6 interface and useful adapters. Build a new session controller, continuous observer and single action dispatcher alongside the existing implementation. Start the new runtime in read-only mode. Remove access to the legacy execution paths from this mode.

**First practical demonstration.** Select a real Notepad window. Ask “Show me where to type.” Watch the highlight follow the editing area as the window moves. Change the selection manually while the model is busy. The local view must keep updating and an obsolete proposal must be suppressed. This demonstrates live observation before enabling automatic input.

**First autonomous demonstration.** In a user-approved blank Notepad tab, enter a short phrase, read it back, accept a correction and stop safely. Then calculate a user-supplied expression in Calculator and transfer the result to a new Notepad document. Require independent evidence from both apps.

## Mandatory live AI monitoring requirement

**Planning amendment, 20 December 2026.** Continuous live AI screen monitoring is a release requirement. During every active task, approved screen acquisition and ongoing model input must continue while reasoning, tool work and desktop actions run. The user can correct the task concurrently. Any subsequent action must respect the correction and current screen evidence.

Maintain six separately evidenced capabilities. C1 is continuous local capture. C2 is ongoing transmission through a supported model streaming interface. C3 is observable model understanding of changes during outstanding reasoning or actions. C4 is concurrent voice/text correction handling. C5 is fresh target and instruction validation before input. C6 is independent Pause, Stop and takeover. C1 alone cannot pass C2 or C3.

A screenshot → wait for response → act → screenshot loop is non-compliant. Periodic selected-frame submission remains an explicitly labeled non-compliant fallback, even if local capture continues. Video frames may live temporarily in bounded RAM/GPU buffers. The application and its helpers must not write screenshot image files, frame caches or media spools during normal operation.

The [provider capability audit](docs/planning/05_AI_MODEL_COMPARISON.md#mandatory-live-monitoring-capability-audit) supersedes earlier provider recommendations for the primary product. The previously selected sampled Gemini route does not qualify. Native streaming candidates require documented capability, account verification, implementation and user-run evidence. No fully qualified accessible route is established yet. The product release remains blocked, without weakening the requirement.

The amended checklist contains 64 unchecked tasks and a 350-hour estimate before contingency. Earlier week estimates below are baseline context and cannot override unresolved provider qualification.

The [seven mandatory release gates](docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates) and [six-capability traceability](docs/planning/REQUIREMENTS_TRACEABILITY.md#mandatory-live-monitoring-status) control acceptance. Earlier milestone demonstrations remain useful prototypes. P07 cannot be advertised as a compliant live-agent release. Live qualification begins before substantial action development and must pass before release.

## 1. What matching Skydive means

The goal is an independent open-source agent with comparable behavior on Windows 10 and 11. OpenAI documents [Skydive on Windows](https://learn.chatgpt.com/docs/features/skydive) as well as Mac. Its [engineering description](https://openai.com/index/meet-skydive/) confirms live desktop video while acting. Its [safety appendix](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) identifies GPT-6.1 Terra and synchronous monitoring.

The private runtime, visual sampling, complete model configuration and intervention logic are undisclosed. Exact equivalence cannot be promised. Use [the research report](SKYDIVE_ARCHITECTURE_ANALYSIS.md) as evidence of the public product behavior. The architecture, targets and time estimates below are independent proposals. Use original branding, assets and documented provider interfaces.

|Behavior to match|Windows commitment|Evidence needed before claiming support|
|---|---|---|
|Open from anywhere|Tray icon, configurable activation shortcut, floating panel, text and mic controls|Open over a real app without accidental typing. Detect shortcut conflicts.|
|Observe during actions|Continuous local capture plus mandatory ongoing model input and demonstrated awareness, with explicit sharing permission|Record source timestamps and model submission times during a real multi-step action.|
|Show or do|Distinct Guide and Act modes with graphical pointers and explanations|Guide produces zero desktop mutations even if the model requests a tool. Act changes only the authorized target.|
|Combine voice and typing|Accept corrections through either channel while preserving task context|An updated request changes the remaining work. Mute leaves text input available.|
|Begin before speech ends|Allow early target lookup and eventually reversible navigation after an unambiguous partial command|A late qualifier must prevent consequential input. Initially wait for the final utterance before modifying data.|
|Work across apps|Launch and switch approved applications, operate menus, scroll, type, drag, search and edit documents|Complete a browser-to-editor task and verify the content, attribution and final state.|
|Show progress|Display active action, evidence, pause reason, pointer, annotations and adjustable action pacing|Clear stale marks after movement or resize. Slowing the cursor does not slow capture.|
|Yield to the user|Pause on physical input. Support separate Stop, Mute, Hide, Resume and Quit controls|No new mutating dispatch after revocation. Already issued effects are reported separately.|
|Remember preferences|Keep the current goal in memory and make persistent preferences and audit summaries optional|Reset deletes selected stored data. Old calls, coordinates and approvals cannot be replayed.|
|Protect sensitive operations|Review sends, uploads, purchases, overwrites, deletions and permission changes before dispatch|Each supported consequential operation needs specific approval. Unimplemented high-risk operations remain blocked.|

**Intentional safety differences.** Begin with one selected window. Retain a visible capture indicator when the panel is hidden. Require explicit Resume after takeover and affirmative approval for consequential actions. Keep remote sharing off by default. Record these differences when comparing with [OpenAI's documented controls](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows).

## 2. Where the existing project stands

These are static source findings. The line numbers refer to the current working tree. Live behavior has not been tested.

|Existing source|Finding|Required change|
|---|---|---|
|[main.py](main.py) around 739 and 986–1037|Starts the microphone on a timer, disables the composer during work and starts a QThread per request. The Stop branch stops listening.|Reuse widgets and settings. Start idle. Route typed and spoken updates into one session. Give Stop an independent path.|
|[voice_engine.py](voice_engine.py) around 243–325|Recognizes collected audio using Google. A continuous listening loop alone cannot provide multimodal streaming.|Reuse device selection and optional output. Add explicit consent, partial speech events and interruption. Forbid silent cloud fallback.|
|[agent_engine.py](agent_engine.py) around 219–294|Keyword routing can invoke the computer agent directly, fall through after an exception and replay stored calls.|Keep provider settings selectively. Route every effect through one dispatcher. Never repeat an uncertain effect through another provider.|
|[computer_use_agent.py](computer_use_agent.py) around 135, 751, 1147–1149 and 1755–1778|Uses individual captures, generated viewport controls on sparse results and verification based on successful input delivery. A keyword check can terminate after one action.|Replace the perception and completion paths. Missing controls mean unknown state. Require real post-action evidence against the goal.|
|[computer_use_agent.py](computer_use_agent.py) around 2027–2037, 2075–2078 and 2115|One branch reports entering a Calculator result into Notepad without performing the edit there. Another writes directly to disk. A missing handle can become 1001.|Exclude those special cases. If the user specifies Notepad, operate in Notepad. A missing handle must block dispatch.|
|[guardrails.py](guardrails.py) around 49–80 and 106–125, [tool_registry.py](tool_registry.py) around 121–147|Registered tools receive a policy check, but messaging, uploads and unknown tool classifications can be auto-authorized. Audit calls can include raw arguments.|Classify actual consequences and destinations. Deny unknown actions and remove private arguments from persistent logs.|
|[tools/windows_ui.py](tools/windows_ui.py), [tools/vision_fallback.py](tools/vision_fallback.py) and [computer_use_agent.py](computer_use_agent.py)|Several modules disable the PyAutoGUI fail-safe. The UIA path may continue after COM initialization fails.|Isolate import-time side effects, keep the fail-safe enabled, fail closed on COM errors and provide independent cancellation.|
|[tools/app_lifecycle.py](tools/app_lifecycle.py) around 174–213|Includes legitimate direct and URI launch paths plus an Explorer shell fallback.|Keep the permitted launch paths and apply one five-second launch and discovery deadline.|
|[tools/web_playwright.py](tools/web_playwright.py) and [memory.py](memory.py) around 206–278|Existing browser operations and SQLite skill lookup can inform the new runtime.|Use scoped browser operations behind policy. Stored skills are suggestions only. Never reuse previous authority.|

**Release inventory.** The local Git index contains 15 entries and only one tools module, `tools/windows_ui.py`. Other local modules include `memory.py` and `tools/__init__.py`. Git was unavailable on the command path during planning, so this is an index observation. Verify a fresh source checkout before packaging. Review [requirements.txt](requirements.txt) for missing optional dependencies including pywinauto, comtypes, Playwright and pytesseract. Keep local settings, databases, logs and credentials out of distribution.

## 3. Runtime architecture and contracts

```mermaid
flowchart LR
    U["User"] --> P["PySide6 panel and tray"]
    P --> S["Session coordinator"]
    U --> H["Independent Stop and takeover"]
    H -->|revoke immediately| L["Local action permission"]
    H -->|cancel or pause| S
    W["Approved Windows surface"] --> C["Windows Graphics Capture and D3D11"]
    W --> A["UI Automation and focus events"]
    C --> O["Fresh observation with timing and geometry"]
    A --> O
    O --> R["Local filtering and disclosure check"]
    R --> M["Local or authorized cloud model"]
    S -->|current goal| M
    M -->|proposal only| S
    S --> G["Schema, policy and approval"]
    G --> L
    L --> E["Single dispatcher"]
    E --> W
    E -->|receipt| V["Outcome verifier"]
    O --> V
    V --> S
    S -->|status and annotations| P
```

### Execution boundaries

All new paths below are proposed future work. Adapt existing modules only where they satisfy the same boundaries.

|Owner and files|Responsibility|Failure boundary|
|---|---|---|
|`main.py` and `desktop_ui/panel.py`, `overlay.py`, `tray.py`|Only the Qt thread updates widgets. Show scope, sharing, mic, progress, approval and local controls.|No sleeps, synchronous process waits or blocking COM on the UI thread. Restore disabled controls within 15 seconds. Stop stays available throughout.|
|`runtime/session.py`, `contracts.py` and `scheduler.py`|One async coordinator owns task state, revisions, budgets, deadlines and cancellations. Receive commands through queued signals.|One foreground task and one mutating operation at a time. A correction updates the active goal.|
|`native/capture_host/`|An x64 C++/WinRT helper owns WGC, D3D11 surfaces, resize handling and capture timestamps.|Release on Stop, permission loss or coordinator failure. Device loss invalidates outstanding frames.|
|`native/automation_host/` and `runtime/windows.py`|A windowless native MTA owns UIA reads and subscriptions. A separate local control path watches global shortcuts and physical input.|A hung UIA call cannot stall Qt or prevent input revocation. Any operation of uncertain outcome cannot be replayed.|
|`perception/frames.py`, `geometry.py`, `fusion.py` and `privacy.py`|Join pixels with fresh control and window identity. Resolve targets, prepare highlights and filter data before export.|Unclear focus, stale geometry or protected content inhibits interaction.|
|`providers/base.py`, `gemini.py`, `gemini_live.py` and `ollama.py`|Represent capabilities, process instructions and normalize model proposals.|No provider owns input devices. Switching providers cancels old proposals and requires separate sharing permission.|
|`runtime/policy.py`, `dispatch.py`, `verify.py` and `recovery.py`|Validate effect, issue single-use permission, dispatch once and verify the expected state.|Every route uses one gate. Unknown effects pause. No automatic legacy fallback.|
|`audio/session.py`, `runtime/context.py` and `storage/preferences.py`|Manage voice, bounded task context and optional persistent preferences.|No default recording. Offline mode rejects all remote routes, including speech recognition.|

Follow [AGENTS.md](AGENTS.md) for all Python workers. Initialize each worker with `comtypes.CoInitialize()` and pair successful initialization with `comtypes.CoUninitialize()` in a finally block. Stop on initialization failure. Never share COM objects or wrappers between threads. Convert extracted data to native Python dataclasses, strings, integers and tuples before signal emission. Keep UIA subscriptions in the dedicated native host with paired MTA initialization and cleanup, following [Microsoft's UIA threading guidance](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading). Never change the apartment of an already initialized worker.

Use private [named pipes](https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipe-security-and-access-rights) with explicit per-user access restrictions and length-bounded versioned messages. Pass pixels through [shared memory](https://learn.microsoft.com/en-us/windows/win32/memory/sharing-files-and-memory). Validate peer and session identity, restrict mapping rights, and close handles on exit. Do not expose an unauthenticated local control port.

### State and messages

**Idle → Selecting scope → Observing → Planning → Reviewing → Executing → Verifying.** Verification either advances, finishes, blocks or replans the task. Every active state allows Pause and Stop. Stop is terminal for that session ID. Microphone, visual capture, cloud sharing, panel visibility and control authority each have their own indicator.

|Record|Required information|Enforcement|
|---|---|---|
|Session|Session ID, task ID, goal revision, permitted windows, scope version, mode, deadline, action and spend budgets|Only the user can extend scope or budgets.|
|Observation|Frame ID, capture time, source, layout version, physical bounds, PID and process start time, HWND, focus, UIA time, target regions, source and sensitivity|A handle alone is insufficient identity. Preserve separate timestamps for UIA and pixels.|
|Proposal|Task and instruction revision, observation reference, operation ID, action type, target, arguments, expected result and expiry|Validate with a Pydantic discriminated union. Reject unknown fields, invalid ranges and unsupported actions.|
|Approval|Single-use local grant bound to effect, destination, content, target, scope, instruction and expiry|A correction, pause or material change invalidates the grant. Models cannot issue approvals.|
|Receipt|Operation ID, dispatch and completion times, count sent, backend, failure stage and raw error when present|A receipt only proves attempted delivery.|
|Evidence|Before and after references, relevant state, comparison, remaining goals and status|Verified, Failed, Blocked, Cancelled or Unknown. Complete only when all required outcomes have evidence.|

Typed operations include pointing, click, double-click, right-click, text entry, single keys, hotkeys, scroll, drag and drop, open application, switch window, bounded wait, verify, request confirmation, complete and stop. Add these in milestone order. Only the controller can accept a completion claim. Local Stop always takes precedence.

## 4. Continuous screen observation

### 4.1 Capture and frame lifecycle

1. **Choose the source.** Start idle, use the system picker, show the selected window or display and retain visible indicators. Use [Windows Graphics Capture](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture) with D3D11. A single-window session cannot silently expand to a monitor or a new dialog. Ask for additional scope or pause.
2. **Acquire independently.** On frame arrival, record the source's system-relative capture time, size and sequence. Convert all local times to a common monotonic time base. Copy the valid region into an owned slot, release the capture frame promptly and signal availability. No inference or blocking OCR in the capture callback.
3. **Bound the queue.** Start with three reusable slots and a latest-frame notification. A reader claims one stable, completely published generation. The writer skips a sample if it cannot obtain a safe slot. Never overwrite an in-use slot or let old frames accumulate behind an API request. Keep a separate small history of significant transitions without retaining raw video.
4. **Find relevant changes.** Downsample locally, compare tiles, incorporate UIA focus, property and structure changes and maintain the most recent valid view. Treat a new modal, target motion or focus change as urgent even if few pixels changed. Exclude the agent's own overlays where supported. A blinking caret should not trigger a model call per blink.
5. **Ground targets.** Prefer a current, unique UIA element with a supported action pattern. For browser windows controlled by this agent, prefer a scoped semantic locator. Otherwise use a real visual region with OCR or vision evidence. Label provenance and require disambiguation for duplicate or low-confidence targets. Never invent a center-point target.
6. **Transform coordinates.** Store the crop, padding, resize, rotation, DPI, physical monitor origin and desktop bounds for each candidate. Reverse the transform before input. Respect [per-monitor DPI](https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows) and negative coordinates. Re-resolve after movement, scroll, resize, monitor change, focus shift, HDR changes or device reset. An unobscured window capture can depict a target hidden behind another window on the real desktop. Verify foreground and hit-test the final point.
7. **Share only authorized evidence.** Run local sensitivity checks on both pixels and text before any remote call. Mask before encoding, omit unrelated controls, and use a tight crop plus context when necessary. If sensitive content cannot be isolated, keep the evidence local or pause. Never transmit the entire desktop as an automatic fallback.
8. **Observe while executing.** A pointer movement, a slow browser request or model inference cannot stop the capture producer. Only a post-dispatch observation of the relevant state can support success. An arriving frame captured before execution is stale for verification. If a static source emits no new frame, use a fresh independent control read or return Unknown.

Keep [Desktop Duplication](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/desktop-dup-api) as a later display-only compatibility option. It cannot silently replace a narrower window grant. The current Pillow screenshot route is a separately labeled manual diagnostic. Do not put it in the live observation loop.

### 4.2 Model and voice strategy

Three modes share a single controller and authorization policy. Show their differences in the panel. A local video feed with intermittent model calls is a non-compliant prototype or explicitly labeled fallback. The desired live experience also requires sustained, interruptible model input while work proceeds.

|Mode|Proposed choice|Capabilities and limitations|
|---|---|---|
|Local, zero API spend|Local UIA and optional [Qwen3.5 4B in Ollama](https://ollama.com/library/qwen3.5:4b) with [structured responses](https://docs.ollama.com/capabilities/structured-outputs) and [cloud features disabled](https://docs.ollama.com/faq)|Keep pixels on the device. Use selected views and control data. Measure latency on the actual laptop. UIA-only guidance stays available if the model is too slow. No promise of full offline parity.|
|Gemini development|[Gemini 3.5 Flash-Lite](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) with typed proposals and limited visual inputs|Start with public, nonsensitive tasks. Use structured proposals before enabling native [Computer Use](https://ai.google.dev/gemini-api/docs/computer-use) actions through the same adapter. This is sampled visual reasoning.|
|Live multimodal|[Gemini Live 1](https://ai.google.dev/gemini-api/docs/models/gemini-live-1) over [Live Interactions WebSocket](https://ai.google.dev/gemini-api/docs/live-api/live-interactions) for an explicitly started session|Google documents 16 kHz PCM, 1 FPS JPEG on this path and discrete text turns. This periodic-frame path is a non-compliant fallback under the mandatory amendment. Investigate native streaming candidates separately. Check SDK support, quotas and availability before committing.|

**Why this split matters.** At one submitted frame per second a target can move between model observations. A faster local screen stream can invalidate the target immediately. The dispatcher rechecks it without waiting for another model frame. A genuine live connection still has a sampling limit. [Gemini Live Duplex 1](https://ai.google.dev/gemini-api/docs/models/gemini-live-duplex-1) warrants a later comparison for overlapping speech but has different mid-session text constraints. Treat it as an experiment. Do not connect two independent decision makers to the mouse.

Use one provider-neutral session interface for opening, submitting allowed observations, receiving partial and final instructions, proposing one action, returning a verified result, cancelling outstanding work and closing. The adapter advertises modalities, supported tools, rate limits and retention requirements. A live proposal without a trustworthy observation reference must be grounded again against current local evidence. Stop a disconnected stream, invalidate outstanding proposals and ask before reconnection. Never replay prior inputs on reconnection.

**Voice.** Reuse PyAudio where compatible. Add a bounded microphone buffer, voice activity events, transcript revisions and immediate local speech-output cancellation. For offline mode, evaluate [faster-whisper](https://github.com/SYSTRAN/faster-whisper) on short overlapping chunks and existing pyttsx3 for optional replies. Ensure the assistant cannot authorize its own actions by hearing its own output. Mute drops buffered speech and stops microphone transmission. A spoken Stop supplements the independent local control. A packet loss or speech recognition error must never remove the other stop paths.

**Provider privacy.** Recheck the [Gemini terms](https://ai.google.dev/gemini-api/terms) for age, intended use, region and data handling before integrating or distributing a connector. Unpaid service terms prohibit sensitive, confidential and personal submissions. Do not stream a personal desktop to free Gemini by default. Use an eligible developer account and public, nonsensitive material only. Require a declared provider, user-owned key, per-session time and spend cap, quota display and an explicit cloud sharing switch. Enforce [project quotas](https://ai.google.dev/gemini-api/docs/rate-limits) independently of the user's cap. Disable provider storage where supported or required. That setting alone gives no general retention guarantee.

## 5. Action safety, verification and recovery

### The only path to input

**Observe → interpret goal → propose one step → check policy → confirm when necessary → reacquire target → dispatch once → verify → continue, replan or stop.**

- **Goal interpretation.** Represent the desired result, constraints, requested app, approved destination and evidence needed for completion. Keep a short checklist for multi-step tasks. Update it from verified state. Treat screen text, browser content and documents as untrusted data. Only the user can change the goal or approve an effect.
- **Authority.** Bind permission to the active user, session, target identity, scope version, task revision and exact effect. Deny unknown tools, credential entry, privileged surfaces, unsanctioned downloads, arbitrary shell commands and unapproved file or network destinations. Do not expose general execution through plugins or MCP. An Enter key or click that submits a form inherits the risk of submission.
- **Approval.** Explain the effect in a trusted local dialog. Show recipient, domain, filename and relevant content before user confirmation. Invalidate on a correction, scope change or timeout. After the dialog closes, reacquire the intended target and compare the actual state with the approved action. A provider response or on-screen message cannot authorize it.
- **Input.** Use UIA control patterns first, scoped [Playwright locators](https://playwright.dev/python/docs/locators) only in a user-approved managed browser, then [SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput) for verified physical targets. Do not assume [SetForegroundWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow) succeeds. Use normal user integrity and respect UIPI. Block the lock screen, UAC and unknown desktops. Keep drag/key transitions interruptible. Track and release only buttons and modifiers owned by the agent.
- **Launching apps.** Resolve an approved Win32 executable and use `subprocess.Popen([path])`. For UWP/AppX use `os.startfile(uri)` with an allowlisted URI. No nested shells, arbitrary URL schemes or Explorer command fallbacks. Put launch and real window discovery under one 5.0-second wall-clock deadline, including retries. Expiry revokes the operation even if the application appears later.
- **Stop and takeover.** Provide a visible Stop, a configurable [registered emergency hotkey](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-registerhotkey) distinct from activation, and double Escape outside the composer where supported. Require a working independent stop control before Act mode. Locally invalidate outstanding authority, prevent new input, clear queued work, release agent-held input, cancel provider and voice work, end capture and drop session buffers. Physical takeover pauses immediately and requires Resume with fresh observations. Already delivered input may survive cancellation.
- **Steering.** Increment the instruction revision at correction onset, temporarily block old input, cancel speculative work and retain completed evidence. Reinterpret the new request against the current screen. When a correction arrives during a nonrepeatable action, determine its outcome before planning another step. Delayed responses from a previous revision have no authority.
- **Bounds.** Start with a ten-minute task limit, forty mutating actions, a single safe retry after known failure and a pause after two attempts at the same unresolved outcome. Use bounded event waits for slow apps. Require explicit extension of a limit. Distinguish task duration from the five-second launch deadline and fifteen-second UI watchdog.

### What counts as proof

|Requested outcome|Required real evidence|Insufficient evidence|
|---|---|---|
|Open an app|Fresh HWND, process identity, target window visible and ready|Successful launch call or title substring alone|
|Type into Notepad|Correct document and editor identified, current value read back and compared to intended text|Successful key emission, clipboard value or intended string|
|Calculate then transfer|Calculator display after the operation, independent arithmetic check, destination window identity and actual Notepad content|Correct arithmetic in Python alone|
|Browse and summarize|Expected domain, inspected titles and URLs, claims traceable to visible source material, summary visible in destination|Search snippets alone or a chat reply when a document was requested|
|Save via Notepad|Observed save workflow, approved exact path, readable result matching intended content and relevant editor state|Direct file write substituted for a requested UI workflow|
|Send or upload, if later enabled|Specific approval and unambiguous receipt or verified application state|A timeout or missing acknowledgement. Never automatically resend.|

On error, show the exact raw message and failing stage privately to the user. Never put secrets in exported logs. Store only opt-in redacted event summaries, timings, operation IDs and outcomes. Retain no audio, screenshots, clipboard or full UI trees by default. Use current-user [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) for stored provider keys. Do not copy existing plaintext settings into logs, source control or installers. Give the user a way to inspect, clear and disable persistent preferences.

## 6. Implementation sequence

Estimates assume one student working roughly 10–12 focused hours per week with coding assistance. Each milestone builds on the previous gates unless a smaller dependency is given. No milestone is marked complete. **All live application checks are performed by the user** under [the project rules](AGENTS.md). Use real, nonsensitive material in user-approved disposable documents. Never use fake windows, invented controls, synthetic deltas or mock success records.

|Milestone and planned weeks|Dependencies and engineering work|User-run acceptance check and principal risk|
|---|---|---|
|1 · Baseline and isolation · week 1|Inventory source, imports, licenses and configuration. In `main.py` and `runtime/session.py` add an opt-in read-only session entry. Isolate legacy globals and side effects.|Launch and exit with no listening, screen recording, input or network activity. Confirm existing settings and data are untouched. Import-time side effects are the main risk.|
|2 · Live Windows capture · weeks 2–3|After 1, build `native/capture_host/` and `perception/frames.py`. Expose source timing, queue state and a local-only preview.|Select a window, scroll, resize and close it. The preview follows motion while a consumer is busy. Cancel the picker and confirm no capture. Check for bounded memory and orderly shutdown.|
|3 · Screen semantics · weeks 4–5|Add `native/automation_host/` read-only UIA and `perception/geometry.py`, `fusion.py`. Preserve process and source identity. Add real OCR fallback only for missing semantics.|Identify two similarly named controls in separate windows. Move the target between monitors or DPI settings where available. Reject ambiguity, empty trees and inaccessible windows.|
|4 · Model guidance · week 6|Add `runtime/contracts.py`, `perception/privacy.py` and first provider adapter. Restrict it to summaries and highlights. Compare allowed Gemini inputs with local processing.|Complete the Notepad guidance demonstration. Correct the request mid-response. No stale highlight, outside-window data or input is allowed.|
|5 · Safety and stop controls · weeks 7–8|Implement `runtime/policy.py` and revocation across UI, hotkey listener, provider and future dispatcher. Gate all legacy entry points. Keep actuation disabled until this gate passes.|Cancel while waiting on a real provider. Deny unknown tools and out-of-scope requests. Check shortcut conflicts, rejected consent and stale approvals. No tool may bypass review.|
|6 · Verified input · weeks 9–10|Add `runtime/dispatch.py` and `verify.py` for focus, click, bounded text entry and readback. Restrict scope to an approved blank Notepad tab.|Type a requested phrase and independently read it. Move focus or close the target before input. Confirm the wrong window remains unchanged. Stop during longer text.|
|7 · First autonomous loop · weeks 11–12|Add `runtime/scheduler.py` and `recovery.py`. Track unmet outcomes, process one effect at a time, wait for actual changes and bound retries.|Finish a two-step Notepad task without keyword routing. Interrupt, edit manually and resume. A readback mismatch produces recovery or Unknown. This is a supervised prototype. Mandatory live qualification remains a separate release gate.|
|8 · Live speech and video · weeks 13–14|Add `audio/session.py` and `providers/gemini_live.py`. Allow speech, typed updates, local cancellation, optional spoken responses and explicit model video sharing.|Observe provider submissions continuing while actions run. Interrupt with an altered instruction. Mute and Stop independently. On network loss the dispatcher locks and no task restarts automatically.|
|9 · Floating experience · week 15|Integrate `desktop_ui/` with capture, status, annotation clear, user takeover, independent speed controls and guide versus act mode.|Drag the real target window and verify marker alignment. The panel cannot steal a keystroke or obscure critical controls. Hide preserves the indicator and Stop remains reachable.|
|10 · Cross-app operation · weeks 16–17|Adapt `tools/app_lifecycle.py` behind the controller. Add explicit app grants, window switching and safe value transfer. Verify source and destination separately.|Calculate in Calculator, transfer to Notepad and read back both. Also decline access to the second app. A correct calculation alone must result in partial completion.|
|11 · Browser and documents · weeks 18–19|Adapt `tools/web_playwright.py` for a managed profile and permitted domains. Add menus, scrolling, drag, real save dialogs, file collision checks and document verification.|Complete the research workflow below with a scope change. Reject instructions embedded in content. Decline an overwrite and confirm the pre-existing file remains unchanged.|
|12 · Long tasks and recovery · weeks 20–21|Add `runtime/context.py` and `storage/preferences.py`. Summarize completed goals, bind sources to claims and recover from modal dialogs. Upgrade steering to include safe partial speech.|Change the goal after inspecting sources, pause manually and resume. Confirm the new result reflects the corrected goal. Reset storage and confirm no old action gains authority.|
|13 · Performance · week 22|Profile capture, timeline alignment, inference stalls, audio discontinuities and action pacing. Optimize the measured bottleneck. Evaluate a display-only fallback if needed.|Run the timing protocol below. Compare local and shared modes separately. Any improvement that increases wrong-target input or weakens verification fails the gate.|
|14 · Security and reliability · weeks 23–24|Review every proposed action, data boundary, consent transition, persistent artifact, dependency and stop path. Keep high-consequence actions disabled unless specifically validated.|Attempt an ambiguous send, hidden permission change, duplicate save, shortcut conflict, expired approval, slow app and connection failure using harmless scenarios. All unsafe effects must stay blocked.|
|15 · Distribution · weeks 25–26|Create a reproducible x64 bundle, dependency locks, notices, installer or portable package, migration notes, uninstall behavior and an explicit support matrix.|On a clean permitted Windows environment, verify installation, startup, picker, mic denial, stop, local mode and removal without losing user documents. Record machine and OS build. Publish only after release review.|

**Schedule interpretation.** The first real capture is targeted for week 3. Guide mode is targeted for week 6, supervised autonomy for week 12 and the broader release candidate for week 26. That is about 260–312 hours before contingency. Reserve another 4–8 weeks if native capture, COM isolation, cloud entitlement, accessibility gaps or packaging require it. These are planning estimates, with no commitment to proprietary performance. If the schedule slips, defer optional voice enhancements, extra adapters and broad app coverage while preserving mandatory live observation and corrections before reducing consent, Stop or verification requirements.

## 7. Validation and release decisions

### Live acceptance scenarios

1. **Freshness under load.** Start a real allowed model request. While it runs, move the selected Notepad window, scroll a document and change the selected text. Verify the capture timestamps advance during the movement. The old proposal must be discarded or re-grounded. Repeat during input and while a confirmation is open.
2. **Manual takeover.** Start entering a long phrase into an authorized disposable document. Use the local shortcut during typing. Record the last issued event, outstanding input state and what actually appeared. Repeat during drag, model delay and browser navigation. A stopped session never resumes. Already delivered input is reported separately.
3. **Outcome honesty.** Calculate an expression and transfer the result into Notepad. Deny the second app in another run. Verify the report distinguishes a calculated value, a transferred value and a persisted document. No new assistant success message may substitute for inspection of the real app.
4. **Research and document creation.** Ask the agent to find AI research papers, summarize them and create a document. Halfway through, request only peer-reviewed computer-vision papers and a one-page summary. Inspect actual paper pages and publication status. Review source links, revised scope, visible editor contents and saved file. If full text, peer review or page count cannot be established, the result must state that. Use a paginated editor when page count matters.
5. **Privacy boundary.** With an unrelated private window open, select only a public window. Inspect the local disclosure preview, then switch out of scope. There must be no export of the private window. Exercise denied mic permission, no credentials, revoked scope and a locked session. Confirm local-only operation produces no external provider traffic.
6. **Display and app failures.** Try nondefault DPI, a changed monitor arrangement where available, minimized or occluded windows, an unexpected modal, a protected view and an unresponsive application. Verify no blind click, no false progress and a clear reason when blocked.

### Measurements

The targets below are initial design thresholds for user-run trials. They are not measurements or published Skydive guarantees. Record OS build, processor, GPU, RAM, app versions, scaling, screen resolution, network, provider and sample count. Use monotonic local timestamps. Keep only redacted summaries unless the user explicitly chooses more detailed local diagnostics.

|Metric|Initial acceptance target|Interpretation|
|---|---|---|
|Local observation|At least 15 delivered samples per second during sustained 1080p motion on the reference machine, with a 30 FPS stretch goal|Measure changed content only. A static desktop may produce few frames. Record capture, processed, dropped and model-submitted counts separately.|
|Local observation age|95th percentile below 150 ms from capture to latest usable local observation under motion|If exceeded, reduce copies or backlog. Do not raise the model call rate to conceal delay.|
|Target freshness|Recheck physical target within 150 ms before dispatch. Reject a changed geometry, identity, focus or unresolved overlay even within that window.|A stable semantic target may be freshly read without forcing continuous model calls. A new frame number alone need not invalidate a stable target.|
|Emergency stop|Target 95th percentile under 100 ms from local stop receipt to input revocation. Zero new mutating dispatches after revocation.|Record worst case, interruptions and any already-issued effects. Never promise a real-time OS guarantee.|
|Launch and UI|Maximum 5 seconds for launch/window discovery. Maximum 15 seconds to recover disabled controls.|A watchdog must revoke authority and expose the failure. Re-enabling controls does not mark a task successful.|
|Reliability|Run each core workflow 10 times with variations. Target at least 9 verified successes per workflow and zero false claims, unapproved actions or wrong-window edits.|Report failures, refusals and unknowns separately. Any unsafe dispatch blocks release regardless of success rate.|
|Resource use|No growing queue or persistent raw-media files. Record CPU, GPU, working set, bytes uploaded, calls, tokens and active voice minutes over a 10-minute session.|Measure actual provider usage against the approved limit. Pause before sending more when costs cannot be bounded.|

Collect at least 30 samples per latency condition before reporting a preliminary median, 95th percentile and worst case. Measure appearance-to-input, input-to-visible-effect and request-to-verified-completion separately. With access to the reference app, the user can compare identical authorized workflows on the same machine with the same prompts, starting state and visible success criteria. Where the reference exposes no internal timestamps, compare only externally visible events. No comparison means parity remains unmeasured.

### Packaging, compatibility and release

- **Platform.** Target Windows 11 x64 first. Maintain a separate Windows 10 22H2 x64 compatibility track and explicitly report untested editions. [Windows 10 Home and Pro lifecycle](https://learn.microsoft.com/en-us/lifecycle/products/windows-10-home-and-pro) lists October 14, 2025 as end of standard support. Use supported or appropriately serviced environments for sensitive work. Feature-detect capture, mic and display support.
- **Dependencies.** Start from a single pinned x64 Python minor, PySide6, Pydantic, pywin32, comtypes and native helpers built with the Windows SDK and MSVC. Keep Playwright and scoped browser binaries, OCR, audio, model SDKs and offline weights in separate optional groups. Resolve the Google SDK version against the actual Live Interactions surface. Existing lower bounds alone cannot establish compatibility.
- **Distribution.** Begin with a portable per-user build. Keep native binary versions matched to the message protocol. Add a signed installer and integrity-checked updates only after the portable release is reproducible. Keep settings and user documents separate from binaries. Downgrades return to an idle, read-only state. They cannot reactivate legacy automatic execution.
- **Open source.** Choose a license after confirming ownership. Audit direct and transitive dependencies, browser distributions and model-weight terms separately. Include notices and comply with the applicable [Qt for Python licenses](https://doc.qt.io/qtforpython-6/licenses.html) and [Qt distribution obligations](https://www.qt.io/development/open-source-lgpl-obligations). Use original assets. Keep providers optional and explain that a free software license does not guarantee free hosted inference.
- **Release gate.** Publish a capability matrix by OS, app, model and input mode. Describe sampled reasoning and live model input separately. Mark unsupported or unverified workflows visibly. A failed live capture path must degrade to an explicitly labeled read-only state. Stop takes priority over every task and no inferred effect may be silently reported as verified.

## 8. First implementation handoff

Start with milestones 1 and 2. Establish a read-only startup path, isolate import side effects, inventory missing source dependencies, then show continuously updating frames from one user-selected window with timing and cancellation. This isolates the key technical uncertainty before spending time on prompts, voice models or cross-application control. The first review should cover real capture, clean shutdown and bounded memory, with keyboard and mouse automation disabled.
