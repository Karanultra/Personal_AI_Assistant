# Scripts

| Script | Purpose |
| --- | --- |
| `install_hooks.ps1` | Enables versioned Git hooks (`.githooks/commit-msg`, `.githooks/pre-commit`). Run once per clone. |
| `check_commit_msg.py` | Shared commit-subject and PR-title validator (<=50 chars, generalized format) used by both `.githooks/commit-msg` and CI. |
| `check_links.py` | Checks relative local Markdown links across key root and folder docs (used by CI). |
| `run_random_live_tasks.py` | Generates randomized unseen prompts with expected safety invariants for manual user verification. |
| `run_live_manual_tests.py` | Legacy manual desktop test script (do **not** use to validate P01–P02 preview). |
| `run_final_real_world_acceptance.py` | Legacy acceptance script (do **not** use to validate P01–P02 preview). |

## Examples

```powershell
# Install Git hooks
.\scripts\install_hooks.ps1

# Generate 10 random unseen prompts for manual testing
python scripts/run_random_live_tasks.py --count 10 --seed 42
```
