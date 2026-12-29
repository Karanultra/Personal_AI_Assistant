# Interface and interaction plan

The [approved D09 controls and user checks](../validation/SESSION_CONTROLS.md) cover shortcut conflicts, visible Stop, voice, focus, accessibility, pacing and takeover. The design decision leaves live verification pending.

## Mandatory live status

Display local capture, model input, current-screen understanding, correction handling, target freshness and local control as separate capabilities. A preview never earns a live-AI badge. Use the exact mode labels in [the provider plan](05_AI_MODEL_COMPARISON.md#user-visible-modes), including “Sampled AI mode — live AI monitoring unavailable.”

On stream loss, revoke task input before updating presentation. Show the reason and a proposed target of 250 ms for status refresh. Offer fallback only after explicit disclosure and choice. A user may keep a local preview while the live product is unavailable. Provider acknowledgements must not be displayed as proof that the model understood a change.

## Main surfaces

Preserve the useful PySide6 styling and settings. Introduce a floating panel, nonactivating annotation layer, system tray and one trusted permission dialog. The panel always distinguishes Guide from Act, current source, microphone, cloud sharing and task state. Colors supplement text and accessible labels.

|Surface|Information and controls|Behavior and failure state|
|---|---|---|
|Floating assistant|Text composer, mic toggle, Guide/Act, current step, Pause/Resume and Stop|Composer stays usable during model work. Progress updates do not steal focus.|
|Collapsed panel|Task status, selected source and Stop|Hide retains a visible capture indicator. Tray remains accessible.|
|Tray|Open panel, start selection, privacy status, Stop and Quit|Quit revokes and closes owned helpers before exit. No silent task continuation.|
|Overlay|Current target outline, pointer and short explanation|Click-through and nonactivating where supported. Clear on source, geometry or revision change.|
|Task view|Goal, verified outcomes, next step, blocked reason, evidence summaries|Never animate completion before verification. Distinguish partial completion and Unknown.|
|Permission dialog|Exact effect, recipient/domain/path, content preview, Allow once and Decline|Separate trusted window, expiry visible. No preselected approval or model-supplied consent.|
|Provider picker|Local/cloud label, required modalities, current capability state, estimated price and key status|Disable unsupported Act routes. Changing provider revokes old proposals.|
|Settings|Devices, output volume, shortcuts, accessibility, action pacing, budget and retention|Validate conflicts and bounds. Invalid changes preserve the prior valid setting.|
|Privacy panel|Selected source, disclosure preview, mic and export state, stored-data inspection/reset|Revocation immediately stops further submission and input authority.|
|Errors|Raw message and stage in a private detail view, actionable state in the panel|Failure persists until acknowledged or resolved. No false success toast.|

## Onboarding

1. Explain local observation and optional cloud sharing, then start idle. No microphone or screen acquisition from a timer.
2. Select Guide or Act, with Act unavailable until its required controls and capability checks pass.
3. Pick one real window using the supported selection UI. Show its name and scope indicator. Cancel returns to Idle.
4. Choose local or cloud provider. A cloud route explains what evidence leaves the device, account terms and configured cap. Store keys only through the protected vault.
5. Test shortcut registration through configuration checks. Actual input and capture behavior will be manually verified by the user in the relevant milestone.
6. Start the read-only “Show me where to type” Notepad demonstration. Offer Act only after the safety and input gates.

## Interaction states

|State|User sees|Available action|
|---|---|---|
|Idle|No active source, mic or sharing|Enter goal, configure or select source|
|Selecting|Native picker and scope explanation|Choose or cancel|
|Observing|Local preview/status and current source|Guide request, scope control, Stop|
|Planning|Current goal, provider and budget, editable composer|Correction, Pause, Mute or Stop|
|Reviewing|Specific consequence in trusted dialog|Allow once, Decline, revise or Stop|
|Executing|Current permitted operation and pacing|Take over, Pause or Stop|
|Verifying|Checking actual app outcome|Correction or Stop|
|Paused|Reason and unresolved effect if any|Inspect, revise, Resume with fresh state or Stop|
|Completed|Verified outcomes and remaining caveats|Start a new scoped task|
|Stopped|Final admitted effects and cleanup status|New session only|

Voice activity can display partial text, clearly marked incomplete. Correction onset suspends old input. Initially, partial speech may trigger target lookup only. Consequential actions wait for a final, unambiguous instruction and applicable review. Spoken output stops on barge-in, and text remains usable when muted.

## Accessibility and display

Use keyboard traversal, visible focus, screen-reader names, scalable text, high-contrast support and reduced motion. Keep Stop reachable without navigating a nested menu. Do not color-code safety states without text. Respect monitor bounds and per-monitor DPI. Persist panel placement only as a preference and recover it if a monitor disappears.

Separate action pacing from observation rate. A slower cursor or typing cadence cannot slow capture or local Stop. Avoid overlays covering a target during a physical hit test. Multi-monitor and alternative input support remain unverified until tested on real hardware.

## Acceptance

P09 checks focus retention, annotation movement, hidden-panel indicators and keyboard accessibility. X3 checks voice/text continuity. X5 checks Stop and takeover under delay. A user must be able to identify the current source, whether data is being shared and whether input is allowed without opening developer diagnostics.

## Decisions ordinary users must be able to see

1. Start idle. Offer a guided setup for local preview, a compatible local model or a supported provider with the user's own key. Explain data destination, cost cap and exact live eligibility before asking for media. Keep keys masked. Support replacing or removing them without editing files. A rejected key returns to settings with sharing off.
2. Show the current goal, selected app, observed state, proposed next action and evidence still needed. Make the current task editable by text or speech during planning, execution and verification. On correction, visibly cancel the old step and show which changes already happened.
3. Ask clear questions when multiple objects match. Show distinguishing details locally and allow Cancel. Contact selection never sends a message. Tab selection lists the retained creation group and marks changed or missing entries. A missing group requires the user to select again.
4. Show **Allow once**, **Decline**, **Revise** and **Take over** for consequential reviews. Display recipient and exact draft or attachments, call type, old and new file paths, cart delta or the complete order breakdown. Keep the order button separate from cart editing. Invalidate the decision if the reviewed details change.
5. During private takeover disable agent input and show whether screen and mic sharing have actually stopped. Ask the user to enter credentials or payment only in the intended application. Never request secrets in the composer. Resume requires reselection, fresh evidence and reconciliation of any user-completed effect.
6. Distinguish **Verified**, **Partial**, **Blocked**, **Cancelled** and **Outcome unknown**. For uncertain delivery offer **Check status** and **Take over**. Do not offer a one-click resend or reorder. Show preserved work, unresolved effects and private raw error details. Keep Stop reachable during every review.

Use keyboard navigation and screen-reader labels for permission choices, stream status, evidence and recovery. Provide plain-language controls to revoke a source, switch off provider sharing, clear stored preferences, review pending-effect storage and open the manual update guide. [X8](14_TESTING_STRATEGY.md#additional-feasibility-experiments) checks the whole path without developer tools.
