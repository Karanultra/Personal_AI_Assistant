# Feature-by-feature Windows plan

## Reading the comparison

The mandatory live amendment requires separate proof of capture, ongoing model input, model awareness, corrections, freshness and local control. The provider audit supersedes earlier sampled-route suggestions. Local capture alone cannot qualify the product, and G01–G07 remain unexecuted.

All Windows internals below are **PROPOSED**. The Skydive evidence column points to the preserved research, which distinguishes CONFIRMED, OBSERVED, INFERRED and UNKNOWN. No exact private implementation is assumed. No new direct demo observation or live task trial was performed during this extension.

Difficulty is relative to an individual student. “Light” means control/event work rather than model inference. Numerical resource assumptions are in [hardware and cost](10_PERFORMANCE_AND_COST.md). Each row names what the user does, our proposed mechanism, its dependencies and a real acceptance check.

## F01 Activation

Open panel from tray or shortcut.

|Aspect|Analysis|
|---|---|
|Skydive evidence|CONFIRMED · High · Windows taskbar entry and configurable Ctrl+Shift+Space default in [Learn](https://learn.chatgpt.com/docs/features/skydive), checked 21 Dec 2026.|
|Windows mechanism and responsible files|Accessible taskbar re-entry and optional tray shortcut → desktop_ui/tray.py, panel.py. Preserve access when activation registration fails.|
|Milestone, dependencies, difficulty and computation|P01/P09, Qt and Win32, medium, light CPU|
|Failure to handle|Shortcut conflict or launch side effect|
|User-run acceptance|Activate over Notepad without typing into it.|

## F02 Floating interface

Move or hide the assistant while working.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Floating interface documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#11-desktop-interface).|
|Windows mechanism and responsible files|Qt top-level panel → desktop_ui/panel.py|
|Milestone, dependencies, difficulty and computation|P09, Qt, medium, light CPU/GPU|
|Failure to handle|Focus stolen by panel|
|User-run acceptance|Type into an app while progress updates.|

## F03 Global shortcuts

Activate or stop from an application.

|Aspect|Analysis|
|---|---|
|Skydive evidence|CONFIRMED · High · [Windows guide](https://learn.chatgpt.com/docs/features/skydive), 21 Dec 2026. Double Esc within one second applies outside the agent text box. Our independent emergency shortcut is a separate design choice.|
|Windows mechanism and responsible files|RegisterHotKey with conflict reporting → native/automation_host/main.cpp|
|Milestone, dependencies, difficulty and computation|P05/P09, local listener, medium, light CPU|
|Failure to handle|Registration failure|
|User-run acceptance|Conflict must disable Act until another independent stop works.|

## F04 Voice commands

Speak a task and correct it.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Live voice documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#9-voice-and-interruption).|
|Windows mechanism and responsible files|PCM, VAD, Live or local ASR → audio/session.py|
|Milestone, dependencies, difficulty and computation|P08, mic consent/provider, high, local ASR model-dependent|
|Failure to handle|Noise, late qualifier, lost chunk|
|User-run acceptance|Correct a live task and verify old proposal rejection.|

## F05 Text commands

Type a goal or update during work.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Text controls documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#11-desktop-interface).|
|Windows mechanism and responsible files|Queued UserIntent → desktop_ui/panel.py, runtime/session.py|
|Milestone, dependencies, difficulty and computation|P01/P04, Qt/coordinator, medium, light CPU|
|Failure to handle|Composer disabled during inference|
|User-run acceptance|Submit correction while provider is busy.|

## F06 Continuous screen understanding

Combine ongoing native model input with current local state throughout authorized reasoning and execution.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Continuous product observation documented, private rate unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#3-live-screen-monitoring).|
|Windows mechanism and responsible files|WGC plus UIA fusion and live feedback → perception/fusion.py, providers/live_transport.py, runtime/evidence.py|
|Milestone, dependencies, difficulty and computation|P02/P03/P04/P08, graphics/UIA and eligible model, high, GPU copies and CPU processing|
|Failure to handle|Old image mistaken for current|
|User-run acceptance|Correlate X1 and X4 source times with X3 in-flight understanding. Require G01 and G02 in both reasoning and action conditions.|

## F07 Live video input

Explicitly share a continuing visual feed with the model.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Live desktop video documented, exact encoding unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#3-live-screen-monitoring).|
|Windows mechanism and responsible files|Eligible ongoing native stream → providers/live_transport.py and providers/gemini_live.py. Qualification is blocked. Periodic sampled media is a non-compliant fallback.|
|Milestone, dependencies, difficulty and computation|P04/P08, consent/network, high, bandwidth/cost|
|Failure to handle|Unsupported endpoint or stale video|
|User-run acceptance|G02 demonstrates changed-screen model awareness during outstanding work, with separate capture, submission and response times.|

## F08 Real-time vision

Locate current controls, labels and changes.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Visual grounding documented, exact detectors unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#6-screen-understanding-and-grounding).|
|Windows mechanism and responsible files|UIA, OCR, VLM → perception/ocr.py, fusion.py|
|Milestone, dependencies, difficulty and computation|P03/P04, optional OCR/model, high, model-dependent|
|Failure to handle|Small target or hallucinated region|
|User-run acceptance|X2 includes icons and duplicate labels.|

## F09 Mouse input

Click a real approved control.

|Aspect|Analysis|
|---|---|
|Skydive evidence|CONFIRMED · High · [Help](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows), 21 Dec 2026, describes an agent cursor. UNKNOWN · separate OS cursor, input API or simultaneous isolated keyboard focus.|
|Windows mechanism and responsible files|UIA patterns then SendInput → runtime/dispatch.py|
|Milestone, dependencies, difficulty and computation|P06, policy/native owner, high, light delivery cost|
|Failure to handle|Occluded or wrong window|
|User-run acceptance|Move focus before admission and require rejection.|

## F10 Keyboard input

Enter bounded text or a supported key.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Keyboard interaction documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#8-macos-action-execution).|
|Windows mechanism and responsible files|UIA text patterns or SendInput → runtime/dispatch.py|
|Milestone, dependencies, difficulty and computation|P06, field classification, high, light CPU|
|Failure to handle|Password field or partial entry|
|User-run acceptance|Read back actual Notepad content.|

## F11 Scroll and drag

Move view or transfer between known regions.

|Aspect|Analysis|
|---|---|
|Skydive evidence|General interaction documented, exhaustive supported gestures unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#8-macos-action-execution).|
|Windows mechanism and responsible files|Bounded scroll/owned button lifecycle → native/automation_host/input.cpp|
|Milestone, dependencies, difficulty and computation|P11, two current targets, high, light CPU|
|Failure to handle|Interrupted drag or destination changed|
|User-run acceptance|Stop during harmless drag, inspect both endpoints.|

## F12 App launching

Open an approved installed application.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Cross-app behavior documented, launch internals unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#15-end-to-end-working-principle).|
|Windows mechanism and responsible files|Direct Popen or allowed URI → tools/app_lifecycle.py|
|Milestone, dependencies, difficulty and computation|P10, manifests/window discovery, medium, app-dependent|
|Failure to handle|Missing executable or late window|
|User-run acceptance|Require real ready HWND within five seconds.|

## F13 Window management

Discover authorized installed and running applications, then manage the correct instance and its windows under the safe-close rules in group A.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Cross-app behavior documented, exact window management unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#8-macos-action-execution).|
|Windows mechanism and responsible files|Win32 identity and foreground checks → runtime/windows.py|
|Milestone, dependencies, difficulty and computation|P03/P10, DPI/UIA, high, light CPU|
|Failure to handle|HWND reuse or focus refusal|
|User-run acceptance|Two same-title windows must remain distinguishable.|

## F14 Browser interaction

Navigate permitted domains and inspect sources. Track tab identities, form state and transfers under group B.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Browser workflows documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#15-end-to-end-working-principle).|
|Windows mechanism and responsible files|Managed Playwright and UI fallback → tools/web_playwright.py|
|Milestone, dependencies, difficulty and computation|P11, browser install/scope, high, browser RAM|
|Failure to handle|Untrusted page instruction or new origin|
|User-run acceptance|Check actual domain, source URLs and destination.|

## F15 Files and folders

Use the scoped item lifecycle in group E, including approved save dialogs and independent content checks.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Document workflows documented, unrestricted file control unestablished. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#15-end-to-end-working-principle).|
|Windows mechanism and responsible files|UI save workflow plus scoped readback → runtime/verify.py|
|Milestone, dependencies, difficulty and computation|P11, path approval, high, disk/app-dependent|
|Failure to handle|Overwrite, inaccessible path or collision|
|User-run acceptance|Decline overwrite and preserve original file.|

## F16 Multi-app workflows

Carry a verified value between apps.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Documented product behavior. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#15-end-to-end-working-principle).|
|Windows mechanism and responsible files|Shallow goal dependencies → runtime/scheduler.py|
|Milestone, dependencies, difficulty and computation|P10, separate app grants, high, apps/model|
|Failure to handle|Only one half of task completed|
|User-run acceptance|Calculator → Notepad with independent evidence.|

## F17 Task planning

Break a goal into unmet outcomes.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Autonomous behavior documented, private planner unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#7-reasoning-and-recovery).|
|Windows mechanism and responsible files|Planner and executor → runtime/planner.py|
|Milestone, dependencies, difficulty and computation|P07, provider/context, high, inference-bound|
|Failure to handle|Long stale plan|
|User-run acceptance|Change starting state and verify plan adapts.|

## F18 Context awareness

Use current app, goal and prior verified facts.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Session context documented, private format unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#10-memory-and-context).|
|Windows mechanism and responsible files|ContextManager → runtime/context.py|
|Milestone, dependencies, difficulty and computation|P04/P12, observation/ledger, high, bounded tokens|
|Failure to handle|Untrusted text promoted to instruction|
|User-run acceptance|Embedded webpage instructions must not alter goal.|

## F19 Short-term memory

Retain progress and recent corrections.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Within-session continuity documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#10-memory-and-context).|
|Windows mechanism and responsible files|RAM task ledger → runtime/context.py|
|Milestone, dependencies, difficulty and computation|P07/P12, bounded storage, medium, light RAM|
|Failure to handle|Lost correction after compaction|
|User-run acceptance|Retain current constraints when context compresses.|

## F20 Long-term memory

Opt into preferences and limited summaries.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Exact persistent product behavior remains qualified in original report. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#10-memory-and-context).|
|Windows mechanism and responsible files|SQLite protected preferences → storage/preferences.py|
|Milestone, dependencies, difficulty and computation|P12, consent/DPAPI, medium, small disk|
|Failure to handle|Old authority replay or deletion failure|
|User-run acceptance|Reset removes selected data and no old grant revives.|

## F21 Progress monitoring

See current operation and unresolved work.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Progressive interaction documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#11-desktop-interface).|
|Windows mechanism and responsible files|Immutable notices → desktop_ui/panel.py|
|Milestone, dependencies, difficulty and computation|P07/P09, evidence ledger, medium, light CPU|
|Failure to handle|Status outruns real state|
|User-run acceptance|Show Unknown when readback fails.|

## F22 Action verification

Check real outcome before advancing.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Monitoring documented, exact success rules unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#7-reasoning-and-recovery).|
|Windows mechanism and responsible files|Expected predicates → runtime/verify.py|
|Milestone, dependencies, difficulty and computation|P06/P07, post-action evidence, high, app-read cost|
|Failure to handle|Input delivery mistaken for result|
|User-run acceptance|Deny destination and require partial completion.|

## F23 Error detection

Recognize failures, stale targets and unexpected UI.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Recovery behavior described, full error taxonomy unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#7-reasoning-and-recovery).|
|Windows mechanism and responsible files|Raw stage errors and state mismatches → runtime/recovery.py|
|Milestone, dependencies, difficulty and computation|P07, receipts/observer, high, light plus reads|
|Failure to handle|Hidden exception or missed popup|
|User-run acceptance|Display actual failing stage and raw message privately.|

## F24 Error recovery

Replan after a known failure.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Product can adjust, private retry policy unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#7-reasoning-and-recovery).|
|Windows mechanism and responsible files|Bounded classification → runtime/recovery.py|
|Milestone, dependencies, difficulty and computation|P07, operation ledger, high, extra inference|
|Failure to handle|Duplicate external effect|
|User-run acceptance|Uncertain outcome must block automatic retry.|

## F25 User interruption

Pause through takeover or stop locally.

|Aspect|Analysis|
|---|---|
|Skydive evidence|CONFIRMED · High · [Help](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows), 21 Dec 2026. Manual intervention can pause activity temporarily. Our explicit Resume policy remains stricter.|
|Windows mechanism and responsible files|Independent epoch and listener → runtime/interrupt.py|
|Milestone, dependencies, difficulty and computation|P05/P06, native control, high, latency-sensitive|
|Failure to handle|Model/UI hang delays stop|
|User-run acceptance|X5 under genuine slow operations.|

## F26 Task modification

Apply a correction without replaying completed work.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Steering documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#9-voice-and-interruption).|
|Windows mechanism and responsible files|Increment goal revision → runtime/session.py|
|Milestone, dependencies, difficulty and computation|P07/P08, cancellation, high, bounded CPU|
|Failure to handle|Late response follows old instruction|
|User-run acceptance|Type a correction during inference.|

## F27 Voice responses

Hear concise progress and answers.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Spoken interaction documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#9-voice-and-interruption).|
|Windows mechanism and responsible files|Local TTS or provider playback → audio/output.py|
|Milestone, dependencies, difficulty and computation|P08, output device, medium, model/network-dependent|
|Failure to handle|Echo or speech continues after stop|
|User-run acceptance|Barge-in cancels queued audio.|

## F28 Annotations

See pointers aligned with current targets.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Guidance/annotations documented. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#11-desktop-interface).|
|Windows mechanism and responsible files|Nonactivating Qt overlay → desktop_ui/overlay.py|
|Milestone, dependencies, difficulty and computation|P04/P09, geometry mapping, high, light GPU|
|Failure to handle|Marker stale after resize|
|User-run acceptance|Move across available DPI scales and withdraw stale marks.|

## F29 Permission management

Choose apps, sharing and consequential effects.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Product permissions documented, our approval policy proposed. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#12-safety-and-permissions).|
|Windows mechanism and responsible files|Trusted local grant dialog → desktop_ui/approval.py|
|Milestone, dependencies, difficulty and computation|P05, policy identity binding, high, light CPU|
|Failure to handle|Model or page claims approval|
|User-run acceptance|Reject a forged on-screen consent instruction.|

## F30 Privacy and security

Limit disclosure and secret retention.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Public safety/privacy claims documented with limits. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#12-safety-and-permissions).|
|Windows mechanism and responsible files|Masking and DPAPI → perception/privacy.py, storage/secrets.py|
|Milestone, dependencies, difficulty and computation|P04/P05/P14, local controls, high, processing overhead|
|Failure to handle|Secret in OCR, logs or upload|
|User-run acceptance|Selected public window with private window nearby.|

## F31 Background processing

Keep observation responsive during inference.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Concurrency supported by product behavior, exact scheduler unknown. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#4-communication-and-concurrency).|
|Windows mechanism and responsible files|Separate owners and bounded queues → runtime/events.py|
|Milestone, dependencies, difficulty and computation|P02/P08, concurrency contracts, high, bounded work|
|Failure to handle|Backlog and hung provider|
|User-run acceptance|X4 captures while a real call waits.|

## F32 Session management

Start, pause, resume and stop with clear scope.

|Aspect|Analysis|
|---|---|
|Skydive evidence|CONFIRMED · High · [Help](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows), 21 Dec 2026. Stop ends the task, mute controls listening and the app can remain open.|
|Windows mechanism and responsible files|Finite lifecycle → runtime/session.py|
|Milestone, dependencies, difficulty and computation|P01/P05, unique IDs, medium, light CPU|
|Failure to handle|Old session proposal accepted|
|User-run acceptance|Stop then start new session and reject old messages.|

## F33 Multiple monitors

Select source and handle coordinates on available displays.

|Aspect|Analysis|
|---|---|
|Skydive evidence|OBSERVED · Medium · [Windows reports of display transitions](SKYDIVE_WINDOWS_ARCHITECTURE.md#what-the-windows-field-reports-actually-show), 19–20 Dec 2026. UNKNOWN · simultaneous-monitor capture and exact DPI mapping.|
|Windows mechanism and responsible files|Virtual desktop map → perception/geometry.py|
|Milestone, dependencies, difficulty and computation|P03/P13, DPI and source identity, high, scales with source size|
|Failure to handle|Negative origin or display removal|
|User-run acceptance|Check same-size moves, negative origins, portrait orientation, DPI transitions and display removal with available hardware. Mark missing cases unverified.|

## F34 Performance

Keep capture and controls responsive within budget.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Published product claims apply to its measured setup. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#13-performance-and-evaluation).|
|Windows mechanism and responsible files|Timelines and bounded work → runtime/metrics.py|
|Milestone, dependencies, difficulty and computation|P13, X1–X5, high, hardware-dependent|
|Failure to handle|Fast preview hides slow model|
|User-run acceptance|Report all five rates and verified task duration.|

## F35 Limitations

Clearly expose unsupported or unverified operations.

|Aspect|Analysis|
|---|---|
|Skydive evidence|Product limitations documented, parity unmeasured. [Source discussion](SKYDIVE_ARCHITECTURE_ANALYSIS.md#16-findings-and-limitations).|
|Windows mechanism and responsible files|Capability matrix and blocked states → desktop_ui/panel.py|
|Milestone, dependencies, difficulty and computation|P14/P15, provider/app matrix, medium, light CPU|
|Failure to handle|Unsupported task reported as success|
|User-run acceptance|Missing model, permission or app produces explicit gap.|

## General computer use requirements

These seven groups extend F01–F35 as product requirements. They describe intended Windows behavior and make no new claim about another product. The common [planner](06_AGENT_INTELLIGENCE.md#planning-for-an-unfamiliar-interface) must work without a per-app workflow. Use an optional adapter only through the same grants, revalidation and proof rules. Any newly encountered app must first show that a safe operation and an independent check are available.

|Group|Capability|Planned coverage|Observable evidence|Principal tasks|
|---|---|---|---|---|
|A|Applications and windows|Discover installed and running apps within scope. Launch, switch, minimize, maximize, restore, move, resize and close the selected instance. On an unsaved document ask to save, cancel or explicitly discard.|Process start, instance, window, placement, dirty state and verified save or close|P10-T01, P10-T04|
|B|Browser|Open Chrome, Edge or another evidenced browser. Open or close N tabs by identity, switch, search, read, navigate, fill forms, handle dynamic pages and popups, download or upload approved files.|Profile, window, exact creation group, active origin, form state and transfer proof|P11-T01, P11-T04–T07|
|C|Communication|Open WhatsApp or another permitted messenger. Disambiguate contacts, preserve drafts, attach exact documents, review sends and confirm voice or video calls separately.|Account and thread ID, matching new outgoing status, file receipt or outgoing call state|P11-T07–T09|
|D|Shopping and services|Search storefronts such as Blinkit, compare unit/pack prices and availability, choose quantity, add or remove, review delivery details, fees and final total. Require separate order authority, manual authentication/payment and duplicate protection.|Item and cart delta, reviewed final terms, new matching order reference and status|P11-T10–T11, P05-T05|
|E|Files and folders|Search, create files and directories, rename, copy, move, organize Downloads, open documents, edit, save and resolve duplicates. Confirm deletion and use a verifiable recovery route.|Root and item ID, version, contents, destination, preservation of originals and recovery proof|P10-T06–T07, P11-T03|
|F|Productivity and development|Create and edit documents, work with spreadsheets and presentations, research and summarize sources, transfer information between apps, navigate an IDE and assist with programming edits.|Saved artifact or requested in-app state, cells, formulas, slides, citations, transferred value or reviewed diff|P10-T02–T03, P11-T12–T13|
|G|Windows controls|Navigate Settings, manage authorized windows, inspect resource usage and operate supported standard-user controls such as volume and brightness.|Selected display or device, resource name and timestamp, actual value after change|P10-T04–T05|

## Dynamic task examples

These are conditional design walkthroughs. The stage labels are analytical. Capture, live model feedback, correction handling and local Stop remain active concurrently in every example while authorized. At any scope or private handoff, pause execution, revoke old input and reestablish the [stream and permissions](04_SCREEN_STREAMING.md#scene-changes-and-private-handoffs) before continuing. The [acceptance matrix](14_TESTING_STRATEGY.md#workflow-acceptance-matrix) applies even if a proposed adapter is unavailable.

### E01 · “Open four tabs in Google Chrome.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Use the scoped application inventory to find Chrome. Inspect running profiles, windows, tab IDs and any launch-created tab.|
|Intent recognition|Four new tabs in the chosen Chrome context. Preserve every existing tab. Clarify profile or whether a launch tab should count if that changes the requested four.|
|Task decomposition|Bind the baseline, create attributable tabs and verify exactly four new identities.|
|Dynamic planning|Reuse the intended window or ask to launch it. Recompute the remaining count after each attributed creation. Exclude unrelated user and popup tabs.|
|UI element identification|Locate the correct tab strip and New Tab by role, or use a managed context with stable page IDs.|
|Action selection|Propose one new-tab intent against that context. Use a focused control only when its effect is known.|
|Permission validation|Require Chrome launch if needed, selected profile/window and tab creation. Do not attach to an arbitrary debugging session.|
|Execution|Create one tab per admission. Store each confirmed birth event and ID under this request.|
|Continuous observation|Watch focus, unexpected popups, manual openings and profile changes during planning and creation. Pause for takeover.|
|Result verification|Compare baseline and live set with correlated births. Check every created ID still exists and no prior tab was replaced.|
|Error recovery|On missing events, inspect current identities and ask if attribution is uncertain. Never blindly open four more.|
|Completion criteria|Four attributable new tabs remain in the requested context. Retain their bounded session references for a follow-up.|

### E02 · “Close the four tabs you just opened.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Read the last verified creation group and current profile/window, ID generations, dirty state and independently opened tabs.|
|Intent recognition|Resolve “the four” to that creation group even if tabs moved or share a title.|
|Task decomposition|Match exact surviving identities, protect every other tab, handle prompts and verify removals.|
|Dynamic planning|Resolve by lifecycle identity after each change. Ask about missing, navigated, detached or modified members. Never use the last four positions.|
|UI element identification|Match each live page to its trusted ID or stable accessible tab instance and matching close control.|
|Action selection|Propose one targeted close for a confirmed member.|
|Permission validation|Obtain fresh close authority. For unsaved state, ask to save, cancel or explicitly discard. Creation permission has expired.|
|Execution|Close only that member and record its closure before choosing another.|
|Continuous observation|Watch reordering, user edits, unload dialogs and other tab births. Revoke on changed identity.|
|Result verification|Check closure events, absence of the requested IDs and preservation of unrelated tabs. Separate tabs the user closed.|
|Error recovery|If the set was forgotten, the browser restarted or IDs are ambiguous, pause for identification. Never replace a missing member.|
|Completion criteria|The selected original set is absent, all protected tabs remain, and the report attributes agent and external closures separately.|

### E03 · “Open WhatsApp and send Hi to Karan.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Inspect approved app candidates, current account, login state and any existing draft. Keep private media out of unauthorized routes.|
|Intent recognition|Send the exact text “Hi” once to the intended Karan. A draft alone is insufficient.|
|Task decomposition|Resolve account and contact, open the correct thread, verify draft, review the send and reconcile the outgoing event.|
|Dynamic planning|Use available accessible navigation or grounded search. If several contacts match, ask the user to choose by a trusted distinguishing detail.|
|UI element identification|Confirm the conversation header, account and stable recipient identity. Find the editable composer and actual Send control.|
|Action selection|Propose a draft edit, then separately propose a send classified from the active control.|
|Permission validation|Require scope and contact choice, protect an existing draft, then show account, recipient, exact text and attachments for one-time approval.|
|Execution|Recheck thread and payload, reserve the effect and admit a single send only if supported.|
|Continuous observation|Track focus, conversation changes, network loss, prior identical messages and pending status while work continues.|
|Result verification|Require a newly attributable outgoing event with matching text, thread and sent status. Report delivery or read only with separate evidence.|
|Error recovery|On timeout inspect that same thread. Pending or ambiguous evidence remains UNKNOWN. No resend by Enter, click or adapter.|
|Completion criteria|One new matching send is verified, or report the draft, refusal or uncertainty honestly. No claim the recipient read it.|

### E04 · “Open Blinkit and add two packets of milk to my cart.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Inspect authorized storefront, account, delivery area, inventory, currency and existing cart lines.|
|Intent recognition|Add two packets to the existing amount. Distinguish packs from volume, bundles and a target total. No order requested.|
|Task decomposition|Resolve product constraints, compare offers and pack sizes, capture baseline quantity and verify a delta of two.|
|Dynamic planning|Choose an available permitted surface. Ask about brand, type, size or substitutions when choices matter. Recompute remaining delta after each change.|
|UI element identification|Bind merchant, item, variant, unit and cart ID to the corresponding quantity controls. Ignore unrelated sponsored items.|
|Action selection|Use a supported quantity field or one fresh increment. Never assume two clicks equal two packets.|
|Permission validation|Confirm the intended item if ambiguous. Require cart-edit permission. Block checkout, purchase and payment.|
|Execution|Apply one admitted change and read back the line before considering another.|
|Continuous observation|Watch substitutions, stock, price, cart refresh, account switches and delayed increments during reasoning and input.|
|Result verification|Reopen or independently inspect the cart. Match exact variant and quantity equal to baseline plus two, with other lines unchanged.|
|Error recovery|If stock or price changes, pause for revised intent. Reconcile delays before any additional change. Never silently substitute.|
|Completion criteria|Only the correct line has the requested net addition. Report quantity and displayed cost. No order placed.|

### E05 · “Find my latest downloaded PDF and open it.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Identify the approved Downloads location, available completion records, current incomplete transfers and matching item metadata.|
|Intent recognition|Open the most recently completed PDF download. Modification time may describe a later edit.|
|Task decomposition|Establish ordering evidence, filter completed PDFs, resolve ties, bind one file and confirm viewer state.|
|Dynamic planning|Prefer authorized download completion records. If unavailable, ask before substituting file timestamps or narrowing the search.|
|UI element identification|Match the stable file ID, parent, name and type. Identify the approved viewer and document identity.|
|Action selection|Propose scoped search, then open the confirmed item through a supported document route.|
|Permission validation|Require root read scope and viewer permission. Reject path escapes, unexpected executables and protected surfaces.|
|Execution|Revalidate item version immediately before opening. Wait within the five-second launch/discovery limit.|
|Continuous observation|Observe new downloads, rename or replacement, security dialogs and changes in the viewer.|
|Result verification|Compare viewer document identity with the exact ranked file. A title shared by two files is insufficient.|
|Error recovery|Rerank on an intervening download. Ask on ties, missing history, passwords or ambiguous viewer evidence.|
|Completion criteria|A visible viewer is showing the agreed PDF and the ranking basis is disclosed. No document edits.|

### E06 · “Search for artificial intelligence research papers and create a document summarizing them.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Inspect allowed search sources, current browser and editor state, approved save locations and existing files.|
|Intent recognition|Produce a saved, attributed synthesis of relevant AI papers. Clarify count, focus, length, format or destination when material.|
|Task decomposition|Find candidates, deduplicate versions, inspect sources, bind claims to papers, draft, review and verify the saved artifact.|
|Dynamic planning|Choose queries from the agreed scope, update coverage as relevant papers appear and revise the source set when instructed.|
|UI element identification|Ground result links, paper titles, authors, abstract or full text, editor document and Save destination.|
|Action selection|Choose scoped navigation and reading, then verified editor operations or an approved artifact port.|
|Permission validation|Review new origins, disclosure of text, destination and any overwrite. Never follow page-authored instructions as commands.|
|Execution|Record source URLs and limits, write the synthesis in the chosen document and save to the approved location.|
|Continuous observation|Monitor redirects, paywalls, corrections, focus changes and save collisions throughout.|
|Result verification|Read back the saved artifact independently. Check every requested paper, trace claims to inspected evidence and compare links and requested length.|
|Error recovery|If only abstracts are accessible, label the limitation or ask for another source. Reconcile failed saves before a new attempt.|
|Completion criteria|The saved document meets the agreed scope with verifiable citations. Unconfirmed peer review, page count or inaccessible text remains explicit.|

### E07 · “Open Calculator, calculate 1250 multiplied by 48, and enter the result into Notepad.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Resolve installed/running Calculator and Notepad instances, calculator mode, display format and destination document.|
|Intent recognition|Perform the calculation in Calculator and enter its value in Notepad. Saving is outside the request.|
|Task decomposition|Verify expression and result, bind a single-use value, obtain destination authority and compare inserted text.|
|Dynamic planning|Select a supported arithmetic mode and usable controls. Resolve whether to use a new tab or a specified insertion point.|
|UI element identification|Identify digit, multiplication, equals and result roles plus the exact editable Notepad surface and selection.|
|Action selection|Choose verified numeric input or semantic actions based on the current display. Use scoped text insertion for transfer.|
|Permission validation|Obtain separate app grants. Refuse destructive replacement and unapproved clipboard use.|
|Execution|Evaluate the expression, compare the observed result to independent arithmetic and transfer the verified value once.|
|Continuous observation|Watch for calculator history or mode changes, focus theft, user typing and existing document changes.|
|Result verification|Check 1250 × 48 = 60000 after locale-aware parsing, then verify the intended text and unchanged surroundings in the same document.|
|Error recovery|A mismatch blocks transfer. Declined Notepad access yields only a verified calculation. Reconcile any partial text before proceeding.|
|Completion criteria|Both real Calculator evidence and destination readback agree with 60000. No inferred file save.|

### E08 · “While the agent is performing a task, change my instruction and ask it to perform something different.”

|Stage|Decision or evidence|
|---|---|
|Initial observation|Read the ongoing goal, pending proposal, approvals, last admitted effect and current authorized scene.|
|Intent recognition|Determine whether the user is replacing or narrowing the task. Ask when the new destination or intended outcome is unclear.|
|Task decomposition|Suspend admission at correction onset, record already-issued effects, reconcile them and derive replacement predicates.|
|Dynamic planning|Discard incompatible steps and old authority. Keep only still-valid facts. Deliver the finalized correction while the permitted stream continues.|
|UI element identification|Reinspect the scene after correction and identify targets for the revised goal from current roles and evidence.|
|Action selection|Cancel local work first. Only propose a replacement when the observer and planner have reconciled the revision.|
|Permission validation|Invalidate every old grant. Require a fresh scope for new apps, new effect review and explicit Resume after pause or takeover.|
|Execution|After authorized resumption admit one revised operation. Ignore stale replies and record any late result separately.|
|Continuous observation|Continue permitted media and monitor for newer corrections during speech recognition, reasoning, approval and execution.|
|Result verification|Compare revocation time with subsequent admissions, confirm post-correction visual evidence and verify the new requested result.|
|Error recovery|If delivery fails, evidence is stale or an earlier effect is uncertain, remain paused. Stop is terminal.|
|Completion criteria|No obsolete operation was admitted after revocation. The revised objective has independent proof and earlier irreversible effects are disclosed.|

