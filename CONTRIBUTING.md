# Contributing & Software Development Lifecycle (SDLC)

Thanks for contributing to **Personal AI Assistant (Windows Agent)**. This guide covers how collaborators keep `main` clean, reviewable, and safe.

## 1. Quick Setup

Clone the repository and enable the versioned Git hooks (required once per clone):

```powershell
.\scripts\install_hooks.ps1
```

This sets `git config core.hooksPath .githooks` and verifies Python is available for `.githooks/commit-msg` and `.githooks/pre-commit`.

## 2. Where Things Live

- **Active P01–P02 runtime**: `main.py`, `desktop_ui/`, `runtime/`, `perception/`, `providers/`, `native/`
- **Quarantined legacy code**: `legacy/` and `tools/` (do not mix into P01–P02 without explicit approval)
- **Docs**: `docs/P01_P02.md`, `docs/planning/`, `docs/archive/`
- **Tests**: `tests/unit/`, `tests/integration/`, `tests/unseen/`, `tests/reports/`
- **Scripts**: `scripts/` (hook installer + user-run manual verification scripts)

See [README.md](README.md) and folder READMEs ([docs/README.md](docs/README.md), [tests/README.md](tests/README.md), [scripts/README.md](scripts/README.md), [legacy/README.md](legacy/README.md)) for details.

## 3. Branching & Pull Request Workflow

1. **Do not push feature work directly to `main`.**
2. Branch from the latest `main` using one of these prefixes:
   - `feat/<topic>` — new capability
   - `fix/<topic>` — bug fix
   - `docs/<topic>` — documentation only
   - `chore/<topic>` — repo structure, tooling, maintenance
   - `test/<topic>` — tests and test harnesses
   - `refactor/<topic>` — code restructuring without behavior change
3. Keep pull requests focused and small.
4. Fill out [.github/pull_request_template.md](.github/pull_request_template.md).
5. Report exact raw errors and failing stages — never mask failures or fabricate test results (see [AGENTS.md](AGENTS.md)).

## 4. Commit Message Standard (Max 50 Characters)

Commit subjects must be **generalized**, **imperative**, and **10–50 characters maximum**:

- **Format**: `<type>(<scope>): <summary>` or `<type>: <summary>`
- **Allowed types**: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `style`, `build`
- **Rules**: lowercase summary, no trailing period, no file-list dumps in the subject line
- **Body**: after one blank line, add detailed bullet points explaining the changes

Examples:
- `chore(repo): organize project directories`
- `docs(sdlc): add commit and branching rules`
- `test(unseen): add randomized task suite`

Never bypass hooks with `--no-verify`.

## 5. Verification & Testing Rules

- **Non-GUI automated checks** (safe to run anytime):
  ```powershell
  python -m pytest tests/unseen/test_unseen_tasks.py -v
  python -m py_compile main.py
  ```
- **Live GUI / desktop testing**: Performed manually by the user on Windows per [AGENTS.md](AGENTS.md) Section 2. Do not claim a GUI feature, native build, or live capture test passed without real user-run evidence.
- **No synthetic bypasses**: Do not add mocks that bypass real Windows APIs, COM isolation, or defects just to turn tests green.

## 6. Hygiene Rules

Never stage or commit:
- `settings.json`, `.env`, or any API keys / tokens
- `*.db`, `*.sqlite*`, or runtime logs (`.logs/`, `*.log`)
- `__pycache__/`, `.pytest_cache/`, `*.pyc`, or native build outputs (`build/`)
- Captured screenshots or recordings (`*.png`, `*.jpg`, `*.mp4`, etc.)

See [SECURITY.md](SECURITY.md) for privacy and security requirements, and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for community expectations.
