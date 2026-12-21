# Tests Guide

`tests/conftest.py` automatically adds both the repository root and `legacy/` to `sys.path`, so `pytest` can import modules cleanly without editing legacy source files.

## Structure

- **`unit/`** — Legacy component and unit test scripts.
- **`integration/`** — Legacy multi-component and category tests.
- **`unseen/`** — Randomized, non-code-coupled unseen-task invariant tests (`task_generators.py`, `test_unseen_tasks.py`).
- **`reports/`** — Historical test report output files (JSON).

## Running Non-GUI Checks

```powershell
# Run randomized unseen-task invariant tests
python -m pytest tests/unseen/test_unseen_tasks.py -v

# Reproducible seed and custom task count
$env:UNSEEN_TASK_SEED="42"
$env:UNSEEN_TASK_COUNT="50"
python -m pytest tests/unseen/test_unseen_tasks.py -v
```

> **Note:** Per [AGENTS.md](../AGENTS.md) Section 2, live GUI and desktop automation tests are run **manually by the user**, not autonomously by coding agents.
