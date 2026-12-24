# Reusable Agent Check: PR Pre-Flight Verification

Run these non-GUI checks before committing or opening a pull request. Never execute live GUI/desktop automation autonomously (see `AGENTS.md` Section 2).

## Steps

1. Confirm you are on a dedicated branch created from latest `origin/main` (not `main`).
2. Confirm Git hooks are active:
   ```powershell
   git config --get core.hooksPath
   ```
   Expected: `.githooks` (otherwise run `.\scripts\install_hooks.ps1`).
3. Verify Python syntax across all `.py` files:
   ```powershell
   python -c "import os, py_compile; [py_compile.compile(os.path.join(dp, f), doraise=True) for dp, dn, fn in os.walk('.') if not dn.__setitem__(slice(None), [d for d in dn if d not in {'.git','__pycache__','.pytest_cache','.venv'}]) for f in fn if f.endswith('.py')]"
   ```
4. Run non-GUI automated checks:
   ```powershell
   python scripts/check_links.py
   $env:UNSEEN_TASK_SEED="42"
   python -m pytest tests/unseen/test_unseen_tasks.py -v
   ```
   Also run `python -m pytest tests/core -v` once `tests/core/` is populated.
5. Check `git status --short` and `git diff --cached --name-only` to confirm zero secrets, `settings.json`, `.env`, `*.db`, or build outputs are staged.
6. Validate commit subject and PR title (10–50 characters, generalized, lowercase summary, no trailing period):
   ```powershell
   python scripts/check_commit_msg.py --message "<type>(<scope>): <summary>"
   ```
