# Session controls and operator checks

The project owner approved these design defaults on 29 December 2026 in [D09, issue #126](https://github.com/Karanultra/Personal_AI_Assistant/issues/126). Both shortcuts are configurable candidates until registration and actual key delivery are checked on the target machine. Live verification remains pending. This decision grants no desktop input, capture, microphone, provider, phase or release authority.

Start idle in **Guide** with no source selected. Keep the microphone and spoken output off. Never reconnect automatically. Guide is read-only. **Act** can attempt a desktop action only after all safety, capability and permission checks pass. See the [interface plan](../planning/UI_UX.md), [wireframes](../design/P09_UI_WIREFRAMES.md) and [Stop and takeover rules](../planning/09_SECURITY_AND_PRIVACY.md#stop-and-takeover).

## Opening the panel and stopping work

Opening the panel has a taskbar fallback. Stopping work must remain possible even when the interface or model is busy. This difference determines what happens when a shortcut is unavailable.

| Control | Default | If unavailable |
|---|---|---|
| Open panel | Try **Ctrl+Shift+Space**. Also provide taskbar and tray access. Opening the panel never starts recording, accepts a prompt, resumes work or types into the target. | Report the conflict and offer rebinding. Keep taskbar and tray access. An activation conflict alone does not disable a working emergency shortcut. |
| Emergency Stop | Try **Ctrl+Alt+Q**. Keep its listener independent of the UI, model and accessibility workers. Verify key delivery separately from registration. | Warn the user and disable Act. If the shortcut fails during Act, immediately revoke input, pause and invalidate pending actions. Restoring the shortcut never resumes a task. |
| Visible Stop | Keep a labelled, keyboard-accessible Stop visible during selection, preview, planning, review, execution, verification, pause and cleanup. Keep it on the collapsed bar and in the tray. Repeated presses must be safe. | If visible Stop cannot be used, prevent startup of a session or revoke the active session. Never hide the last usable control. |
| Double Escape | Offer as a supplementary gesture only where reliable outside text entry. Preserve normal text editing. | Omit where unreliable. It cannot satisfy the independent Stop requirement. |

Check both bindings even in Guide. **If the emergency shortcut fails, Guide may continue only with a reachable, working visible Stop and a clear warning.** Never display a failed binding as active. Offer rebinding without taking another application's keys. Preserve any prior working binding until a replacement is validated. Require a working independent emergency shortcut before enabling Act.

## What each control changes

- **Mute** ends microphone capture and submission. After separate microphone consent, default to push-to-talk. Open microphone requires explicit opt-in and a persistent indicator. A microphone grant alone never authorizes a cloud recipient. Keep text available when muted.
- **Spoken replies** start off. On interruption, stop playback, clear queued speech and suspend the old instruction at correction onset. Partial speech and the assistant's own playback cannot grant approval. Apply a finalized correction once.
- **Hide** collapses the panel. Keep the source, sharing, microphone, effective mode and Stop visible. Collapsing the panel does not stop media.
- **Pause or physical takeover** blocks new input immediately and invalidates pending actions. Show which authorized channels remain active. On explicit **Resume**, recheck the goal, grants, foreground target and fresh evidence. Focus changes, timers and late replies cannot resume work.
- **Private takeover** for authentication or payment stops capture, semantic reads, microphone and export before private entry. Clear pending media and report actual shutdown. After explicit Resume, require source reselection, fresh consent and independent reconciliation of anything the user completed. Never repeat an uncertain effect. Follow the [handoff rules](../planning/04_SCREEN_STREAMING.md#scene-changes-and-private-handoffs).
- **Stop** ends the session. Revoke local authority before waiting for the network or helper. Reject queued and late work, clear overlays, stop session media and release only inputs the agent holds. Report earlier effects and incomplete cleanup separately. A stopped session cannot resume. Quit performs the same revocation before exit.

## Focus, accessibility and pace

Keep progress, speech and overlays from taking focus. Move focus only when the user deliberately enters a control or opens a trusted review. Provide keyboard traversal, visible focus, accessible names, scalable text, high contrast, reduced motion and text alongside status colors. Invalidate pending proposals on input-method changes. Show the current mode, sharing state and cost status.

Default to one bounded, verified step at a time. A slower pace changes typing or pointer movement only. Keep observation, local Stop and corrections responsive. Check target identity and freshness before each effect. Unresolved outcomes block dependent actions. A second pointer is an annotation and gives no additional control over Windows.

## What the current preview establishes

The [preview](../../main.py) connects its Stop button to session shutdown. The [capture session](../../runtime/session.py) revokes its cancellation token. The [launch settings](../../runtime/settings.py) and [watchdog](../../desktop_ui/watchdog.py) distinguish the **5 s** launch and discovery maximum, **15 s** automated UI watchdog maximum and separate **120 s** default human picker wait. Keep Stop enabled while the picker is open. These deadlines do not establish key delivery, picker disappearance or actual Stop latency.

## Future user checks

Only the user runs live checks under [AGENTS.md](../../AGENTS.md), after the relevant build, phase and permission gates. Use approved disposable data. Early control checks require no agent input into another application.

| Task | User check when authorized | Evidence required |
|---|---|---|
| [#50](https://github.com/Karanultra/Personal_AI_Assistant/issues/50) · Emergency control | Check activation and emergency conflicts separately, then loss of emergency registration. With registration working, try visible Stop and the independent shortcut in separate attempts during a pending request, with focus inside and outside the composer. | Activation conflict preserves taskbar access. Emergency failure disables Act. Guide warns and requires visible Stop. A late reply cannot restore authority. |
| [#56](https://github.com/Karanultra/Personal_AI_Assistant/issues/56) · Selection | Move the target or edit the source after a proposal. Pause and resume using a disposable document. | The stale selection is rejected. Only a newly resolved target matching the intended text can be used. |
| [#66](https://github.com/Karanultra/Personal_AI_Assistant/issues/66) · Speech | Start with mic denied. In a separately approved voice trial, interrupt a spoken reply and change a pending target. | Text works while muted. Playback stops, the old proposal is withdrawn at correction onset and the revised goal applies once. No self-authorization. |
| [#71](https://github.com/Karanultra/Personal_AI_Assistant/issues/71) · Onboarding | Open from taskbar, tray and keyboard over a disposable editor. Check keyboard-only access, focus indicators and screen-reader labels. Leave the picker unselected and try Stop. | The editor stays unchanged. No automatic media starts. Stop is accessible, selection is cancelled and the picker actually disappears. Record helper exit separately. |
| [#72](https://github.com/Karanultra/Personal_AI_Assistant/issues/72) · Steering | Switch input methods during a proposal. Try Hide, Mute, Pause and Stop separately. Check private takeover without entering real secrets. | Indicators match the active channels and costs. The old proposal cannot execute. Resume needs fresh evidence. Stop is terminal. |

For [X5](../planning/14_TESTING_STRATEGY.md#x5-interruption-and-cancellation) and [G05](../planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates), record at least 30 independent observations per timing condition. Target local Stop receipt to revocation p95 below 100 ms with zero new mutating admissions after revocation. Record sample count, median, p95, maximum, timeouts, already admitted effects and cleanup separately.

Keep the build, Windows version, input method, focus location, registration and delivery results, visible outcome and any exact error stage in a private record. Publish only approved, sanitized outcomes. Reopen D09 if shortcut conflicts, accessibility barriers, privacy failures or takeover behavior invalidate these choices.
