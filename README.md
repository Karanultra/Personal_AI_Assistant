# Personal AI Assistant (Windows Agent)

A Windows 10/11 desktop assistant currently in its **P01–P02 read-only screen preview** stage.

You can select one window or display and view a live local preview inside the app. In this stage, there is **no microphone input, AI inference, remote sharing, screen recording, or mouse/keyboard control**.

> **Status:** Development source. Native compilation, live preview, and performance still need verification on Windows. **Live AI monitoring is unavailable.**

---

## Quick Start (Windows)

**Requirements:** Windows 11 x64 (or Windows 10 22H2 x64 target), Python 3.11 (64-bit), Visual Studio 2022 Build Tools (C++ / MSVC v143 / Windows SDK 10.0.19041+ with C++/WinRT), and CMake 3.24+.

Run these commands from the repository root in **Developer PowerShell for VS 2022**:

```powershell
# 1. Create and activate a virtual environment
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Build the native screen-capture helper
cmake -S native/capture_host -B build/capture -G "Visual Studio 17 2022" -A x64
cmake --build build/capture --config Release --target capture_host

# 3. Launch the read-only preview app
.\.venv\Scripts\python.exe main.py
```

### Using the preview
- **Choose source** — opens the Windows picker for a single window or display (prefer one non-sensitive window).
- **Stop** — ends the current capture session.
- **Change source** — stops the current session and lets you pick a new one.

No account or API key is needed for P01–P02. For troubleshooting and manual verification steps, see [docs/P01_P02.md](docs/P01_P02.md).

---

## Folder Map

```text
.
├── main.py                # Active P01–P02 read-only PySide6 entry point
├── desktop_ui/            # Preview UI window and watchdog
├── runtime/               # Session lifecycle, IPC, metrics, and defaults
├── perception/            # In-memory frame slots and privacy helpers
├── providers/             # Offline provider capability catalog
├── native/                # C++/WinRT WGC + D3D11 capture helper
├── docs/                  # Operator guide, planning specs, and archived docs
├── tests/                 # Unit, integration, and randomized unseen-task tests
├── scripts/               # Git hook installer and manual test runners
├── legacy/                # Quarantined older assistant code (not active)
├── tools/                 # Legacy OS/browser/file adapters (used by legacy/)
├── .githooks/             # Enforced commit-msg and pre-commit hooks
└── .github/               # Pull request template
```

---

## For Contributors

Set up the repository Git hooks once per clone:

```powershell
.\scripts\install_hooks.ps1
```

Key rules:
- Work on a branch (`feat/`, `fix/`, `docs/`, `chore/`, `test/`, `refactor/`), not directly on `main`.
- Keep commit subjects generalized and **50 characters max** (`<type>(<scope>): <summary>`).
- Never commit `settings.json`, `*.db`, `.env`, API keys, or `__pycache__/`.

---

## Key Documentation

The [models, stack and performance qualification specification](docs/implementation/MODELS_STACK_AND_PERFORMANCE.md) covers the Gemini-first native-video evaluation, proposed action model, API credentials, blocked paid testing, optimization and the evidence required for functionality, speed and accuracy.

The [two-person issue ownership and work sequence](docs/implementation/TWO_PERSON_WORKFLOW.md) assigns frontend and workflow work to AHMWX and the core Windows/backend work to the repository owner, with shared-file handoffs and technical labels.

The [full implementation issue plan](docs/implementation/README.md) connects all research to phases, teammate domains, owner decisions and GitHub issues. Use the [complete issue specifications](docs/implementation/ISSUES.md) and [live GitHub publication status](docs/implementation/GITHUB_STATUS.md) to find and claim work.

Open the [GitHub implementation board](https://github.com/users/Karanultra/projects/1), [main tracker](https://github.com/Karanultra/Personal_AI_Assistant/issues/10), or [phase milestones](https://github.com/Karanultra/Personal_AI_Assistant/milestones) to coordinate work with teammates.

Start with the [master implementation plan](docs/MASTER_PLAN.md) for the complete task list, existing GitHub issue links, dependencies, owners and acceptance status. Use the [documentation guide](docs/DOCUMENTATION_GUIDE.md) to find the underlying design and research.

| Document | Purpose |
| --- | --- |
| [docs/MASTER_PLAN.md](docs/MASTER_PLAN.md) | Five delivery stages, P01–P15, issue mapping, evidence and release criteria |
| [docs/P01_P02.md](docs/P01_P02.md) | Detailed P01–P02 build guide, troubleshooting, and manual checks |
| [docs/planning/00_RESEARCH_INDEX.md](docs/planning/00_RESEARCH_INDEX.md) | Index of architecture and planning specs |
| [docs/planning/DEVELOPMENT_PROGRESS.md](docs/planning/DEVELOPMENT_PROGRESS.md) | Current development and validation status |
| [docs/planning/IMPLEMENTATION_CHECKLIST.md](docs/planning/IMPLEMENTATION_CHECKLIST.md) | Task checklist and acceptance evidence |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Branching, commits, hooks, and PR workflow |
| [AGENTS.md](AGENTS.md) | Rules for AI coding agents and manual testing |
| [SECURITY.md](SECURITY.md) | Security defaults, scope, and vulnerability reporting |
| [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) | Collaboration expectations |
| [SUPPORT.md](SUPPORT.md) | Getting help and reporting issues |
| [CHANGELOG.md](CHANGELOG.md) | Summary of repository changes |
| [LICENSE.md](LICENSE.md) | Proposed licensing status and third-party notes |
| [docs/README.md](docs/README.md) | Guide to `docs/`, `planning/`, and `archive/` |
| [tests/README.md](tests/README.md) | Guide to unit, integration, and unseen-task tests |

---

## Legacy Code Boundary

Older assistant modules live in `legacy/` (with dependencies in `requirements-legacy.txt`) and `tools/`. They are **not** used by the P01–P02 preview app and should not be run to validate it. Some legacy scripts can interact with the desktop.
