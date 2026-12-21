# Changelog

Notable changes to **Personal AI Assistant (Windows Agent)**, grounded in the repository's Git history.

## [Unreleased] — `chore/sdlc-repo-and-p01-p02`

### Added
- `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE.md` (proposed Apache-2.0 notice), `CODE_OF_CONDUCT.md`, `SUPPORT.md`, and `CHANGELOG.md`.
- Folder guides: `docs/README.md`, `tests/README.md`, `scripts/README.md`, and `legacy/README.md`.
- Versioned Git hooks in `.githooks/` (`commit-msg` enforcing <=50-character generalized commit subjects, `pre-commit` blocking secrets/runtime files and checking Python syntax) plus `scripts/install_hooks.ps1`.
- `.github/pull_request_template.md` and `AGENTS.md` Section 6 (SDLC, commit format, and Git hook rules).
- Randomized unseen-task test suite in `tests/unseen/` (`task_generators.py`, `test_unseen_tasks.py`) and user-run manual script `scripts/run_random_live_tasks.py`.
- `tests/conftest.py` so `pytest` resolves root and `legacy/` imports cleanly.

### Changed
- Simplified `README.md` with a clear Quick Start, folder map, and documentation index.
- Reorganized root directory down to essential root files:
  - Moved quarantined legacy Python modules to `legacy/`.
  - Moved planning documents to `docs/planning/` and updated relative links.
  - Moved historical reports and superseded plans to `docs/archive/`.
  - Moved existing tests and reports to `tests/unit/`, `tests/integration/`, and `tests/reports/`.
  - Moved manual runner scripts to `scripts/`.

---

## Git History (`main`)

### `5b65fac` — P01–P02 read-only preview baseline
- Added isolated P01–P02 read-only screen preview (`main.py`, `desktop_ui/`, `runtime/`, `perception/`, `providers/`, `native/`).
- Moved previous Qt entry point to `legacy_desktop.py` and separated `requirements.txt` vs `requirements-legacy.txt`.
- Added `docs/P01_P02.md`, `.gitattributes`, expanded `.gitignore`, and updated planning/traceability docs.

### `87a2295` — Planning docs, tools, memory, and tests
- Added `docs/planning/` suite, `tools/` modules, `memory.py`, `guardrails.py`, `tool_registry.py`, and test scripts; sanitized API key placeholders.

### `f29d199` — Security and engine cleanup
- Removed exposed API key, unified execution engine, and removed hardcoded WhatsApp-specific functions.

### `40d89ed` — Initial commit
- Initial Universal Agentic Personal AI Assistant source commit.
