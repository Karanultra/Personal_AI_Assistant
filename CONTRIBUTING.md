# Contributing & Software Development Lifecycle (SDLC)

This guide defines how collaborators work together on `Personal_AI_Assistant` while keeping `main` clean, reviewable, and safe.

## 1. Repository Structure

- Active runtime entry point (`main.py`, `desktop_ui/`, `runtime/`, `perception/`, `providers/`, `native/`)
- `legacy/` — Quarantined legacy assistant modules (`legacy_desktop.py`, `agent_engine.py`, etc.)
- `docs/planning/` — Active architecture and implementation planning documents
- `docs/archive/` — Historical plans, status snapshots, and early reports
- `tests/unit/` — Component and unit tests
- `tests/integration/` — Multi-component and category tests
- `tests/unseen/` — Randomized, non-code-coupled unseen-task tests
- `scripts/` — Git hook setup and user-run live/manual verification scripts
- `.githooks/` — Versioned Git hooks (`commit-msg`, `pre-commit`)

## 2. Branching & PR Workflow

1. **Never push feature work directly to `main`.**
2. Create a focused branch from `main` using one of these prefixes:
   - `feat/<topic>`
   - `fix/<topic>`
   - `docs/<topic>`
   - `chore/<topic>`
   - `test/<topic>`
   - `refactor/<topic>`
3. Run non-GUI checks locally before committing (`pytest tests/unseen/test_unseen_tasks.py`, `python -m py_compile ...`).
4. Open a Pull Request using `.github/pull_request_template.md`.

## 3. Git Hooks Setup (Required Once Per Clone)

Run in PowerShell from the repository root:

```powershell
.\scripts\install_hooks.ps1
```

This enables `.githooks/commit-msg` and `.githooks/pre-commit`.

## 4. Commit Message Standard (Max 50 Characters)

Keep commit subjects **generalized**, **imperative**, and **40–50 characters maximum**:

- **Format**: `<type>(<scope>): <summary>` or `<type>: <summary>`
- **Allowed types**: `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `style`, `build`
- **Length**: Minimum 10 characters, **maximum 50 characters**
- **Style**: Lowercase summary, no trailing period, describes the area/change broadly rather than listing files or specific internals

Examples:
- `chore(repo): organize project directories`
- `docs(sdlc): add commit and branching rules`
- `test(unseen): add randomized task suite`
