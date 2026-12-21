"""Pytest configuration ensuring the repository root and legacy package are importable."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
LEGACY_DIR = ROOT_DIR / "legacy"

for path in (str(LEGACY_DIR), str(ROOT_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)
