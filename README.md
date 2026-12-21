# Windows Agent · read-only screen preview

The current development scope is P01–P02. The new Windows entry point starts idle. **Choose source** opens the Windows picker for one window or one display. The application has no microphone, inference, remote sharing, recording or input-control path in this mode. A display can contain unrelated private information. Prefer a single nonsensitive window.

This is development source. The native build, actual preview and performance still require verification on Windows. **Live AI monitoring is unavailable.** A moving local preview does not demonstrate that an AI model understands changes during work.

## Build and launch

Use Windows 11 x64 or the separate Windows 10 22H2 x64 compatibility target. Install 64-bit CPython 3.11 with the Python launcher, Visual Studio 2022 Build Tools with Desktop development with C++, MSVC v143, Windows SDK 10.0.19041 or later including C++/WinRT, and CMake 3.24 or newer. Run from the repository root in Developer PowerShell for VS 2022. Stop at the first failed command.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cmake -S native/capture_host -B build/capture -G "Visual Studio 17 2022" -A x64
cmake --build build/capture --config Release --target capture_host
.\.venv\Scripts\python.exe main.py
```

The launcher expects `build\capture\capture_host.exe`. An idle window alone does not prove capture works. Only start observation with an explicitly chosen source. **Stop** ends the source session. **Change source** ends it first and opens a new picker. A failed connection requires a new selection. No account or API key is needed.

- [Build details, runtime inventory, evidence, troubleshooting and manual X1/G06 checks](docs/P01_P02.md)
- [Current development status](DEVELOPMENT_PROGRESS.md)
- [Implementation checklist](IMPLEMENTATION_CHECKLIST.md)
- [Architecture and planning index](docs/planning/00_RESEARCH_INDEX.md)

## Legacy boundary

The former Qt entry point is preserved in `legacy_desktop.py` with automatic mic activation removed. It and the older engines, tests and dependency list are excluded from this runtime. Legacy scripts can affect the desktop. Do not run them to validate the preview. Do not distribute the working tree, settings, credentials, diagnostic reports or databases. Follow the source inventory in the guide.

## Repository structure

| Path | Description |
| --- | --- |
| `main.py`, `desktop_ui/` | Active P01–P02 read-only PySide6 preview entry point (`__init__.py`, `preview.py`, `watchdog.py`). |
| `runtime/` | Session lifecycle, IPC channel, metrics, and local defaults (`__init__.py`, `ipc.py`, `lifecycle.py`, `metrics.py`, `session.py`, `settings.py`). |
| `perception/` | Bounded in-memory frame slots and privacy helpers (`__init__.py`, `frames.py`, `privacy.py`). |
| `providers/` | Offline typed provider capability catalog (`__init__.py`, `base.py`, `catalog.py`). |
| `native/` | C++/WinRT WGC and D3D11 capture helper (`capture_host/CMakeLists.txt`, `main.cpp`, `frames.cpp`, `frames.hpp`, `common/channel.hpp`). |
| `README.md`, `docs/` | Project overview (`README.md`), operator guide ([docs/P01_P02.md](docs/P01_P02.md)), and 23 planning documents under `docs/planning/` indexed in [00_RESEARCH_INDEX.md](docs/planning/00_RESEARCH_INDEX.md). |
| `tools/` | Legacy Windows/browser/file/system adapters (`__init__.py`, `app_lifecycle.py`, `file_search.py`, `system_tools.py`, `vision_fallback.py`, `web_playwright.py`, `windows_ui.py`). |
| `.agents/`, `AGENTS.md` | Agent behavioral, manual-testing, architecture, and commit-message rules (including `.agents/rules/anti_hallucination_and_testing_rules.md`). |
| Legacy app modules | Quarantined prior runtime and helpers: `legacy_desktop.py`, `agent_engine.py`, `computer_use_agent.py`, `config.py`, `guardrails.py`, `instagram_controller.py`, `memory.py`, `platform_tools.py`, `tool_registry.py`, `voice_engine.py`. |
| Root planning & reports | `ARCHITECTURE_DECISIONS.md`, `COMPLETION_REPORT.md`, `DEVELOPMENT_PROGRESS.md`, `IMPLEMENTATION_CHECKLIST.md`, `PROJECT_CONTEXT.md`, `PROJECT_STATUS.md`, `QUICK_START.md`, `SKYDIVE_ARCHITECTURE_ANALYSIS.md`, `TECH_DECISIONS.md`, `UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md`, `WINDOWS_AGENT_IMPLEMENTATION_PLAN.md`, `implementation_plan.md`, `implementation_plan_external.md`, `personal-ai-assistant-final-plan.md`, `personal-ai-assistant-final-plan (2).md`. |
| Legacy tests & scripts | `run_final_real_world_acceptance.py`, `run_live_manual_tests.py`, `test_40_categories.py`, `test_40_categories_report.json` (excluded from Git archives), `test_assistant.py`, `test_computer_use_agent.py`, `test_end_to_end.py`, `test_instagram_controller.py`, `test_integration.py`, `test_realigned_architecture.py`, `test_universal_computer_use_agent.py`, `test_universal_enhancements.py`. |
| Config & Git metadata | `.gitignore`, `.gitattributes`, `requirements.txt` (P01–P02 preview deps), `requirements-legacy.txt` (legacy deps). |

### Local-only files excluded from Git

- `settings.json` — contains local provider credentials/API keys (never commit).
- `assistant.db` (and `*.db`, `*.sqlite*`) — runtime SQLite audit logs and local history.
- `__pycache__/`, `tools/__pycache__/`, `*.pyc` — auto-generated Python bytecode caches.
- `.git/` — local Git object database (excluded from GitHub Download ZIP archives).
