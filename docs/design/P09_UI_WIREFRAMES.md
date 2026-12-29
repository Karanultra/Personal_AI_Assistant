# Operator UI Wireframes & Event Contract Proposal (P09)

**Status:** Design specification only (no P09 runtime code yet).  
**Owner:** `@ahmwx` · **Reviewer:** `@Karanultra`  
**Refs:** [`#22` (P09)](https://github.com/Karanultra/Personal_AI_Assistant/issues/22), [`#71`–`#75`](https://github.com/Karanultra/Personal_AI_Assistant/issues/71), [`#45` (P04-T03)](https://github.com/Karanultra/Personal_AI_Assistant/issues/45), [`#126` (D09)](https://github.com/Karanultra/Personal_AI_Assistant/issues/126)  
**Design basis:** [UI_UX.md](../planning/UI_UX.md) · [MASTER_PLAN.md](../MASTER_PLAN.md) · [09_SECURITY_AND_PRIVACY.md](../planning/09_SECURITY_AND_PRIVACY.md)

---

## 1. Always-Visible Safety Guarantees

Every active view must make these five facts readable **without opening developer diagnostics** and **without relying on colour alone**:

1. **Selected target** (window title + app name, or `None — Idle`).
2. **Data disclosure** (what leaves the device and which provider receives it, or `Local only — nothing sent`).
3. **Authority & mode label** (`Guide (read-only)` vs `Act`, plus honest live status — e.g. `Local preview — live AI monitoring unavailable` or `Sampled AI mode — live AI monitoring unavailable`).
4. **Pending / current step** (or `Outcome unknown` if delivery is unconfirmed).
5. **Stop control** (reachable without opening a nested menu, enabled whenever a session exists).

---

## 2. Core Surface Wireframes

### 2.1 Companion Floating Bar (Everyday View)

Compact, always-on-top, non-focus-stealing bar that expands into the full main panel.

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ ● Live | Guide (read-only) | Target: Untitled - Notepad      [Expand] [Hide]│
│ Mic: Off [PTT] · Sends to: None (local only)                               │
│ ────────────────────────────────────────────────────────────────────────── │
│ [ Type a goal or correction…                                     ] [Send]  │
│ [Pause]                                            [■ STOP  Ctrl+Alt+Q]    │
└────────────────────────────────────────────────────────────────────────────┘
```

- **Separate controls:** `Mic / PTT` (audio only), `Pause` (physical takeover), `Hide` (panel visibility only, tray indicator stays visible), `Stop` (ends session and revokes all authority immediately).
- **Focus rule (D09):** Progress updates and spoken replies never steal keyboard focus from the user's app.

### 2.2 Expanded Main Panel

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Target: Untitled - Notepad  [Change source]      Mode: Guide (read-only)   │
│ Live status: Local preview — live AI monitoring unavailable                │
│ Sends to: None (local only) · Cap: ₹—/day · Used: ₹—                       │
├────────────────────────────────────────────────────────────────────────────┤
│  ✓ Verified   Focused editor (HWND verified)                               │
│  ✓ Verified   Typed text and read back matching content                    │
│  … Verifying  Checking current window state                                │
│  ? Unknown    Action result unconfirmed -> [Check status] [Take over]      │
├────────────────────────────────────────────────────────────────────────────┤
│ [ Tell me what to do, or correct me…                             ] [Send]  │
│ [Mic: Off] [Pause] [Diagnostics ▸]                 [■ STOP  Ctrl+Alt+Q]    │
└────────────────────────────────────────────────────────────────────────────┘
```

- **Exact result labels:** `Verified`, `Partial`, `Failed`, `Blocked`, `Cancelled`, `Unknown`. Never animate completion before verification.
- **No one-click resend/reorder** on `Unknown` — offer `Check status` and `Take over` only.
- **Diagnostics drawer** is collapsed by default (holds today's 18 capture counters from `main.py`).

### 2.3 Source List (Window Picker for Act Mode)

Addresses `F1` (`GraphicsCapturePicker` yields no HWND): preview mode keeps the Windows picker (`P02`), while Act mode needs a verified window identity.

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Choose One Target Window                                         [Cancel]  │
│ Only this window will be observed. Password fields are never read.         │
├────────────────────────────────────────────────────────────────────────────┤
│  [ Search running windows…                                              ]  │
│                                                                            │
│  ○ Untitled - Notepad                 notepad.exe          PID 12480       │
│  ○ Calculator                         CalculatorApp.exe    PID 9412        │
│  ○ Docs - Microsoft Edge              msedge.exe           PID 18204       │
│                                                                            │
│  Scope: Window only (default) · Microphone: Off                            │
├────────────────────────────────────────────────────────────────────────────┤
│ [Cancel — stay Idle]                                   [Start observing]   │
└────────────────────────────────────────────────────────────────────────────┘
```

- Cancel always returns cleanly to `Idle`.
- Human selection wait uses `arm_user_selection()` (120 s default, separate from the 15 s automated watchdog) with `Stop` enabled throughout.

### 2.4 Trusted Approval Dialog (Consequential Actions)

Separate trusted local window. **No preselected approval, no auto-approve on timeout, never dismissed by on-screen or model text.**

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Review Required — Expires in 48 s                                          │
│                                                                            │
│ Action:   Send message                                                     │
│ App:      Slack (PID 8810 · verified target)                               │
│ Target:   #project-updates (Workspace: Acme)                               │
│ Content:  "Build #42 passed checks and is ready for review."               │
│                                                                            │
│ Warning:  This effect cannot be undone automatically.                      │
├────────────────────────────────────────────────────────────────────────────┤
│ [Decline]  [Revise]  [Take over]  [Allow once]     [■ STOP  Ctrl+Alt+Q]    │
└────────────────────────────────────────────────────────────────────────────┘
```

- Any change to target, recipient, path, content, or instruction revision immediately invalidates the dialog and voids the grant.
- For logins, passwords, MFA, or payment steps: display **Private Takeover** instructions (`agent input paused; complete this directly in the app, then click Resume to re-observe`).

### 2.5 Click-Through Highlight Overlay (`P04-T03` / `P09-T03`)

- Transparent, click-through, non-activating outline drawn around the **local element's current verified rectangle** (never raw model coordinates).
- Short plain-text label (e.g., `"Click Save here"` — no click performed in Guide mode).
- Clears automatically on any source change, focus change, window move/resize, DPI change, instruction revision bump, or `Stop`.

---

## 3. Accessibility & Keyboard Contract

- Every control is keyboard-reachable with visible focus outline and explicit `accessibleName` / `accessibleDescription`.
- Status indicators always pair **text + icon/shape + colour** (never colour alone).
- Support scalable text, system light/dark or high-contrast theme, and reduced motion.
- [D09 defaults and user checks](../validation/SESSION_CONTROLS.md) specify configurable `Ctrl+Shift+Space` to open and `Ctrl+Alt+Q` to Stop. Show only working bindings. An activation conflict preserves taskbar access. Emergency shortcut failure disables Act. Guide then requires a warning and a working visible Stop. Double Escape is supplementary only.

---

## 4. Proposed Backend → UI Event Contract (For `@Karanultra` Review)

Plain immutable dataclasses/tuples emitted across the Qt boundary (zero COM, network, or blocking calls on the Qt main thread):

| Event | Key Fields | UI Effect |
| --- | --- | --- |
| `SessionStateChanged` | `state`, `epoch`, `revision`, `reason` | Update state badge, clear stale approvals/overlays on epoch or revision change |
| `ModeStatusUpdated` | `capture_ok`, `live_input_ok`, `awareness_label`, `provider_name`, `data_scope` | Render exact honest mode label; revoke `Act` UI if live gate drops |
| `TargetChanged` | `hwnd`, `pid`, `title`, `app_name`, `valid` | Update target header; clear overlay if `valid=False` |
| `StepVerdictRecorded` | `operation_id`, `status` (`verified`/`partial`/`failed`/`blocked`/`cancelled`/`unknown`), `summary`, `error_stage`, `raw_error` | Append timeline item; keep raw error in private detail drawer |
| `ApprovalRequested` | `grant_id`, `action`, `target_desc`, `content_preview`, `expires_monotonic_s`, `consequence` | Open trusted Approval Dialog with countdown and no default button |
| `OverlayUpdate` | `rect_px` (or `None`), `label`, `observation_id`, `revision` | Draw or clear click-through highlight; drop if revision mismatch |
| `SpendUpdated` | `day_used_usd`, `daily_cap_usd`, `currency_note` | Update budget indicator; show paused notice when cap hit |
| `CleanupStatus` | `session_closed`, `helper_exited`, `unconfirmed_detail` | Display honest cleanup result after `Stop` or window close |

---

## 5. Decisions Tied to These Screens

1. **[D09](../validation/SESSION_CONTROLS.md)** was approved for design on 29 December 2026. Start with microphone and speech output off. Default to push-to-talk after consent. Keep focus in the user's app during status updates and require explicit Resume after takeover. Runtime verification remains pending.
2. **`D02` (`#120`):** Confirm exact disclosure wording and private takeover transitions.
3. **Contract sign-off:** `@Karanultra` confirms or adjusts the Section 4 event fields before `P04-T03` / `P09` coding begins.
