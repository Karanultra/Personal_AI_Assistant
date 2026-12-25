# Scripts

| Script | Purpose |
| --- | --- |
| `install_hooks.ps1` | Enables versioned Git hooks (`.githooks/commit-msg`, `.githooks/pre-commit`). Run once per clone. |
| `check_commit_msg.py` | Shared commit-subject and PR-title validator (<=50 chars, generalized format) used by both `.githooks/commit-msg` and CI. |
| `check_links.py` | Checks relative local Markdown links across key root and folder docs (used by CI). |
| `check_picker_recovery.py` | User-run Windows preview timing check for [#31](https://github.com/Karanultra/Personal_AI_Assistant/issues/31). Prints control and cleanup observations on exit. |
| `run_random_live_tasks.py` | Generates randomized unseen prompts with expected safety invariants for manual user verification. |
| `run_live_manual_tests.py` | Legacy manual desktop test script (do **not** use to validate P01–P02 preview). |
| `run_final_real_world_acceptance.py` | Legacy acceptance script (do **not** use to validate P01–P02 preview). |

## Examples

### Time picker recovery on Windows

Use the [built helper and project environment](../docs/P01_P02.md). From the repository root in PowerShell, run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_picker_recovery.py
```

Keep the internet connected. Leave the source unselected throughout. This runs the real preview and Windows picker. The script observes the controls and never chooses a source or clicks a button.

1. Click **Choose source**. Wait over 20 seconds with the picker open. Confirm **Stop** is reachable and click it. If blocked, cancel in Windows and report what blocked you.
2. Check that the preview stays empty. Try **Choose source** again and cancel the picker in Windows. A successful retry matters even if the button looks enabled.
3. Open the picker again and close the preview with **X** while selection is pending. Check that the picker and helper exit. Read the report in PowerShell.
4. For the separate timeout trial, run the same command again and wait for the two-minute picker deadline. Record the displayed message, any unexpected restart or late activity, then retry explicitly and close.

The report measures time from Stop release to **Choose source** becoming enabled. Compare it with the 15-second recovery limit. The human wait is separate. Cleanup is the session controller's status at the time sampled. Independently verify helper exit in Task Manager. The last 120 observations print on exit, with no screenshots or files written by the script. Leave any unobserved cases pending.

### Other scripts

```powershell
# Install Git hooks
.\scripts\install_hooks.ps1

# Generate 10 random unseen prompts for manual testing
python scripts/run_random_live_tasks.py --count 10 --seed 42
```
