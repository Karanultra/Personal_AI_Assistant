"""Check relative local Markdown links across key repository documentation."""

from pathlib import Path
import re
import sys

ROOT_DIR = Path(__file__).resolve().parent.parent

DEFAULT_FILES = [
    "README.md",
    "CONTRIBUTING.md",
    "AGENTS.md",
    "SECURITY.md",
    "LICENSE.md",
    "CODE_OF_CONDUCT.md",
    "CHANGELOG.md",
    "SUPPORT.md",
    "docs/README.md",
    "docs/MASTER_PLAN.md",
    "docs/P01_P02.md",
    "docs/planning/00_RESEARCH_INDEX.md",
    "docs/planning/REQUIREMENTS_TRACEABILITY.md",
    "tests/README.md",
    "scripts/README.md",
    "legacy/README.md",
]

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "file://")


def check_files(rel_paths: list[str]) -> list[tuple[str, int, str]]:
    broken: list[tuple[str, int, str]] = []
    checked = 0

    for rel in rel_paths:
        path = ROOT_DIR / rel
        if not path.exists():
            broken.append((rel, 0, f"missing doc file: {rel}"))
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for match in LINK_RE.finditer(line):
                target = match.group(1).strip()
                if not target or target.startswith(EXTERNAL_PREFIXES):
                    continue
                checked += 1
                resolved = (path.parent / target).resolve()
                if not resolved.exists():
                    broken.append((rel, line_no, target))

    print(f"Checked {checked} local links across {len(rel_paths)} files.")
    return broken


def main() -> int:
    targets = sys.argv[1:] if len(sys.argv) > 1 else DEFAULT_FILES
    broken = check_files(targets)
    if broken:
        print("Broken local links found:", file=sys.stderr)
        for rel, line_no, target in broken:
            print(f"  {rel}:{line_no} -> {target}", file=sys.stderr)
        return 1
    print("All checked local links resolved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
