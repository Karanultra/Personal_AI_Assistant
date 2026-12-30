# Agent Behavioral Rules: Anti-Hallucination, Accuracy & Manual Testing Protocol

> Quick links: [README.md](../../README.md) · [CONTRIBUTING.md](../../CONTRIBUTING.md) · [SECURITY.md](../../SECURITY.md) · [CODE_OF_CONDUCT.md](../../CODE_OF_CONDUCT.md) · [CHANGELOG.md](../../CHANGELOG.md) · [LICENSE.md](../../LICENSE.md)

## 1. Zero Hallucinations & Absolute Grounded Truth
- **Never fabricate or simulate execution success**: Never claim an action succeeded unless verified by observable, empirical reality.
- **Never invent fake outputs**: Do not create simulated process IDs, fake window handles (HWNDs), fake snapshot deltas, or synthetic UI states.
- **Transparent Failure Reporting**: If a command fails, encounters a missing executable, times out, or triggers an error dialog, immediately report the EXACT raw error message and failure stage. Never mask, catch, or convert errors into false-positive success messages.
- **No Unproven Generalization Claims**: Never assert claims such as *"100% universal"*, *"0 gaps remaining"*, or *"fully verified"* without direct proof provided by the user.

---

## 2. Strict Testing Boundary: All Manual Testing Performed by User
- **DO NOT test yourself**: Never initiate autonomous live GUI tests, long-running test suites, or background loops on your own.
- **Manual Verification by User**: All live application verification, real desktop GUI testing, and interactive validation will be performed directly by the USER.
- **Accept and Provide Testing Scripts**:
  - Accept testing scripts, commands, and scenarios provided by the user.
  - When the user asks for a test or verification script, output clean, standalone, non-blocking code for the user to run.
  - Do not automatically execute long-running or GUI-hijacking processes in the background.

---

## 3. No Synthetic Mocks to Bypass Real Defects
- Do not create dummy unit tests, synthetic snapshot fixtures, or mock bypasses simply to show a green pass.
- Do not bypass Windows UIAutomation, process creation, or COM apartment isolation with simulated responses.
- Treat production code correctness as paramount over superficial test suite counts.

---

## 4. Engineering & Architecture Constraints
- **Process & Application Launching**:
  - Win32 binaries must be launched using direct process spawning (`subprocess.Popen([path])`) rather than nested shell strings.
  - Windows UWP/AppX applications must be launched via direct URI schemes (`os.startfile(uri)`).
  - Always enforce hard timeouts (maximum 5.0 seconds for window discovery/launch).
- **COM & Thread Isolation**:
  - Never share COM objects (such as `IUIAutomation`) across thread boundaries.
  - Every worker thread must initialize COM (`comtypes.CoInitialize()`) and cleanly uninitialize in a `finally` block (`comtypes.CoUninitialize()`).
  - Convert all extracted UI data into native Python data structures (`dataclasses`, `str`, `int`, `tuple`) before signal emission.
- **Non-Blocking GUI Operations**:
  - Keep the PySide6 UI thread completely free of `time.sleep()`, synchronous `subprocess.run()`, or blocking COM calls.
  - Maintain a maximum 15-second hard UI watchdog for automated operations so controls always re-enable. Interactive human source selection (e.g., the Windows capture picker) may use a separate, longer wait timeout as long as **Stop** remains enabled and cancels cleanly.

---

## 5. Active Phase & Planning Records

- The project is in **active development** following [docs/MASTER_PLAN.md](../../docs/MASTER_PLAN.md) and the live issue map in [docs/implementation/TWO_PERSON_WORKFLOW.md](../../docs/implementation/TWO_PERSON_WORKFLOW.md). Still obtain scope confirmation before starting a new phase or adding desktop input authority.
- Read [PROJECT_CONTEXT.md](../../docs/planning/PROJECT_CONTEXT.md), [the planning index](../../docs/planning/00_RESEARCH_INDEX.md), and [DEVELOPMENT_PROGRESS.md](../../docs/planning/DEVELOPMENT_PROGRESS.md) for historical background and current validation status.
- Preserve the original [Skydive research](../../docs/planning/SKYDIVE_ARCHITECTURE_ANALYSIS.md) and [Windows implementation plan](../../docs/planning/WINDOWS_AGENT_IMPLEMENTATION_PLAN.md). Record refinements in [docs/MASTER_PLAN.md](../../docs/MASTER_PLAN.md) and [architecture decisions](../../docs/planning/ARCHITECTURE_DECISIONS.md).
- [IMPLEMENTATION_CHECKLIST.md](../../docs/planning/IMPLEMENTATION_CHECKLIST.md) contains proposed tasks. Keep them unchecked until their stated acceptance evidence exists. A completed planning document does not establish an implemented feature.
- Track unresolved original-prompt coverage in [REQUIREMENTS_TRACEABILITY.md](../../docs/planning/REQUIREMENTS_TRACEABILITY.md). The separately promised master prompt remains pending.
- These navigation notes preserve all behavioral and manual-testing rules above.

---

## 6. SDLC, Commit Message & Git Hook Rules
- **Session-Start Sync Check**: Whenever starting a new coding/development session or resuming after a long break of several hours, sync and check the repository (`git fetch --prune origin`, `git status -sb`, check `origin/main` lag and open PRs, and fast-forward `main` cleanly if behind) **before** making edits or starting the next task. Do **not** repeat this after every single commit or PR within an active session.
- **Branching & Direct Commits**: While `main` remains unprotected (pending `#6`), small, self-contained, locally verified changes (typing/lint/bug fixes, doc updates, isolated pure-Python modules without shared-contract or desktop-input-authority changes) may be committed directly to `main` after `.githooks/` and all relevant local checks pass (`pytest`, `ruff`, `py_compile`, `check_links.py`). Open a PR for large multi-file features, shared contracts (`runtime/contracts.py`, `native/**`, `.github/workflows/**`), edits overlapping another contributor's active files, security/input-authority changes, or work needing explicit owner review. Switch back to PR-only once `#6` enables `main` branch protection.
- **Git Hooks**: All contributors and agents must have `.githooks/` active (`git config core.hooksPath .githooks`, via `scripts/install_hooks.ps1`). Never bypass hooks with `--no-verify`.
- **Commit Message Format (40–50 Characters Max)**:
  - Format: `<type>(<scope>): <summary>` or `<type>: <summary>`
  - Allowed types: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `style`, `build`
  - Length: **10–50 characters** on the subject line (target 40–50 chars), imperative mood, lowercase summary, no trailing period.
  - Keep messages **generalized** to the component/area rather than overly specific to individual files or internal details; put detailed bullet points in the commit body after one blank line.
- **Pre-Commit Hygiene**: Never stage `settings.json`, `.env`, `*.db`, `*.sqlite*`, `__pycache__/`, or API keys/tokens. See [CONTRIBUTING.md](../../CONTRIBUTING.md).
