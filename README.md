<div align="center">

<img src="docs/assets/app-icon.svg" alt="Personal AI Assistant icon" width="72" height="72" />

<h1>Personal AI Assistant</h1>

<p>A Windows desktop AI agent built for live screen awareness, strict local safety gates, and verified actions.</p>

<p>
  <a href="https://github.com/Karanultra/Personal_AI_Assistant/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Karanultra/Personal_AI_Assistant/ci.yml?branch=main&amp;style=flat-square&amp;logo=githubactions&amp;logoColor=white&amp;label=CI" alt="CI status" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11%20x64-0078D6?style=flat-square" alt="Windows 10/11 x64" />
  <img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20x64-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python 3.11 or 3.12 x64" />
  <img src="https://img.shields.io/badge/C%2B%2B-20%20%2F%20WinRT-00599C?style=flat-square&amp;logo=cplusplus&amp;logoColor=white" alt="C++20 / WinRT" />
  <img src="https://img.shields.io/badge/UI-PySide6%20%2F%20Qt-41CD52?style=flat-square&amp;logo=qt&amp;logoColor=white" alt="PySide6 / Qt" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&amp;logo=pydantic&amp;logoColor=white" alt="Pydantic v2" />
  <img src="https://img.shields.io/badge/CMake-3.24%2B-064F8C?style=flat-square&amp;logo=cmake&amp;logoColor=white" alt="CMake 3.24+" />
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/License-Proposed%20Apache--2.0-D22128?style=flat-square" alt="Proposed Apache-2.0 License" /></a>
</p>

<p>
  <a href="#quick-start">Quick Start</a> ·
  <a href="#tech-stack">Tech Stack</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="docs/MASTER_PLAN.md">Master Plan</a> ·
  <a href="docs/DOCUMENTATION_GUIDE.md">Docs</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

</div>

---

> **Current status:** Active early development (P01-P02 baseline closed; P03-P06 foundations in progress on `main`). The active desktop entry point (`main.py`) is a **read-only local screen preview**. **Live AI monitoring is currently unavailable**, desktop input remains disabled (`DisabledInputPort`), and no public release has been published yet.

---

## Why Personal AI Assistant?

- **Local control first:** Models only propose. Deterministic local code validates target identity, permissions, freshness, and revocation before anything can run.
- **No blind "done" claims:** Actions are verified against fresh post-delivery app state rather than assuming an input event or transport acknowledgement succeeded.
- **Privacy by default:** Starts idle with zero capture, microphone, or network activity until you explicitly choose a source. Captured frames stay in bounded in-memory slots (no screenshot files written in normal operation).
- **Clear separation:** Active runtime modules are isolated from quarantined older prototypes in `legacy/` and `tools/`.
- **Honest status labels:** Preview, sampled, and unavailable live-AI capabilities are always labelled explicitly.

---

## Preview / Screenshots

No redacted public screenshot is committed yet (private desktop captures stay out of Git per [SECURITY.md](SECURITY.md)).

The current `main.py` window provides:
- A live **local read-only preview** of one user-selected window or display
- Explicit **Choose source**, **Change source**, **Stop**, and **Slow preview** (5 FPS paint cap) controls
- 18 real-time counters (capture/preview FPS, resolution, frame/generation, frame age, p95 first-paint latency, drops, skips, slot occupancy, and memory working sets)
- Distinct honest states: `Idle`, `Selecting`, `Observing` (waiting for first frame vs. capture active), `Stopping`, and `Error`

---

## Architecture Snapshot

Active modules on `main` (zero desktop input authority enabled):

| Package | Key Modules | Current Role |
| --- | --- | --- |
| `native/capture_host/` | `capture_host.exe` (C++20 / WGC / D3D11) | Windowless screen capture into a fixed 3-slot shared-memory ring |
| `desktop_ui/` | `preview.py`, `watchdog.py`, `overlay.py`, `approval.py` | Non-blocking Qt preview, click-through Guide overlay, and Decline-default review dialog |
| `automation/` | `models.py`, `uia.py`, `events.py`, `worker.py`, `held.py` | Isolated read-only UI Automation worker, WinEvent invalidation, and agent-owned held-input tracker |
| `runtime/` | `contracts.py`, `windows.py`, `policy.py`, `grants.py`, `interrupt.py`, `dispatch.py`, `evidence.py`, `verify.py`, `selection.py` | Strict v2 contracts, window identity index, fail-closed policy, single-use grants, emergency Stop gate, single-flight dispatcher, and post-delivery verification |
| `storage/` | `secrets.py`, `pending.py` | Per-user Windows DPAPI credential vault and pending-effect quarantine ledger |
| `providers/` | `base.py`, `catalog.py`, `gemini.py`, `gemini_live.py`, `live_transport.py` | Provider contracts and opt-in `#46` live WebRTC trial prototype |

