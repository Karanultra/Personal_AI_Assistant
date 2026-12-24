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

## The order we will follow

- [ ] **P01.1 — Check the clean project.** Karanultra reviews the inventory for
  #29, with AHMWX reviewing the evidence.
- [ ] **P01.2 — Check startup and recovery.** After #29 is accepted, AHMWX
  handles #30 and then #31. Karanultra reviews any shared runtime changes.
- [ ] **P01.3 — Check the provider candidate.** After #29, Karanultra can work
  on #32 while AHMWX works on #30 and #31. AHMWX reviews the provider record.
- [ ] **Phase review.** Karanultra reviews the evidence for each child issue and
  records what passed and what remains open in #14.

| Issue | Owner | Starts after | Current evidence |
| --- | --- | --- | --- |
| [#29 — Inventory runtime paths](https://github.com/Karanultra/Personal_AI_Assistant/issues/29) | Karanultra | Phase kickoff | Static audit run on `d19f46d`. Ready for review. |
| [#30 — Isolate startup](https://github.com/Karanultra/Personal_AI_Assistant/issues/30) | AHMWX | #29 | Source present. Offline startup and exit evidence pending. |
| [#31 — Bound GUI recovery](https://github.com/Karanultra/Personal_AI_Assistant/issues/31) | AHMWX | #30 | Source present. Stop, timeout and late-reply evidence pending. |
| [#32 — Verify live capabilities](https://github.com/Karanultra/Personal_AI_Assistant/issues/32) | Karanultra | #29 | Offline catalog present. Account and live eligibility pending. |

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
- [ ] Review the [source allowlist](../P01_P02.md#source-distribution-boundary)
  with AHMWX. Check `requirements.txt`, ignore rules and archive exclusions
  against the intended preview source and build files.
- [ ] If the review finds a missing file, package or exclusion, fix only that
  gap in the #29 branch and rerun the affected inventory check.
- [ ] Record the reviewed commit, file list, dependency mapping and exclusions
  on #29. Close the issue when the evidence meets the acceptance criteria.

**Files.** Karanultra handles `requirements.txt`, `.gitignore`,
`.gitattributes`, and the inventory section of `docs/P01_P02.md` if changes
are needed. Coordinate any README edit with AHMWX.

## P01.2 — #30 Isolate startup

**Goal.** The preview opens and closes offline without starting a capture
helper, microphone, cloud session or legacy automation on launch.

- [ ] Read the startup path in `main.py` and the handoff to `runtime/session.py`.
  Confirm where the idle window is created and where **Choose source** starts a
  session.
- [ ] Run the documented launch command on an approved Windows test machine
  using the project environment. Before opening the app, disconnect the test
  machine from the network and keep its microphone unavailable. Leave **Choose
  source** untouched.
- [ ] Confirm the window starts idle, opens no capture prompt, starts no
  `capture_host.exe`, and shows no sharing or microphone activation. Quit and
  check that the app exits cleanly. Inspect process and file activity for any
  legacy initialization or database writes. Record the evidence for each check.
- [ ] Fix a confirmed regression within #30, then repeat the offline start and
  exit check before closing the issue.

**Files.** AHMWX handles `main.py` and preview UI files if needed. Karanultra
owns `runtime/session.py`. Agree on the startup interface before editing it.

## P01.2 — #31 Bound GUI recovery

**Goal.** The user stays in control during an automated operation, even when a
reply is delayed or a session is closing.

- [ ] Read the watchdog, Stop and close paths. Identify a real supported
  operation that exercises the relevant deadline, using the
  [manual guide](../P01_P02.md#manual-x1-and-privacy-checks).
- [ ] Verify Stop remains reachable. Cancel or stop the operation, then try
  starting again. Record whether controls recover within the 15-second
  automated-operation watchdog. Human time in the Windows picker may have a
  separate timeout as long as Stop remains available.
- [ ] Close the window during pending work and verify session cleanup. If a
  late response arrives, verify that it cannot restart the session or restore
  old content. If a check could not be exercised, record it as pending.
- [ ] Fix a confirmed watchdog or cleanup defect in the appropriate file and
  rerun the affected check. Close #31 after recording the result.

**Files.** AHMWX handles `desktop_ui/watchdog.py` and UI wiring. Karanultra owns
`runtime/lifecycle.py` and shared process cleanup. If both need changes, land
the runtime change first, then update the UI branch from it.

## P01.3 — #32 Verify live capabilities

**Goal.** Record which provider interface to evaluate first and what still
needs proof.

- [ ] Review the offline catalog in `providers/catalog.py` and the
  [P01 provider notes](../P01_P02.md#p01-t04-provider-review). Record the exact
  Gemini Live 1 model and native WebRTC route chosen for first evaluation.
- [ ] Record evidence and unknowns for the six live requirements. Cover local
  capture, ongoing model input, model awareness of changes during work, voice
  and text correction, current evidence before action, and independent Stop.
  Note whether the provider exposes a transport receipt and which behaviors
  require a real test.
- [ ] Record any confirmed account or regional access separately. Keep account
  access unknown if it cannot be confirmed. Paid testing requires prior budget
  approval. Use the existing [D01 decision](https://github.com/Karanultra/Personal_AI_Assistant/issues/119)
  if the preliminary audit and later native-stream qualification need separate
  checkpoints.
- [ ] Record the review on #32. Keep the issue open while its acceptance
  evidence is missing. The later native-stream probe is where we check whether
  a screen change actually updates pending work.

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

**Start here.** Review the #29 audit first. Once #29 is accepted, AHMWX prepares
the offline startup check for #30, then the cancellation checks for #31.
Karanultra runs the manual checks and can review the provider documentation for
#32 while AHMWX prepares them.
