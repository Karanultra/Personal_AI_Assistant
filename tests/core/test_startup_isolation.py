"""Static AST guard enforcing P01-T02 startup isolation on active runtime modules."""

import ast
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
ACTIVE_DIRS = ("desktop_ui", "runtime", "perception", "providers")

FORBIDDEN_TOP_LEVEL_IMPORTS = frozenset({
    "legacy",
    "tools",
    "agent_engine",
    "computer_use_agent",
    "config",
    "guardrails",
    "instagram_controller",
    "legacy_desktop",
    "memory",
    "platform_tools",
    "tool_registry",
    "voice_engine",
    "pyautogui",
    "pywinauto",
    "playwright",
    "google",
    "openai",
    "speech_recognition",
    "pyaudio",
    "pyttsx3",
    "sqlite3",
    "sounddevice",
})


def _active_python_files() -> list[Path]:
    files = [ROOT_DIR / "main.py"]
    for dirname in ACTIVE_DIRS:
        pkg_dir = ROOT_DIR / dirname
        if pkg_dir.exists():
            files.extend(sorted(pkg_dir.glob("*.py")))
    return files


def test_active_runtime_has_no_legacy_device_cloud_or_db_imports():
    files = _active_python_files()
    assert len(files) >= 10, f"Unexpectedly few active files scanned: {files}"

    violations: list[str] = []
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = path.relative_to(ROOT_DIR).as_posix()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top in FORBIDDEN_TOP_LEVEL_IMPORTS:
                        violations.append(f"{rel}:{node.lineno} imports {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                top = node.module.split(".")[0]
                if top in FORBIDDEN_TOP_LEVEL_IMPORTS:
                    violations.append(f"{rel}:{node.lineno} imports from {node.module}")

    assert not violations, "Forbidden imports found in active P01-P02 runtime:\n" + "\n".join(violations)
