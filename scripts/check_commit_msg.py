"""Shared commit-message and PR-title validator (local hook + GitHub CI)."""

import argparse
from pathlib import Path
import re
import sys

ALLOWED_TYPES = ("feat", "fix", "docs", "chore", "refactor", "test", "ci", "style", "build")
SUBJECT_PATTERN = re.compile(
    rf"^({'|'.join(ALLOWED_TYPES)})(\([a-z0-9_-]+\))?: [a-z0-9].*$"
)
MIN_LEN = 10
MAX_LEN = 50


def validate_subject(subject: str) -> list[str]:
    clean = subject.strip()
    if not clean:
        return ["Empty commit message subject."]
    if clean.startswith(("Merge ", "Revert ")):
        return []

    errors: list[str] = []
    if not SUBJECT_PATTERN.match(clean):
        errors.append(
            "Subject must match '<type>(<scope>): <summary>' or '<type>: <summary>' "
            f"(lowercase summary, allowed types: {', '.join(ALLOWED_TYPES)})."
        )
    if len(clean) < MIN_LEN:
        errors.append(f"Subject too short ({len(clean)} chars; minimum {MIN_LEN}).")
    if len(clean) > MAX_LEN:
        errors.append(f"Subject too long ({len(clean)} chars; maximum {MAX_LEN}).")
    if clean.endswith("."):
        errors.append("Subject must not end with a period.")
    return errors


def _read_subject_from_file(msg_path: Path) -> str:
    lines = [
        line.rstrip("\r\n")
        for line in msg_path.read_text(encoding="utf-8", errors="replace").splitlines()
        if not line.startswith("#")
    ]
    return lines[0].strip() if lines else ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate commit message subject lines.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=Path, help="Path to a commit message file (used by git commit-msg hook).")
    group.add_argument("--message", type=str, help="Single subject string to validate.")
    args = parser.parse_args()

    subject = _read_subject_from_file(args.file) if args.file else args.message
    errors = validate_subject(subject)
    if errors:
        print("COMMIT MESSAGE REJECTED:", file=sys.stderr)
        print(f"  Subject: {subject.strip()!r} ({len(subject.strip())} chars)", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        print("  Example: 'chore(repo): organize project directories'", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