---

## Tech Stack

| Layer | Technology | Badge | Role |
| --- | --- | --- | --- |
| App Runtime | Python 3.11 / 3.12 x64 | ![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat-square&logo=python&logoColor=white) | Active coordinator, preview shell, UIA worker, and tests (CI uses 3.11) |
| Desktop UI | PySide6 Essentials | ![PySide6](https://img.shields.io/badge/PySide6-Essentials-41CD52?style=flat-square&logo=qt&logoColor=white) | Non-blocking Qt preview window, overlay, review dialog, and watchdog |
| Native Capture | C++20 / C++/WinRT (WGC & D3D11) | ![C++20](https://img.shields.io/badge/C%2B%2B-20%20%2F%20WinRT-00599C?style=flat-square&logo=cplusplus&logoColor=white) | Windowless `capture_host.exe` publishing bounded frames |
| Native Build | CMake 3.24+ & MSVC v143 | ![CMake](https://img.shields.io/badge/CMake-3.24%2B-064F8C?style=flat-square&logo=cmake&logoColor=white) | Builds x64 Release `capture_host.exe` (Windows SDK 10.0.19041+) |
| IPC & System | `pywin32`, `psutil` | ![Win32](https://img.shields.io/badge/Win32-IPC%20%26%20DPAPI-0078D6?style=flat-square) | Restricted named pipes, shared memory, DPAPI storage, process stats |
| Screen Semantics | `comtypes` (UI Automation) | ![UIA](https://img.shields.io/badge/UI%20Automation-comtypes-5C2D91?style=flat-square) | Isolated read-only control inspection and WinEvent invalidation |
| Data Contracts | Pydantic v2 | ![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white) | Strict, immutable validation of model proposals and verdicts |
| Live Trial *(opt-in)* | `aiortc`, `aiohttp` | ![WebRTC](https://img.shields.io/badge/aiortc-opt--in%20trial-2F855A?style=flat-square) | Separate opt-in `#46` trial deps (`scripts/requirements-live.txt`) |
| Testing & Lint | `pytest`, `ruff`, `mypy` | ![pytest](https://img.shields.io/badge/pytest-core%20%26%20unseen-0A9EDC?style=flat-square&logo=pytest&logoColor=white) ![Ruff](https://img.shields.io/badge/Ruff-lint-D7FF64?style=flat-square&logo=ruff&logoColor=black) | Non-GUI CI checks and dev tooling (`requirements-dev.txt`) |
| CI Automation | GitHub Actions | ![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-CI-2088FF?style=flat-square&logo=githubactions&logoColor=white) | Linux checks, commit lint, and `windows-2022` native build |

---

## Benchmarks

Only **real, measured** numbers from operator-run Windows verification ([issue `#37`](https://github.com/Karanultra/Personal_AI_Assistant/issues/37): Windows 11 x64 build `10.0.26300`, `1920 x 1080` at `125%`, `Moving clock` test window, Release helper from `7b63a54`, 25 Dec 2026):

| Metric | Measured Result | Scope |
| --- | ---: | --- |
| Sustained normal motion | **29.61 FPS** | 420.05 s within a 600.1 s run |
| First-paint latency (p95) | **30.4 ms** | Normal motion interval |
| Max completed motion gap | **129.7 ms** | 0 normal-motion gaps above 250 ms |
| Stop to Idle recovery | **99 ms** | Sustained run (143.1 ms in resize trial) |
| Reader lease balance | **97,605 / 97,605** | Acquired and released cleanly |
| Shared-memory ring | **113,246,464 bytes** | Fixed 3-slot mapping (108 MiB + 256 B) |
| Capture-only `G06` trace | **0 app image files** | 342,321 Process Monitor records across 35 process lifetimes |

> **Not yet measured:** Live AI model awareness latency, end-to-end task completion rate, multi-app accuracy, and any comparison against Skydive.

---

## Shortcuts & Usage

| Control | Behaviour |
| --- | --- |
| **Choose source** | Opens the Windows picker for a single window or display (prefer one non-sensitive window). Uses a separate 2-minute human selection wait budget. |
| **Change source** | Stops the current session cleanly, then opens a fresh picker. |
| **Stop** | Always enabled while a session exists; immediately clears the preview and ends capture. |
| **Slow preview** | Limits preview painting to about 5 FPS without slowing capture acquisition. |

Design-approved global shortcuts ([D09 `#126`](https://github.com/Karanultra/Personal_AI_Assistant/issues/126) · [docs/validation/SESSION_CONTROLS.md](docs/validation/SESSION_CONTROLS.md)) specify configurable `Ctrl+Shift+Space` (open) and `Ctrl+Alt+Q` (Stop), with double Escape as supplementary. Runtime registration and delivery are not yet wired into `main.py`.

---

## Quick Start

**Requirements:** Windows 11 x64 (or Windows 10 22H2 x64 target), 64-bit Python 3.11 or 3.12, Visual Studio 2022 Build Tools (Desktop development with C++, MSVC v143, Windows SDK `10.0.19041+` with C++/WinRT), and CMake `3.24+`.

Run from the repository root in **Developer PowerShell for VS 2022**:

```powershell
# 1. Create virtual environment and install runtime dependencies (use py -3.11 or py -3.12)
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Build the native WGC/D3D11 capture helper
cmake -S native/capture_host -B build/capture -G "Visual Studio 17 2022" -A x64
cmake --build build/capture --config Release --target capture_host

# 3. Launch the read-only local preview (no account or API key required)
.\.venv\Scripts\python.exe main.py
```

For development checks (`pytest`, `ruff`, `mypy`), install `requirements-dev.txt` into `.venv`. For troubleshooting, helper hash checks, and manual verification procedures, see [docs/P01_P02.md](docs/P01_P02.md).

---

## CI & Contributing

Automated checks run via GitHub Actions:
- **`Non-GUI Checks`** (`ubuntu-latest`): `py_compile`, unseen-task invariant tests, local Markdown link checks, and blocked-file hygiene
- **`Validate PR Title and Commits`** (on PRs): enforces generalized 10 to 50 character subjects (`<type>(<scope>): <summary>`); skips `dependabot[bot]`
- **`Windows Native Build and Core Tests`** (`windows-2022`): compiles `capture_host.exe` (Release x64, no GUI launch) and runs `tests/core`

Enable the matching local Git hooks once per clone:

```powershell
.\scripts\install_hooks.ps1
```

While `main` remains unprotected (pending [`#6`](https://github.com/Karanultra/Personal_AI_Assistant/issues/6)), small, self-contained, locally verified changes may be committed directly to `main` after `.githooks/` and local checks pass. Open a PR for large multi-file features, shared contracts, overlapping contributor files, or security and input-authority changes.

Coordinate work using [docs/implementation/TWO_PERSON_WORKFLOW.md](docs/implementation/TWO_PERSON_WORKFLOW.md), the [GitHub project board](https://github.com/users/Karanultra/projects/1), [main tracker `#10`](https://github.com/Karanultra/Personal_AI_Assistant/issues/10), and [phase milestones](https://github.com/Karanultra/Personal_AI_Assistant/milestones). See [CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) for branching, commit, and testing rules.

### Legacy Code Boundary

Older prototype modules live in [legacy/](legacy/README.md) (with `requirements-legacy.txt`) and `tools/`. They are **not** imported by `main.py` and should not be run to validate the active preview.

---

## Documentation & License

| Document | Purpose |
| --- | --- |
| [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) | Canonical architecture, roadmap, and full task/issue plan |
| [docs/DOCUMENTATION_GUIDE.md](docs/DOCUMENTATION_GUIDE.md) | Summary of every Markdown file and reading routes |
| [docs/P01_P02.md](docs/P01_P02.md) | Windows build guide, troubleshooting, and manual checks |
| [docs/validation/X2_VISUAL_GROUNDING.md](docs/validation/X2_VISUAL_GROUNDING.md) | User-run visual grounding protocol and blank evidence template (`#131`) |
| [docs/validation/SESSION_CONTROLS.md](docs/validation/SESSION_CONTROLS.md) | Approved D09 shortcut, focus, and Stop design defaults (`#126`) |
| [docs/implementation/LICENSING_AND_PROTECTION.md](docs/implementation/LICENSING_AND_PROTECTION.md) | Open licensing and `main` branch protection review (`#6`) |
| [docs/implementation/TWO_PERSON_WORKFLOW.md](docs/implementation/TWO_PERSON_WORKFLOW.md) | Live two-person ownership map and shared-file rules |
| [docs/implementation/ISSUES.md](docs/implementation/ISSUES.md) | Full specification of all backlog issues |
| [docs/implementation/GITHUB_STATUS.md](docs/implementation/GITHUB_STATUS.md) | Milestone and GitHub issue links |
| [CONTRIBUTING.md](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md) | Contributor SDLC, commit rules, and AI agent protocol |
| [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Security defaults, private reporting, and community standards |
| [SUPPORT.md](SUPPORT.md) · [CHANGELOG.md](CHANGELOG.md) | Help guide and repository history |
| [docs/README.md](docs/README.md) · [tests/README.md](tests/README.md) · [scripts/README.md](scripts/README.md) | Folder-level guides |

**License:** No formal `LICENSE` file has been adopted yet. **Apache License 2.0** is proposed pending confirmation by `@Karanultra` and contributors ([`#6`](https://github.com/Karanultra/Personal_AI_Assistant/issues/6)). See [LICENSE.md](LICENSE.md) for ownership status and third-party dependency notices (including PySide6/Qt LGPL).
