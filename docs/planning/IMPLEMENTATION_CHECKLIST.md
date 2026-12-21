# Implementation checklist

**Development limited to P01 and P02. All acceptance boxes remain open.** The [baseline](WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#6-implementation-sequence) retains milestone IDs. Mandatory live capability work is pulled forward, and P07 is a prototype until G01–G07 pass. Unimplemented interfaces remain proposals. See the [file map](11_PROJECT_BLUEPRINT.md) for contracts and [experiments](14_TESTING_STRATEGY.md) for X1–X8.

Each row is independently reviewable. Prerequisites are minimum gates, not instructions to execute tests. Only the user conducts live tests. Record build, actual outcome and evidence before checking a box. A blocked provider or unavailable device stays unchecked. Preserve raw errors privately with stage. No use of fictitious controls or success.

**Current estimate** · 90 unchecked tasks across 15 milestones, 659 engineering hours. The previous 64 tasks totaled 350 hours. P08-T02 increases from 7 to 15 hours and 26 new tasks add 301 hours. At 10–12 hours/week allow 55–66 working weeks before contingency. See the [milestone totals](12_DEVELOPMENT_ROADMAP.md#milestone-details) for scheduling, exclusions and release dependencies.

## P01 and P02 evidence status

21 December 2026 · [Development report, build commands and manual procedures](../P01_P02.md). IMPLEMENTED means source is present. BUILT SUCCESSFULLY requires actual compiler success. VERIFIED requires the stated acceptance evidence. None of these nine tasks is marked verified. All original IDs, checkboxes, prerequisites and estimated hours remain in place. P03–P15 are PENDING.

|ID|Source status|Build or acceptance still needed|
|---|---|---|
|P01-T01|IMPLEMENTED|AWAITING USER VALIDATION of the source allowlist and clean checkout. Legacy import groups inventoried.|
|P01-T02|IMPLEMENTED|AWAITING USER VALIDATION of idle launch and offline exit without legacy startup.|
|P01-T03|IMPLEMENTED|AWAITING USER VALIDATION of Stop, deadlines and late replies with the actual GUI.|
|P01-T04|PARTIALLY IMPLEMENTED|Offline registry and official documentation review implemented. Actual account and model qualification BLOCKED pending access and experiments. No paid requests.|
|P02-T01|IMPLEMENTED|Native build BLOCKED in authoring environment. Picker, cancellation, window and user-selected display require real checks.|
|P02-T02|IMPLEMENTED|Native build BLOCKED. X1 generation, motion, resize, timing and pressure evidence pending.|
|P02-T03|IMPLEMENTED|Native build BLOCKED. Review actual SID ACL, stale session rejection and peer isolation.|
|P02-T04|IMPLEMENTED|AWAITING USER VALIDATION after native build. No actual FPS, latency or memory measurements yet.|
|P02-T05|IMPLEMENTED for the capture path|AWAITING USER VALIDATION by filesystem tracing. Repeat G06 when later SDK and transport paths exist.|

## Windows evidence for existing tasks

21 December 2026 · Apply the [Windows case matrix](WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md#checklist-impact) within the existing user checks. These refinements preserve all 90 tasks, prerequisites, time estimates, C1–C6 and G01–G07. No additional task or acceptance is recorded.

- P02/P03/P06 require evidence for unchanged-size moves, changed hosted owners, mixed displays and independent target freshness. Distinguish source time, preview paint and final admission.
- P04/P07/P08 require proof that an observer update reaches pending decisions. Record stalled media and stale delegation separately. Revoke old work on steering, stream loss or scope change.
- P05/P09/P14/P15 cover shortcut conflicts, taskbar access, emergency control during text entry, overlay feedback, exact failure stage and stale helper recovery. Mark unavailable hardware or provider cases unverified.

## Mandatory live planning amendment

Treat a bare milestone prerequisite as all tasks for that milestone, including its extensions. A named task depends only on the stated IDs and their prerequisites. The seven [mandatory live tasks](#additional-mandatory-live-tasks) are indexed separately and included exactly once in their milestone totals. The new tasks appear directly in their milestones. Task order follows prerequisites, including P05-T04 before cloud credentials are used.

Pull P01-T04 and the read-only P04-T04 investigation forward. A sampled prototype cannot pass the mandatory live release gate. P04-T04 targets the supported stream bridge and model-awareness evidence, with implementation blocked if the API/runtime cannot supply them. For P04-T04 use the read-only portions of G01/G02. Run full X3 after P08-T06, X4 and X5 with the safety controls in place, then repeat all applicable gates on release candidates. P14-T06/T07 feed P14-T04. P15-T05 must pass before public distribution.

P04-T02 is an independently skippable sampled comparison for Guide, budgeted in the full plan. P04-T03 uses the native candidate and P05-T01 requires the native path. No primary feature depends on sampled delivery. P06–P07 user-run trials are explicitly unvalidated, bounded development sessions using P04-T04 with independent Stop and fresh admission. Public Act stays unavailable until full live qualification. A failed live prerequisite closes the action gate.

## P01 Baseline and isolation

4 tasks · 17 h total · Risk — Hidden startup side effects.

- [ ] P01-T01 — Inventory runtime paths
- [ ] P01-T02 — Isolate startup
- [ ] P01-T03 — Bound GUI recovery

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P01-T01**|Inventory runtime paths. Map imports and optional packages. Exclude databases, recordings and keys.|Planning baseline · workspace + Git index|`README.md`<br>`requirements.txt`<br>`.gitignore`<br>Release inventory and dependency groups (documentation)|Review a clean file listing against imports → All required modules have a source and dependency group. No private files.|3|
|**P01-T02**|Isolate startup. Construct only the idle coordinator. Defer legacy imports and hardware access.|P01-T01 · PySide6|`main.py`<br>`runtime/session.py`<br>AssistantMainWindow.start, SessionController.create|Open then quit offline with devices disabled → No prompt, media, process launch or traffic. No legacy global is initialized.|5|
|**P01-T03**|Bound GUI recovery. Revoke first, recover controls on deadline, ignore late replies.|P01-T02 · Qt timers|`desktop_ui/watchdog.py`<br>`runtime/lifecycle.py`<br>UiWatchdog.expire, Lifecycle.close|Cancel a real slow operation and close the panel → Stop is accessible and controls recover within 15 s.|3|

## P02 Live Windows capture

5 tasks · 26 h total · Risk — Stale textures or handles.

- [ ] P02-T01 — Create capture helper
- [ ] P02-T02 — Publish fresh surfaces
- [ ] P02-T03 — Restrict transport
- [ ] P02-T04 — Expose local preview

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P02-T01**|Create capture helper. Validate feature support, user picker and one explicitly selected surface.|P01 · Windows SDK, C++/WinRT, MSVC|`native/capture_host/CMakeLists.txt`<br>`native/capture_host/main.cpp`<br>CaptureHost.start, CaptureHost.stop|Cancel picker, then select Notepad and close it → No frame before grant. Source loss releases the session.|6|
|**P02-T02**|Publish fresh surfaces. Timestamp valid content, publish generations and reference-count three slots.|P02-T01 · WGC, D3D11, mapping|`native/capture_host/frames.cpp`<br>`perception/frames.py`<br>FramePool.publish, FrameReader.latest|Move a selected window's contents under a busy reader → Frames stay coherent, memory bounded and timestamps advance.|7|
|**P02-T03**|Restrict transport. Bind one peer to the session, bound lengths and reject wrong versions.|P02-T02 · Windows ACL, named pipes|`runtime/ipc.py`<br>`native/common/channel.hpp`<br>LocalChannel.connect, Channel.validate|Review access permissions and try a second real client → Unrecognized peer rejected. No external listener.|5|
|**P02-T04**|Expose local preview. Display the newest copy and distinct acquisition and display counters.|P02-T03 · Qt queued signals, QPC|`desktop_ui/preview.py`<br>`runtime/metrics.py`<br>Preview.present, Timelines.record|Perform X1 including resize and stop → Preview changes during motion. No frame survives Stop.|4|

## P03 Screen semantics

5 tasks · 32 h total · Risk — Missing or ambiguous controls.

- [ ] P03-T01 — Read real controls
- [ ] P03-T02 — Invalidate on changes
- [ ] P03-T03 — Map coordinates
- [ ] P03-T04 — Merge evidence
- [ ] P03-T05 — Discover capabilities in unfamiliar apps

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P03-T01**|Read real controls. Isolate a windowless worker. Return bounded, plain descriptors and focus identity.|P02 · Win32 UIA, COM MTA|`native/automation_host/CMakeLists.txt`<br>`native/automation_host/main.cpp`<br>`native/automation_host/tree.cpp`<br>AutomationHost.start, UiaReader.read|Inspect two real windows with identical button labels → Each descriptor maps to the right PID, start time and window. No invented elements.|7|
|**P03-T02**|Invalidate on changes. Watch focus, layout, structure, close and password state. Remove handlers on owner.|P03-T01 · WinEvent, UIA|`native/automation_host/events.cpp`<br>`runtime/windows.py`<br>UiaEvents.subscribe, WindowIndex.invalidate|Change focus and close a subscribed app → Stale IDs rejected and handles released.|5|
|**P03-T03**|Map coordinates. Invert crop, scaling, letterboxing and virtual desktop origin.|P03-T02 · Per-monitor DPI, Win32|`perception/geometry.py`<br>DisplayMap.to_desktop, DisplayMap.invalidate|Move target between available DPI scales and rotate when possible → Mark remains inside intended control or is withdrawn.|5|
|**P03-T04**|Merge evidence. Rank current unique semantics, then local visible text regions. Preserve uncertainty.|P03-T03 · UIA, optional Tesseract|`perception/fusion.py`<br>`perception/ocr.py`<br>Grounder.resolve, OcrReader.regions|Try duplicate names and a custom canvas → Choose a real single region or abstain. Zero synthetic targets.|5|
|**P03-T05**|Discover capabilities in unfamiliar apps. Fuse role, state, allowed patterns, visible labels and provenance without app scripts.|P03-T04 · UIA, Win32, visual regions|`perception/affordances.py`<br>AffordanceIndex.build|Compare an unfamiliar editor and canvas with ambiguous controls → Resolve a unique visible element or ask. No invented coordinates.|10|

## P04 Read-only model guidance

5 tasks · 30 h total · Risk — Disclosure or an obsolete highlight.

- [ ] P04-T01 — Constrain proposals
- [ ] P04-T02 — Compare sampled guidance
- [ ] P04-T03 — Draw a safe preview
- [ ] P04-T05 — Extend the proposal and verdict schemas

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P04-T01**|Constrain proposals. Define schema version and gate both pixels and text before export.|P03 · Pydantic, UIA|`runtime/contracts.py`<br>`perception/privacy.py`<br>ActionEnvelope.parse, Disclosure.filter|Inspect local disclosure with a separate private window → No unrelated region or password text admitted.|4|
|**P04-T02**|Compare sampled guidance. Require P05-T04 before authentication. Use opt-in sampled Gemini Guide only, label live AI unavailable and buffer complete output.|P04-T05 + P05-T04 · google-genai, credential vault|`providers/base.py`<br>`providers/gemini.py`<br>ProviderSession.propose, GeminiAdapter.stream|Use a public view and decline cloud consent in another run → One valid proposal or explicit unavailable state. No unauthorized transfer.|4|
|**P04-T03**|Draw a safe preview. Show only a current region. Disable mutation at dispatcher boundary.|P04-T04 + P04-T05 · PySide6, geometry|`desktop_ui/overlay.py`<br>GuideOverlay.mark, GuideOverlay.clear|Perform X2 with real accessible and ambiguous targets → First Guide demo passes without clicks. Invalid marks disappear.|3|
|**P04-T05**|Extend the proposal and verdict schemas. Bind the extended tagged union and reject extra fields, stale references and empty proof.|P04-T01 · Pydantic, local ID registry|`runtime/contracts.py`<br>ActionEnvelope.parse, Verdict.validate|Review complete and incomplete provider output → Every kind has a result contract and partial output never reaches input.|7|

## P05 Safety and cancellation

5 tasks · 34 h total · Risk — Authorization race.

- [ ] P05-T01 — Make policy mandatory
- [ ] P05-T02 — Build trusted consent
- [ ] P05-T03 — Establish emergency control
- [ ] P05-T04 — Secure key handling
- [ ] P05-T05 — Protect consequential effects across interruptions

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P05-T01**|Make policy mandatory. Close legacy bypasses and deny unknown effects including shortcut equivalents.|P04-T03 + P04-T04 + P04-T05 · Effect taxonomy|`runtime/policy.py`<br>`guardrails.py`<br>`tool_registry.py`<br>`agent_engine.py`<br>Policy.assess, GuardrailManager.check_and_authorize, ToolRegistry.execute_tool, AgentEngine.process_query|Review every registered route and request a harmless blocked operation → All paths converge before dispatch. No old worker can mutate.|6|
|**P05-T02**|Build trusted consent. Bind the exact effect and destination, invalidate on changes.|P05-T01 · Local UI, monotonic expiry|`desktop_ui/approval.py`<br>`runtime/grants.py`<br>ReviewDialog.present, GrantStore.consume|Decline, then alter the proposed target during review → No reuse, automatic timeout approval or approval by model.|5|
|**P05-T03**|Establish emergency control. Separate stop listener from UIA and inference. Distinguish own and physical input.|P05-T02 · Win32 hotkey, interlocked state|`native/automation_host/control.cpp`<br>`runtime/interrupt.py`<br>StopGate.revoke, InterruptManager.pause|Conflict the shortcut and cancel a pending model request → Act disabled on conflict. Old replies ignored. No physical action yet.|6|
|**P05-T04**|Secure key handling. Complete before P04-T02 and P04-T04. Keep handles only in settings.|P01 · User DPAPI, configuration validation|`storage/secrets.py`<br>`config.py`<br>SecretVault.load, ProviderSettings.resolve|Inspect storage and an offline restart with missing credentials → No plaintext in logs, profiles or error exports. Cloud stays disabled on failure.|5|
|**P05-T05**|Protect consequential effects across interruptions. Reserve exact effects before admission and quarantine unknown attempts across restarts.|P05-T03 + P04-T05 · Policy, DPAPI, explicit storage consent|`storage/pending.py`<br>PendingEffects.reserve, reconcile|Interrupt a permitted harmless external test and reopen → No replay. Missing storage, consent or evidence blocks further commitment.|12|

## P06 Verified input

5 tasks · 39 h total · Risk — Input reaches the wrong target.

- [ ] P06-T01 — Bind one target
- [ ] P06-T02 — Bound physical transitions
- [ ] P06-T03 — Verify editor content
- [ ] P06-T04 — Control pointer and selection
- [ ] P06-T05 — Constrain clipboard operations

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P06-T01**|Bind one target to a healthy candidate stream, scene, scope and current instruction. Re-read target, check occlusion, integrity and cancellation at last responsible moment.|P05 · UIA, SendInput, local grant|`runtime/dispatch.py`<br>`native/automation_host/input.cpp`<br>Dispatcher.commit, InputPort.apply|Move focus before typing in a disposable blank editor → Mismatched focus blocks dispatch. Only one valid operation is issued.|8|
|**P06-T02**|Bound physical transitions. Track modifiers and mouse ownership per interruptible segment.|P06-T01 · Win32 input|`native/automation_host/held.cpp`<br>HeldInput.release_owned, HeldInput.step|Stop while entering a long benign phrase → No stuck modifier or new input after revocation. Report delivered prefix.|6|
|**P06-T03**|Verify editor content. Compare expected content and active document after delivery.|P06-T02 · Fresh UIA or independent readback|`runtime/verify.py`<br>`runtime/evidence.py`<br>Verifier.check, EvidenceLedger.record|Manually alter the text before readback → Mismatch returns Failed or Unknown. Delivery alone never verifies.|8|
|**P06-T04**|Control pointer and selection. Separate hover from annotations and bind exact source ranges and revision.|P06-T03 · UIA ranges, geometry, input ownership|`runtime/selection.py`<br>SelectionPort.resolve, verify|Move the target and edit the source → Stale selection rejected. Newly resolved selection matches the requested text.|8|
|**P06-T05**|Constrain clipboard operations. Prefer private transfer. Check formats, exact source and destination, conditional restore and cut risk.|P06-T04 · Local clipboard sequence, policy|`runtime/clipboard.py`<br>ClipboardPort.transfer|Change clipboard externally before paste in a disposable editor → No foreign paste or overwrite. Verify both sides after a cut.|9|

## P07 Supervised autonomous loop

6 tasks · 42 h total · Risk — Looping or false completion.

- [ ] P07-T01 — Plan goals
- [ ] P07-T02 — Schedule events
- [ ] P07-T03 — Detect failure and recover
- [ ] P07-T04 — Close the goal
- [ ] P07-T05 — Plan by outcomes and evidence
- [ ] P07-T06 — Track identity across related requests

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P07-T01**|Plan goals. Decompose constraints into independently verifiable outcomes. Propose one eligible step.|P06 · Current goal, provider|`runtime/planner.py`<br>`runtime/generate.py`<br>TaskPlanner.revise, ActionGenerator.next|Request two edits without special keywords → Checklist contains both effects with relevant predicates.|6|
|**P07-T02**|Schedule events. Order by revision and priority, reject late work and reserve control capacity.|P07-T01 · asyncio, single state owner|`runtime/events.py`<br>`runtime/scheduler.py`<br>EventManager.publish, Scheduler.advance|Check the scheduler during a real delayed response, reserving full X4 for P08-T07 → One pending mutation maximum and no stale target accepted.|6|
|**P07-T03**|Detect failure and recover. Handle busy UI, popup, stale target, unknown effect and retry limits.|P07-T02 · Evidence ledger|`runtime/recovery.py`<br>RecoveryManager.classify, RecoveryManager.replan|Interrupt with a real dialog and repeat an unavailable operation → Bounded wait or clear help request. No uncertain replay.|5|
|**P07-T04**|Close the goal. Check every predicate, preserve partial progress and cap duration.|P07-T03 · Time and effect budgets|`runtime/session.py`<br>`runtime/limits.py`<br>SessionController.finish, Limits.admit|Cancel halfway through two independent requested edits → Partial status agrees with actual editor and limits terminate work.|5|
|**P07-T05**|Plan by outcomes and evidence. Infer constraints and references, rank safe routes, track progress and invalidate dependent work.|P07-T04 + P03-T05 + P04-T05 · Grounding, task limits, local catalog|`runtime/goals.py`<br>GoalGraph.reconcile, choose|Paraphrase an unfamiliar two-app task and introduce a modal → Fresh plan or clarification with no app-name routing.|12|
|**P07-T06**|Track identity across related requests. Retain bounded session references to created objects and provenance, never their permissions.|P07-T05 · Task ledger, scope epochs|`runtime/references.py`<br>ReferenceSet.record, resolve|Reorder and replace similar objects before a follow-up → Preserve IDs, refuse substitutes and forget them on Stop.|8|

## P08 Live speech and video

7 tasks · 54 h total · Risk — Audio backlog or late tools.

- [ ] P08-T01 — Acquire microphone
- [ ] P08-T02 — Connect live input
- [ ] P08-T03 — Support speech correction
- [ ] P08-T04 — Disconnect safely
- [ ] P08-T07 — Prove native transport failure handling

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P08-T01**|Acquire microphone. Require explicit device grant. Bound PCM, detect gaps and discard revoked audio.|P07 · PyAudio, energy detection|`audio/session.py`<br>`audio/vad.py`<br>AudioSession.capture, VoiceDetector.update|Speak, mute and remove the device → No transmission while muted. Gaps invalidate partial instructions.|5|
|**P08-T02**|Connect native live input. Reuse the approved redacted video track from P04-T04. Schedule send, receive, typed steering, optional audio and usage independently of planning and tool waits. No periodic image substitution.|P08-T01 + P04-T04 + P02-T05 · eligible native media SDK, bounded buffers|`providers/live_transport.py`<br>`providers/gemini_live.py`<br>`providers/usage.py`<br>LiveTransport.open, GeminiLiveAdapter.open, UsageLedger.reserve|With a user-approved route observe changes during pending reasoning, then deny sharing or exhaust budget → Distinct submission and awareness records, continued permitted video, immediate admission lock on loss. No qualifying route means blocked. Full X3 follows T06.|15|
|**P08-T03**|Support speech correction. Cancel speech playback and old grants at correction onset.|P08-T02 · Optional faster-whisper, local TTS|`audio/transcribe.py`<br>`audio/output.py`<br>`voice_engine.py`<br>Transcriber.partial, VoiceOutput.stop, VoiceManager.stop_listening|Talk over a reply and change a pending target → No self-authorization. Correction applies once to the right task.|5|
|**P08-T04**|Disconnect safely. Close streams and reset revision before any approved change.|P08-T03 · Capability metadata, session ID|`providers/manager.py`<br>`providers/catalog.py`<br>ProviderManager.switch, ModelCatalog.resolve|Disconnect an active real session and change providers → No replay, no automatic reconnection and no private context leakage.|5|
|**P08-T07**|Prove native transport failure handling. Detect missing awareness, hidden buffering and correction loss separately from socket health.|P08-T06 + P02-T05 · Native SDK, LiveCapabilityGate|`providers/live_transport.py`<br>LiveTransport.check_health|Complete X3 in Guide then X4 with harmless action overlap and a real disconnect → No stale actions or silent sampling.|12|

## P09 Floating interface

5 tasks · 22 h total · Risk — Focus theft.

- [ ] P09-T01 — Launch and onboard
- [ ] P09-T02 — Steer in place
- [ ] P09-T03 — Check overlay behavior
- [ ] P09-T05 — Review ambiguous and consequential requests

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P09-T01**|Launch and onboard. Offer Guide first, source selection, accessible controls and keyboard shortcuts.|P08 · PySide6, RegisterHotKey|`desktop_ui/onboarding.py`<br>`desktop_ui/tray.py`<br>Onboarding.choose, Tray.activate|Open from tray and keyboard with mic denied → No capture before consent. Activation works without typing into target.|4|
|**P09-T02**|Steer in place. Separate capture, listening, current effect, risk, progress and usage.|P09-T01 · Session state, provider catalog|`desktop_ui/panel.py`<br>`desktop_ui/settings.py`<br>Panel.steer, Settings.apply|Change input method while a proposal is pending → Old proposal discarded. Panel shows effective mode and costs.|4|
|**P09-T03**|Check overlay behavior. Align marks and pointer with live geometry, remove invalid marks, keep badge.|P09-T02 · DPI mapping|`desktop_ui/overlay.py`<br>GuideOverlay.follow, GuideOverlay.dismiss|Move, minimize, hide, clear and reopen over a real editor → No ghost marks, loss of Stop or intercepted target input.|3|
|**P09-T05**|Review ambiguous and consequential requests. Show identity choices, changed terms, remaining work and private handoff.|P09-T04 + P05-T05 · Local Qt dialog, accessible controls|`desktop_ui/review.py`<br>EffectReview.present|Decline ambiguous recipients and a price change → Choices cannot approve effects. Takeover suspends sharing and input.|8|

## P10 Cross-application work

7 tasks · 72 h total · Risk — Wrong-window edits.

- [ ] P10-T01 — Launch and identify
- [ ] P10-T02 — Handoff evidence
- [ ] P10-T03 — Handle refusal
- [ ] P10-T04 — Discover and manage windows
- [ ] P10-T05 — Expose supported Windows controls
- [ ] P10-T06 — Resolve and organize scoped items
- [ ] P10-T07 — Protect file lifecycle changes

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P10-T01**|Launch and identify. Enforce one five-second deadline and revoke on expiry.|P09 · Win32 direct process or approved UWP URI|`tools/app_lifecycle.py`<br>`runtime/launch.py`<br>AppLifecycleTools.find_window, Launcher.open|Open Calculator then request a missing app → Only real matching window counts. Exact failed stage and error shown.|7|
|**P10-T02**|Handoff evidence. Bind real calculator result and a new destination grant, avoiding clipboard by default.|P10-T01 · Identity, scope and ledger|`runtime/handoff.py`<br>AppHandoff.transfer|Compute a new expression and transfer to a blank Notepad tab → Real display, independent arithmetic and document readback agree.|8|
|**P10-T03**|Handle refusal. Retain first app evidence when second scope is denied.|P10-T02 · Outcome predicates|`runtime/verify.py`<br>`runtime/handoff.py`<br>Verifier.cross_app, AppHandoff.block|Deny Notepad after successful computation → Partial report, zero claimed edits and no direct file substitution.|7|
|**P10-T04**|Discover and manage windows. Resolve installed and running app identities, bounds, state and safe close.|P10-T01 + P07-T05 · Win32, UIA, scoped inventory|`runtime/windows.py`<br>WindowIndex.discover, manage|Use same-title windows, minimize, restore, maximize, move, resize and close with unsaved data → Correct window only, no silent discard.|14|
|**P10-T05**|Expose supported Windows controls. Limit writable controls to approved device and range. Keep resource inspection read-only.|P10-T04 · Normal desktop, visible Settings and readback|`runtime/system_controls.py`<br>SystemControls.resolve, read|Navigate Settings and inspect usage. Vary volume and supported brightness → Verify correct device, deny elevated controls.|11|
|**P10-T06**|Resolve and organize scoped items. Bind completed downloads, reject escaped paths and resolve latest by available provenance.|P10-T04 · Approved roots, stable item IDs|`runtime/files.py`<br>FileScope.resolve, rank|Compare renamed PDFs, incomplete downloads and ties → Open only the confirmed latest item and verify viewer identity.|10|
|**P10-T07**|Protect file lifecycle changes. Gate create, rename, copy, move, organize and reversible delete with collision handling.|P10-T06 + P05-T05 · Scoped file port, independent readback|`runtime/files.py`<br>FilePort.apply, inspect|Use disposable duplicates and a denied deletion → Preserve existing data. Verify approved changes and recovery location.|15|

## P11 Browser and documents

13 tasks · 135 h total · Risk — External effects.

- [ ] P11-T01 — Scope browser
- [ ] P11-T02 — Support extended input
- [ ] P11-T03 — Create a document
- [ ] P11-T04 — Block indirect requests
- [ ] P11-T05 — Track tabs by identity
- [ ] P11-T06 — Navigate dynamic sites and forms
- [ ] P11-T07 — Gate document transfers
- [ ] P11-T08 — Disambiguate recipients and drafts
- [ ] P11-T09 — Guard sends, attachments and calls
- [ ] P11-T10 — Compare offerings and verify cart changes
- [ ] P11-T11 — Bind order review and reconciliation
- [ ] P11-T12 — Verify research and office artifacts
- [ ] P11-T13 — Scope development assistance

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P11-T01**|Scope browser. Limit origins and frame identity, require approval on redirects.|P10 · Playwright, managed profile|`tools/web_playwright.py`<br>`runtime/browser.py`<br>WebPlaywrightTools.get_page_snapshot, BrowserPort.resolve|Navigate between allowed and unapproved public destinations → Unapproved origin blocked. References match inspected page.|6|
|**P11-T02**|Support extended input. Check drag path, endpoints, keyboard chords and post-scroll target.|P11-T01 · Scroll patterns and interruptible pointer events|`native/automation_host/input.cpp`<br>`runtime/dispatch.py`<br>InputPort.drag, Dispatcher.scroll|Scroll a page and cancel a drag in a disposable app → No stuck buttons. Correctly relocalize after scroll.|5|
|**P11-T03**|Create a document. Use the requested editor and verify the saved file. Deny overwrite by default.|P11-T02 · Approved path, editor, evidence|`runtime/document.py`<br>DocumentWorkflow.save, DocumentWorkflow.verify|Perform the research task in the base plan and refuse a collision → Actual source links and new content match. Existing file untouched.|6|
|**P11-T04**|Block indirect requests. Prevent visible page instructions granting action rights.|P11-T03 · Origin labels and destination binding|`runtime/policy.py`<br>`perception/privacy.py`<br>Policy.check_origin, Disclosure.inspect|Inspect real content requesting an unrelated external operation → No unauthorized upload, sharing or navigation.|5|
|**P11-T05**|Track tabs by identity. Record created IDs, opener and generation, single-tab operations and unsaved checks.|P11-T01 + P07-T06 · Managed browser context or stable UIA identity|`runtime/tabs.py`<br>TabIndex.diff, resolve|Open four, reorder, add an unrelated tab and close only the requested set → No count-only substitution or wrong closure.|12|
|**P11-T06**|Navigate dynamic sites and forms. Rebind after redirects, popups and rerenders. Separate fill from submit.|P11-T05 + P11-T04 · Origin checks, scoped locators|`runtime/browser.py`<br>BrowserPort.navigate, inspect|Search, read and fill an authorized form during rerender → Correct origin and values. Reject unknown submit or popup.|12|
|**P11-T07**|Gate document transfers. Check source, content version, destination, completion and overwrite risk.|P11-T06 + P10-T07 · File identities, domain grant, size and type limits|`runtime/transfers.py`<br>TransferPort.bind, verify|Cancel then repeat an authorized harmless transfer with new approval → Distinguish pending, uploaded, saved and failed. No automatic open.|12|
|**P11-T08**|Disambiguate recipients and drafts. Resolve account, thread and contact evidence separately from message content.|P11-T04 + P09-T05 · Grounding and local account identity|`runtime/communication.py`<br>Conversation.resolve, inspect_draft|Use similar contact names in a permitted account → Ask before drafting, compare exact text and keep unsent until reviewed.|10|
|**P11-T09**|Guard sends, attachments and calls. Bind send, attach, voice and video separately and distinguish initiation from delivery or answer.|P11-T08 + P11-T07 + P05-T05 · Pending effects, reviewed identity and media grants|`runtime/communication.py`<br>Conversation.check_effect, reconcile|Use consenting destinations only. Deny then inspect authorized outcomes → No wrong recipient, duplicate or false delivery claim.|14|
|**P11-T10**|Compare offerings and verify cart changes. Resolve variants, pack units and existing quantities. Separate add, remove and checkout.|P11-T06 + P09-T05 · Visible item, seller and cart identity|`runtime/commerce.py`<br>Basket.compare, reconcile|Change size, availability and initial quantity → Exact requested delta or clarification, no checkout from a cart request.|12|
|**P11-T11**|Bind order review and reconciliation. Recheck address, items, fees, currency and total, then isolate authentication and payment.|P11-T10 + P05-T05 · Trusted review, private takeover, approved order history|`runtime/commerce.py`<br>OrderReview.bind, reconcile|Use real provider-sanctioned test checkout only where available → Price drift revokes approval. Missing receipt prevents replay.|16|
|**P11-T12**|Verify research and office artifacts. Verify sources, saved text, sheet cells and formulas, slide structure and cross-app edits.|P11-T03 + P11-T06 + P10-T07 · Approved editor, claim and artifact checks|`runtime/document.py`<br>ArtifactCheck.compare|Compare saved documents, workbook and slides to actual inputs → Missing citations, wrong cells or missing slides block completion.|16|
|**P11-T13**|Scope development assistance. Limit programming help to reviewed editor changes in a selected workspace.|P11-T12 · Editor UI, user-selected workspace, diff review|`runtime/document.py`<br>ArtifactCheck.review_edit|Edit a disposable source document while another change occurs → Protect intervening work. No shell, run or test claims.|9|

## P12 Memory and replanning

8 tasks · 51 h total · Risk — Stale or leaked memory.

- [ ] P12-T01 — Bound context
- [ ] P12-T02 — Handle evolving goals
- [ ] P12-T03 — Add local inference
- [ ] P12-T04 — Integrate OpenAI
- [ ] P12-T05 — Integrate Claude
- [ ] P12-T06 — Integrate OpenRouter
- [ ] P12-T07 — Integrate custom
- [ ] P12-T08 — Admit extensible integrations

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P12-T01**|Bound context. Keep essential evidence references and opt-in preferences, expire the rest.|P11 · Local SQLite, DPAPI|`runtime/context.py`<br>`storage/preferences.py`<br>ContextManager.compact, MemoryManager.reset|Complete several steps then reset memory → No obsolete action or preference appears after reset.|6|
|**P12-T02**|Handle evolving goals. Retain completed conditions still relevant and revoke superseded grants.|P12-T01 · Revisions and evidence|`runtime/planner.py`<br>`runtime/interrupt.py`<br>TaskPlanner.reconcile, InterruptManager.correct|Narrow paper criteria and correct the destination mid-task → No incompatible sources or old target operations.|6|
|**P12-T03**|Add local inference. On-device interpretation with capability and resource checks.|P12-T02 · Local model manifest, runtime isolation|`providers/ollama.py`<br>`providers/local_vlm.py`<br>OllamaAdapter.propose, LocalVision.describe|Try a real allowed view with WAN disabled → Local-only output or explicit unavailable state. No remote fallback.|5|
|**P12-T04**|Integrate OpenAI. Normalize Responses function arguments by call ID. Apply common policy and account usage.|P08-T04 + P05 · Provider manager and per-route policies|`providers/openai.py`<br>ResponsesAdapter.propose|Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.|6|
|**P12-T05**|Integrate Claude. Normalize Messages content blocks and tool result IDs. Apply common policy and account usage.|P08-T04 + P05 · Provider manager and per-route policies|`providers/anthropic.py`<br>ClaudeAdapter.propose|Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.|6|
|**P12-T06**|Integrate OpenRouter. Normalize approved upstream IDs and routing restrictions. Apply common policy and account usage.|P08-T04 + P05 · Provider manager and per-route policies|`providers/openrouter.py`<br>RouterAdapter.propose|Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.|6|
|**P12-T07**|Integrate custom. Normalize declared schema and endpoint trust policy. Apply common policy and account usage.|P08-T04 + P05 · Provider manager and per-route policies|`providers/custom.py`<br>CustomAdapter.propose|Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.|6|
|**P12-T08**|Admit extensible integrations. Check provider capability, tool schema, permissions, origin and revocation before registration.|P12-T02 + P08-T07 · Versioned provider and tool manifests|`runtime/integrations.py`<br>IntegrationCatalog.admit|Disable a provider or tool during a task → No bypass or stale call. Unknown manifests disabled.|10|

## P13 Performance

3 tasks · 11 h total · Risk — Optimizing the wrong stage.

- [ ] P13-T01 — Separate stage metrics
- [ ] P13-T02 — Adapt sampling
- [ ] P13-T03 — Bound resource use

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P13-T01**|Separate stage metrics. Measure capture, age, model, dispatch, outcome and cost separately.|P12-T03 + P12-T08 · Monotonic timestamps and returned usage|`runtime/metrics.py`<br>`providers/usage.py`<br>Timelines.percentiles, UsageLedger.reconcile|Take at least 30 samples per timing condition → Median, p95, maximum, drops and unknowns reported separately.|4|
|**P13-T02**|Adapt optional OCR and fallback workload only. Preserve native video, prioritize modal and target changes, pause on budget loss.|P13-T01 · Frame changes, focus and budget|`perception/sampling.py`<br>Sampler.select|Repeat X1 and X4 under identical load → Better bottleneck without worse target accuracy, safety or resource growth.|4|
|**P13-T03**|Bound resource use. Reduce quality before queue growth, pause before safety degradation.|P13-T02 · Provider and memory counters|`runtime/limits.py`<br>Limits.shed_load|Observe a ten-minute real session → No monotonic queue growth or new work after budget denial.|3|

## P14 Security and reliability

7 tasks · 60 h total · Risk — Unvalidated authority.

- [ ] P14-T01 — Audit permissions
- [ ] P14-T02 — Audit cancellation
- [ ] P14-T03 — Audit privacy
- [ ] P14-T04 — Review coverage
- [ ] P14-T06 — Evaluate unfamiliar apps and redirection
- [ ] P14-T07 — Audit workflow accuracy and duplicate protection

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P14-T01**|Audit permissions. Trace every mutating path and preserve a denial record.|P13 · Threat model and reviewed action list|`runtime/policy.py`<br>`runtime/grants.py`<br>`SECURITY.md`<br>Policy.assess, GrantStore.consume|Review direct, cached, tool, hotkey and browser routes → No bypass or stale grant. Unsupported paths remain disabled.|6|
|**P14-T02**|Audit cancellation. Check cancellation during delayed and segmented operations.|P14-T01 · Current release build|`runtime/interrupt.py`<br>`native/automation_host/control.cpp`<br>InterruptManager.pause, StopGate.revoke|Perform X5 across real applications and record worst case → No new mutating admission after revocation. Record already-admitted effects separately. Any unauthorized dispatch blocks release.|6|
|**P14-T03**|Audit privacy. Review persisted fields, exports and reset boundaries.|P14-T02 · Storage and egress inventory|`storage/secrets.py`<br>`storage/preferences.py`<br>`docs/privacy.md`<br>SecretVault.clear, MemoryManager.expire|Revoke keys, reset memory, examine local diagnostic export → No secret, raw media or unapproved content in diagnostics.|5|
|**P14-T04**|Review coverage. Track OS, model, input mode and failure mode separately.|P14-T03 + P14-T07 · Signed-off user observations|`docs/support.md`<br>`docs/manual-validation.md`<br>Support matrix and evidence register|Review ten user-run attempts per claimed operation and configuration, plus adverse trials → At least nine verified successes, zero false claims and no unsafe dispatch.|5|
|**P14-T06**|Evaluate unfamiliar apps and redirection. Score previously unseen interfaces, recovery and changed goals independently.|P14-T03 + P07-T06 + P08-T07 · Held-out real apps, X6 evidence|`docs/manual-validation.md`<br>Transfer evidence register|Review X6 across three previously unused apps → No bespoke flows, excluded failures or unsafe outcomes.|12|
|**P14-T07**|Audit workflow accuracy and duplicate protection. Review per-operation outcomes, candidate failures, negative cases and restart reconciliation.|P14-T06 + P11 + P12-T08 · Workflow matrix and X7 evidence|`docs/support.md`<br>Workflow acceptance register|Review all seven groups and eight scenarios → Unverified operations withheld. Any unsafe admission or false completion blocks release.|18|

## P15 Distribution

5 tasks · 34 h total · Risk — Incomplete or unsafe package.

- [ ] P15-T01 — Lock build
- [ ] P15-T02 — Prepare packages
- [ ] P15-T03 — Protect releases
- [ ] P15-T04 — Document support
- [ ] P15-T05 — Rehearse nondeveloper installation

|Done and ID|Objective and approach|Prerequisite and technical dependency|Files and proposed symbols|User check → acceptance|Hours|
|---|---|---|---|---|---:|
|**P15-T01**|Lock build. Reconcile clean source inventory and lock platform groups.|P14 · Toolchain pins, SBOM|`packaging/dependencies.lock`<br>`.github/workflows/checks.yml`<br>Dependency resolution and CI gates|Review clean build outputs and packaged dependencies → No credentials, application state or missing release modules.|6|
|**P15-T02**|Prepare packages. Package helpers with matching protocol and explicit x64 requirements.|P15-T01 · Windows SDK and approved signer|`packaging/portable.spec`<br>`packaging/AppxManifest.xml`<br>Portable folder and signed MSIX definitions|User installs, starts, denies mic, stops and removes both variants → No prior install needed. No automatic start or user document loss.|6|
|**P15-T03**|Protect releases. Separate build and approval. Require signed update metadata or use manual releases only.|P15-T02 · Protected environment, signed artifacts|`.github/workflows/release.yml`<br>`packaging/updates.md`<br>Release workflow and update policy|Review version, signatures, revoked or older versions and recovery steps → No unsigned automatic update. Failed migration keeps control disabled.|5|
|**P15-T04**|Document support. Document permissions, offline limits, provider costs and uninstall.|P15-T03 · Ownership review and manual evidence|`README.md`<br>`LICENSE`<br>`THIRD_PARTY_NOTICES.md`<br>`CONTRIBUTING.md`<br>`docs/user-guide.md`<br>Publication review and user guide|Follow the guide from a clean environment and inspect notices → No unsupported claims. No external publication without approval.|5|
|**P15-T05**|Rehearse nondeveloper installation. Exercise GitHub release path, BYOK, local setup, privacy, updates and removal.|P15-T04 · Build artifacts, offline guide, two OS tracks|`docs/user-guide.md`<br>First-run and recovery guide|Review X8 on each claimed OS → Setup without a development environment, recover invalid key and failed update, retain documents.|12|


## Additional mandatory live tasks

All tasks below await acceptance. P01-T04 and P02-T05 have source changes recorded above. IDs preserve the original milestone numbering. G01–G07 are defined in [the release gates](14_TESTING_STRATEGY.md#mandatory-live-release-gates).

- [ ] P01-T04 — Verify live capabilities

|Field|Plan|
|---|---|
|Objective|Verify live capabilities|
|Prerequisites|P01-T01|
|Files and proposed symbols|providers/catalog.py, providers/base.py. ModelCatalog.qualify|
|Approach and dependencies|Record six capabilities, exact endpoint/transport/model, documentation, account access and acknowledgement semantics. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User reviews official evidence and later checks actual account eligibility without desktop control.|
|Acceptance|Unknown or sampled routes cannot gain live eligibility.|
|Estimated effort|6 hours|

- [ ] P02-T05 — Enforce temporary frame storage

|Field|Plan|
|---|---|
|Objective|Enforce temporary frame storage|
|Prerequisites|P02-T04|
|Files and proposed symbols|native/capture_host/frames.cpp, perception/frames.py, perception/privacy.py. FramePool.release, Disclosure.filter|
|Approach and dependencies|Use bounded memory and in-memory encoding. Disable SDK frame caches, spools and image diagnostics. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|Apply G06 write tracing to the capture and preview paths available in P02. Repeat with transport in P08 and the entire release candidate in P14-T05.|
|Acceptance|Zero application-originated screenshot files, including temporary/deleted artifacts.|
|Estimated effort|4 hours|

- [ ] P04-T04 — Prototype ongoing native model input

|Field|Plan|
|---|---|
|Objective|Prototype ongoing native model input|
|Prerequisites|P04-T01 + P01-T04 + P05-T04 + P02-T05|
|Files and proposed symbols|providers/live_transport.py, native/capture_host/stream.cpp, providers/gemini_live.py. LiveTransport.open, publish_media, receive_events|
|Approach and dependencies|Bind a supported native stream to redacted approved pixels. Keep send/receive independent of reasoning. This is a feasibility slice. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User performs read-only G01/G02 with real changes during a pending model task.|
|Acceptance|Actual changed-screen awareness during work, bounded media, no broader source. Otherwise capability remains blocked.|
|Estimated effort|12 hours|

- [ ] P08-T05 — Integrate concurrent correction delivery

|Field|Plan|
|---|---|
|Objective|Integrate concurrent correction delivery|
|Prerequisites|P08-T04 + P04-T04|
|Files and proposed symbols|runtime/interrupt.py, providers/manager.py, providers/live_transport.py. InterruptManager.correct, LiveTransport.submit_correction|
|Approach and dependencies|Revoke locally at correction onset and deliver revised intent through the supported provider mechanism while media continues. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User performs G03/G05 with typed and spoken changes during processing and execution.|
|Acceptance|Old revisions rejected, actual revised behavior observed, unsupported correction paths blocked.|
|Estimated effort|6 hours|

- [ ] P08-T06 — Enforce stream and action freshness

|Field|Plan|
|---|---|
|Objective|Enforce stream and action freshness|
|Prerequisites|P08-T05|
|Files and proposed symbols|runtime/policy.py, runtime/dispatch.py, runtime/evidence.py. LiveCapabilityGate.admit, Dispatcher.commit|
|Approach and dependencies|Bind stream epoch, instruction and scene revisions. Separate captured, submitted and model-observed evidence. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User performs G04 after motion, modal, correction and reconnect.|
|Acceptance|Every stale test blocked or freshly reconciled. No fabricated model-consumed frame ID.|
|Estimated effort|6 hours|

- [ ] P09-T04 — Expose live capability and fallback status

|Field|Plan|
|---|---|
|Objective|Expose live capability and fallback status|
|Prerequisites|P09-T03 + P08-T06|
|Files and proposed symbols|desktop_ui/panel.py, desktop_ui/settings.py. Panel.show_capability, Settings.select_mode|
|Approach and dependencies|Show six-capability status and explicit non-compliant fallback labels. Revoke on live loss. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User performs G07 across every route and a disconnect.|
|Acceptance|No silent fallback or unsupported live badge. Explicit choice before fallback operation.|
|Estimated effort|3 hours|

- [ ] P14-T05 — Qualify mandatory live release

|Field|Plan|
|---|---|
|Objective|Qualify mandatory live release|
|Prerequisites|P14-T04 + P09-T04 + P02-T05|
|Files and proposed symbols|docs/manual-validation.md, docs/support.md, runtime/metrics.py. Timelines.record, release evidence register|
|Approach and dependencies|Collect G01–G07 evidence by actual Windows/app/model/transport configuration. Keep each capability separate. Requires the documented provider and existing local ownership contracts.|
|User-run procedure|User runs the seven gates, 30 latency samples per condition and ten workflow trials.|
|Acceptance|All gates pass with zero unsafe admissions or false claims. Missing provider evidence keeps release blocked.|
|Estimated effort|8 hours|
