# Phase 1 (P01) — Baseline and isolation

[Phase issue #14](https://github.com/Karanultra/Personal_AI_Assistant/issues/14) · [Master plan](../MASTER_PLAN.md#p01) · [Windows build and manual checks](../P01_P02.md)

## What we are building first

Start with the existing Windows preview. We want a clean copy of the project that
can open offline, stay idle until the user chooses a source, and recover if the
user presses Stop or an operation times out. We also need a short provider
capability record so the later live-video work starts with a specific candidate
and a clear list of unknowns.

P01 has four tasks. The original estimate was **17 engineering hours** across
the four issues. Review the existing source first and estimate remaining work
after the checks below. Capture quality, actual model awareness and desktop
input have separate milestones and acceptance tests.

## Phase 1 progress on 25 December 2026

| Issue | Owner | Starts after | Evidence and next step |
| --- | --- | --- | --- |
| [#29 — Inventory runtime paths](https://github.com/Karanultra/Personal_AI_Assistant/issues/29) | Karanultra | Phase kickoff | [Accepted](https://github.com/Karanultra/Personal_AI_Assistant/issues/29#issuecomment-8029635144) after #168. All 24 required paths and 23 exclusion checks passed. |
| [#30 — Isolate startup](https://github.com/Karanultra/Personal_AI_Assistant/issues/30) | AHMWX | #29 | [Accepted](https://github.com/Karanultra/Personal_AI_Assistant/issues/30#issuecomment-8058147334) after the owner confirmed online and offline launch and exit. |
| [#31 — Bound GUI recovery](https://github.com/Karanultra/Personal_AI_Assistant/issues/31) | AHMWX | #30 | [Windows results](https://github.com/Karanultra/Personal_AI_Assistant/issues/31#issuecomment-8058792142) recorded. [PR #175](https://github.com/Karanultra/Personal_AI_Assistant/pull/175) awaits review. |
| [#32 — Verify live capabilities](https://github.com/Karanultra/Personal_AI_Assistant/issues/32) | Karanultra | #29 | [Preliminary review accepted](https://github.com/Karanultra/Personal_AI_Assistant/issues/32#issuecomment-8059034214) after [PR #169](https://github.com/Karanultra/Personal_AI_Assistant/pull/169). Live qualification remains blocked. |

## P01.1 — #29 Inventory runtime paths

**Goal.** A clean checkout includes every file the preview needs, declares its
dependencies and keeps private files out of the distribution.

- [x] Audit a clean Git archive of `main` at `d19f46d`. All 24 required preview
  paths were present. Every absolute import checked mapped to the standard
  library, project source or a declared dependency. The archive had no paths
  matching the private-file and recording patterns checked, and the historical
  test report was excluded.
- [x] Check the exclusion rules against 23 representative paths, including
  common audio and video formats, backup settings, environment files, local
  databases, and files under `captures/` and `recordings/`. Fix the missing
  ignore and archive rules. The checks use path names only.
- [x] Check the [source allowlist](../P01_P02.md#source-distribution-boundary),
  dependency mapping and exclusions. The repeat audit on `901ed9c` passed
  after the exclusion fixes. The #29 record identifies merge `a36ec24`.

**Files.** Karanultra handles `requirements.txt`, `.gitignore`,
`.gitattributes`, and the inventory section of `docs/P01_P02.md` if changes
are needed. Coordinate any README edit with AHMWX.

## P01.2 — #30 Isolate startup

**Goal.** The preview opens and closes offline without starting a capture
helper, microphone, cloud session or legacy automation on launch.

- [x] Check the path from `main.py` to `runtime/session.py`. The startup guard
  passed on the preview sources at `2e85867`. The app starts idle and waits
  for the user to select **Choose source**.
- [x] Launch and close online and offline. The owner confirmed the offline
  run with networking and microphone access disabled throughout. The window
  opened in Idle with a blank preview, no visible prompts and a clean exit.
- [x] Record the [process, network and database observations](https://github.com/Karanultra/Personal_AI_Assistant/issues/30#issuecomment-8030061118).
  These came from a separate connected run on `901ed9c`. The offline run had
  no separate OS trace.

**Files.** AHMWX handles `main.py` and preview UI files if needed. Karanultra
owns `runtime/session.py`. Agree on the startup interface before editing it.

## P01.2 — #31 Bound GUI recovery

**Goal.** The user stays in control during an automated operation, even when a
reply is delayed or a session is closing.

- [x] Exercise the [picker and recovery paths](../P01_P02.md#manual-x1-and-privacy-checks).
  On `9acd201`, Qt activated Stop after 21 seconds of selection. The app enabled
  **Choose source** in 47 ms and 72 ms, within the 15-second limit. Both activations
  occurred with the preview minimized.
- [x] Retry explicitly, close during selection and verify helper exits.
  In a separate timeout trial, the preview cleared after the two-minute
  picker wait and cleanup was confirmed 246 ms after controls returned.
- [ ] Review #175. Click **Stop** with the picker open. Retry and click
  **Cancel** in Windows. A delayed reply was not observed. If one arrives,
  verify it cannot restart a session or restore old content. Record gaps on #31.

**Files.** AHMWX handles `desktop_ui/watchdog.py` and UI wiring. Karanultra owns
`runtime/lifecycle.py` and shared process cleanup. If both need changes, land
the runtime change first, then update the UI branch from it.

## P01.3 — #32 Verify live capabilities

**Goal.** Record which provider interface to evaluate first and what still
needs proof.

- [x] Compare the [catalog](../../providers/catalog.py) with the
  [P01 provider notes](../P01_P02.md#p01-t04-provider-review) and
  [Google's Live Interactions guide](https://aistudio.google.com/docs/live-api/live-interactions).
  The first candidate is `gemini-live-1` with a native RTP video track via
  `POST /v1beta/interactions/{id}:webrtc`. The `interaction.connected` event
  confirms session attachment. Per-frame processing remains unknown.
- [x] Record [all six capabilities](https://github.com/Karanultra/Personal_AI_Assistant/issues/32#issuecomment-8029667691).
  C2 has documentation for video input. C1 local capture, C3 awareness during
  work, C4 voice and text corrections, C5 fresh action evidence and C6 local
  Stop still need demonstrations in the combined system.
- [x] Keep the [24 December project check](https://github.com/Karanultra/Personal_AI_Assistant/issues/32#issuecomment-8030949716)
  separate from runtime access. The reviewed project showed a nonzero quota
  and the owner confirmed a listed region. The shared catalog cannot verify
  an individual account. A successful WebRTC session remains untested.
- [x] Recheck the merged code on `2dcd491` with Python 3.12.10. All
  [six catalog tests](https://github.com/Karanultra/Personal_AI_Assistant/issues/32#issuecomment-8058975946)
  passed. All eight routes remain unqualified. Unknown routes
  and JPEG input over either WebRTC or WebSocket cannot qualify.
- [x] Issue #32 closed on 25 December after the owner accepted the preliminary review.
  Under [D01](https://github.com/Karanultra/Personal_AI_Assistant/issues/119#issuecomment-8030249783), P04/P08 must separately
  prove that new screen information changes work already in progress.
  G01–G07 remain pending. Paid testing requires prior budget approval.

Repeat the offline checks from the project root without credentials.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests/core -p test_provider_catalog.py -v
.\.venv\Scripts\python.exe -B -m providers.catalog --route gemini-rtc
```

**Files.** Karanultra handles the provider catalog, capability records and
provider documentation. AHMWX reviews the record, with no provider code
reservation needed during the startup and recovery tasks.

## How two people work without conflicts

1. Each person starts from updated `main` in a separate branch or clone. Use
   one active coding issue per person and put the issue ID in the branch name
   and PR. Use the existing hooks and review rules.
2. Before editing, list the files you expect to change on the issue. The other
   teammate checks that list against their own branch. #30 and #31 share startup
   and control code, so AHMWX handles them in order. #32 can run in parallel
   because it primarily touches the provider catalog and notes.
3. Karanultra owns shared runtime, dependencies and build files. AHMWX owns
   the window, button behavior and watchdog UI. If one issue spans both areas,
   agree on the interface first. The teammate who owns the runtime change
   merges it before the other teammate updates the UI against it.
4. AHMWX prepares the UI checks and owns any UI fixes. The project owner runs
   the live Windows checks and records the observations. Use one test operator
   per desktop. Codex can inspect source and run scoped non-GUI checks.
5. Each person reviews the other person's change. Karanultra records phase
   acceptance. See the [two-person ownership map](TWO_PERSON_WORKFLOW.md) for
   the complete file split.

## Evidence to put on each issue

- Commit or PR and the exact scope checked.
- Machine and Windows build for interactive checks, plus who ran them.
- Result for each acceptance step. Use **passed**, **failed** or **pending**.
- Exact error and the step where it occurred if a check failed.
- Remaining blocker and its owner. Keep credentials and private screenshots out
  of the issue.

**Phase review.** Three of four Phase 1 issues are closed. AHMWX reviews
#175. Karanultra records the remaining evidence on #31 and decides phase
acceptance on #14. Starting another phase requires separate confirmation.
