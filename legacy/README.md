# Legacy Modules (Quarantined)

This folder holds the **previous desktop assistant runtime and helpers**, separated from the active P01–P02 read-only screen preview (`main.py`, `desktop_ui/`, `runtime/`, `perception/`, `providers/`, `native/`).

- Do **not** import these modules into the P01–P02 preview runtime.
- Dependencies for these files are isolated in [requirements-legacy.txt](../requirements-legacy.txt).
- Legacy OS/browser/file adapters currently remain in [tools/](../tools/) so existing `from tools import ...` imports continue to resolve cleanly when running legacy tests via `tests/conftest.py`.
- Legacy code can interact with the desktop; do not run it to validate the P01–P02 preview.
