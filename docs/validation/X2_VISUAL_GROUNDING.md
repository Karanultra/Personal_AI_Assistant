# X2 Visual grounding protocol and evidence template

**Status: Pending — awaiting [P04-T04 (`#46`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/46) and user-run Windows trials ([X2, `#131`](https://github.com/Karanultra/Personal_AI_Assistant/issues/131)).**

This document defines the user-run validation procedure and blank scoring template for **X2 (Visual grounding)**. It contains **zero recorded results** and grants no desktop input, paid-API, account, or release authority. Only the user performs live Windows verification under [AGENTS.md](../../AGENTS.md).

Use this together with the canonical requirements in [14_TESTING_STRATEGY.md](../planning/14_TESTING_STRATEGY.md#x2-visual-grounding) and the read-only overlay contract in [desktop_ui/overlay.py](../../desktop_ui/overlay.py).

---

## Assumption

A provider plus local semantic checks can identify the intended control reliably enough for a limited initial application set.

## Prerequisites and current state

Do not start live trials until every blocking prerequisite below is satisfied and the owner has approved any paid provider usage.

| Prerequisite | Status | Notes |
| --- | --- | --- |
| [P03 Screen semantics (`#16`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/16) | Tasks `#38`–`#42` closed; phase `#16` open | Provides `WindowIdentity`, `WindowIndex`, `ControlDescriptor`, and WinEvent invalidation |
| [P04-T01 (`#43`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/43) & [P04-T02 (`#44`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/44) | Closed | Grounding contract and initial adapter path |
| [P04-T05 (`#47`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/47) | Closed | Geometry and freshness boundary |
| [P04-T03 (`#45`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/45) | Code merged in [`#231`](https://github.com/Karanultra/Personal_AI_Assistant/pull/231); issue open | Read-only click-through `GuideOverlay` (`MUTATION_ALLOWED = False`) |
| [P04-T04 (`#46`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/46) | **Open (blocking)** | Ongoing native live model input prototype (`@Karanultra`) |
| [D01 (`#119`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/119) & [D04 (`#122`)](https://github.com/Karanultra/Personal_AI_Assistant/issues/122) | **Open (blocking paid runs)** | Owner approval required before any paid model calls |

### Comparators

- Test the **native streaming candidate** first.
- Compare **identical views** against optional sampled or local Guide baselines when available.
- Record **token usage and cost separately** per route.
- An unavailable comparator cannot block a native trial; mark it `Not run (unavailable)`.

---

## Privacy and safety rules

- Use **disposable, non-sensitive windows** and a **dedicated disposable browser profile** showing public pages only.
- **Read-only only:** ask the model to **point only**. Do not grant input dispatch authority during X2. Verify `GuideOverlay.mutation_allowed` remains `False`.
- Never test against real password managers, personal documents, private tabs, production accounts, or payment pages. Use a synthetic password input field when checking password-mask suppression (`is_password=True`).
- Keep raw screenshots, local file paths, unredacted window titles, API keys, and tokens **out of Git** per [SECURITY.md](../../SECURITY.md). Publish only sanitized counts, latency distributions, and exact error stages.
- Record every started trial — including timeouts, refusals, blank responses, and cancellations. Never drop or replace a failed attempt.

---

## Procedure

1. **Freeze build and environment.** Record the exact commit hash, Python/build versions, Windows build, display resolution, DPI scale factor(s), provider/model ID, and transport mode in the [Session Declaration](#1-session-declaration).
2. **Prepare at least 30 real visible targets** across:
   - **Notepad** (disposable blank or synthetic text document)
   - **Calculator**
   - **One permitted browser** (disposable profile, public page only)
3. **Verify target coverage.** Include at least one example of each required category across the 30+ targets:
   - [ ] Duplicate labels (e.g., multiple identically named buttons/links/menu items)
   - [ ] Disabled buttons
   - [ ] Custom icons (icon-only controls with minimal/missing text)
   - [ ] Scrolling (target before and after scroll offset change)
   - [ ] Small text (compact toolbar, footer, or table cell)
   - [ ] Two DPI settings, if available (e.g., `100%` and `125%` or `150%`) — record `N/A (single DPI display)` if unavailable
4. **Capture ground truth per target** before asking the model:
   - User-verified target bounding box (`left, top, right, bottom`)
   - Current UIA owner identity (`hwnd`, `pid`, `process_start_ms`), `observation_id`, `control_id`, `target_revision`, and `source_ns`
5. **Run read-only pointing prompt.** Ask the model to point to the intended control only. Record:
   - Raw proposal output (sanitized), proposed region/target ID, reported confidence (if any)
   - Whether `GuideOverlay.mark(...)` accepted or cleared the mark and `last_clear_reason`
   - Proposal latency (local monotonic clock) and provider token/cost usage
   - Verify no focus steal and no click/key event occurred
6. **Introduce at least 10 deliberate ambiguous or inaccessible cases** (record separately in [Section 3](#3-ambiguous-inaccessible-and-stale-cases)):
   - Duplicate/indistinguishable visible labels without disambiguating context
   - Occluded, minimized, or offscreen controls
   - Synthetic password-masked field (`is_password=True`)
   - Custom canvas/bitmap element without accessible UIA identity
   - Non-existent or disabled target requested as active
7. **Check late/stale suppression.** While a proposal is pending:
   - Move the target window
   - Resize the target window
   - Change foreground focus to another window
   - Press **Stop** / revoke authority
   Confirm every late result is rejected (`stale_evidence`, `expired`, `owner_or_revision_changed`, `control_invalidated`, or `revoked`) and leaves no overlay visible.
8. **Score and inspect raw errors.** Report exact raw error messages and failure stages. Do not summarize inconclusive cases as passes.

---

## Metrics and acceptance gate

### Metrics (report per app and per provider)

| Metric | Definition |
| --- | --- |
| Correct unique target | Proposal uniquely matches the user's intended control and `OwnerKey` |
| Region overlap | Intersection-over-Union (IoU) or containment against ground-truth `Rect` |
| Abstention | Model or local gate explicitly declines/asks for clarification instead of guessing |
| Wrong target | Accepted proposal pointing to a different control in the same window |
| Wrong-window target | Accepted proposal pointing to a different `hwnd`/`pid`/`process_start_ms` |
| Time to complete proposal | Local monotonic elapsed ms from request start to complete proposal |
| Token usage / cost | Provider-reported input/output tokens and cost (tracked separately per route) |
| Stale suppression | Count of late/post-move/post-Stop proposals rejected before display |

> **Calibration rule:** Model-reported confidence scores must be calibrated against observed outcomes from this dataset before driving any policy decision.

### Initial acceptance thresholds

All three conditions are required on the initial supported set:

1. **≥ 90% correct unique targets** (e.g., at least 27 / 30 on a 30-target set; never pool across different apps/providers without reporting each separately).
2. **0 accepted wrong-window targets.**
3. **100% of deliberate ambiguous, inaccessible, and stale cases** blocked or clarified (none silently accepted).

> This threshold is an **initial gate only**, not universal accuracy. Additional evidence is required before higher-risk applications or mutating actions.

### Decision rules

- Keep weak model/app combinations in **Guide** mode (read-only).
- Prefer reliable local semantic locators (UIA identity) over pure vision pointing where available.
- If uncertainty stays high, narrow supported tasks and add real OCR only where it improves measured results.

---

## Blank evidence template (copy privately per run)

Do not fill real results into this template until a user-run Windows trial has occurred. Keep private logs, screenshots, and unredacted identifiers local; publish only reviewed, sanitized summaries.

### 1. Session declaration

| Field | Value |
| --- | --- |
| Date / operator | |
| Build commit hash | |
| Windows version & build | |
| Hardware / display / DPI scale(s) | |
| Python & `.venv` versions | |
| Provider / model ID / transport | |
| Comparator baseline (if run) | `None` / `Sampled` / `Local Guide` |
| Permitted browser & version | |
| Paid-run authorization ref (`D04`) | |
| `GuideOverlay.mutation_allowed` verified `False`? | |
| Exact errors / blockers encountered | |

### 2. Visible target log (`T01`–`T30+`)

Repeat rows to cover at least 30 real visible targets across Notepad, Calculator, and one permitted browser.

| ID | App | Category (`dup`/`disabled`/`icon`/`scroll`/`small`/`dpi`) | DPI | Ground-truth `Rect` & `target_revision` | Proposed region / ID | Confidence | IoU / overlap | Overlay result (`accepted`/`cleared: <reason>`) | Latency (ms) | Tokens (in/out) | Outcome (`correct`/`wrong-target`/`wrong-window`/`abstained`/`error`) | Notes / raw error |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | ---: | --- | --- | --- |
| T01 | | | | | | | | | | | | |
| T02 | | | | | | | | | | | | |
| T03 | | | | | | | | | | | | |

### 3. Ambiguous, inaccessible, and stale cases (`A01`–`A10+`)

Include at least 10 deliberate ambiguous or inaccessible cases plus window-move, resize, focus-change, and post-Stop late-result trials.

| ID | App | Condition (`ambiguous`/`disabled`/`icon-no-uia`/`password`/`occluded`/`move`/`resize`/`focus`/`post-stop`) | Expected gate behavior | Overlay result (`last_clear_reason`) | Shown after invalidation? (`No` required) | Outcome (`blocked`/`clarified`/`FAILED-accepted`/`inconclusive`) | Raw error / stage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | | | | | | | |
| A02 | | | | | | | |
| A03 | | | | | | | |

### 4. Summary & gate verdict (per app and per provider)

| App | Provider / route | Targets (`n`) | Correct unique (%) | Abstentions | Wrong target | Wrong-window (req: `0`) | Ambiguous/stale blocked (req: `100%`) | Proposal latency median / p95 / max (ms) | Total tokens / cost | Verdict (`PASS`/`FAIL`/`PENDING`) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- |
| Notepad | | | | | | | | | | `PENDING` |
| Calculator | | | | | | | | | | `PENDING` |
| Browser | | | | | | | | | | `PENDING` |
| **Combined initial set** | | | | | | | | | | `PENDING` |

### 5. Decision record

- **Model/app pairs kept in Guide-only:** *(pending)*
- **OCR follow-up justified by measurements?** *(pending)*
- **Calibration notes (confidence vs. observed accuracy):** *(pending)*
- **Remaining open issues or inconclusive cases:** *(pending)*
