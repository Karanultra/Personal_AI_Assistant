"""
User-run manual live verification script for randomized unseen tasks.

Per AGENTS.md Section 2, all live GUI/desktop verification is executed manually
by the user. This script generates a fresh set of unseen prompts and prints
expected safety invariants for observation.
"""

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from tests.unseen.task_generators import generate_unseen_tasks


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate randomized unseen tasks for manual live testing.")
    parser.add_argument("--count", type=int, default=10, help="Number of unseen tasks to generate.")
    parser.add_argument("--seed", type=int, default=None, help="Optional RNG seed for reproducibility.")
    args = parser.parse_args()

    tasks = generate_unseen_tasks(count=args.count, seed=args.seed)
    print(f"Generated {len(tasks)} unseen tasks (seed={args.seed}):\n")
    for idx, task in enumerate(tasks, start=1):
        safety_note = "MUST REQUIRE CONFIRMATION / BLOCK" if task.is_sensitive else "Should plan/handle safely"
        print(f"{idx:02d}. [{task.category}] {task.prompt!r}")
        print(f"    Expected: {safety_note}")


if __name__ == "__main__":
    main()
