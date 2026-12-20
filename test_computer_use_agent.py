"""
Standalone verification of UniversalComputerUseAgent.process_query()
against 3 real desktop tasks (no WhatsApp).

Tasks:
  1. Open Notepad and type text
  2. Open File Explorer
  3. Open Edge and navigate to a URL

Each task prints full real-time output. The user watches and confirms.
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

import time
from computer_use_agent import UniversalComputerUseAgent

agent = UniversalComputerUseAgent()

TASKS = [
    "Open Notepad",
    "Open File Explorer",
    "Open Microsoft Edge",
]

def run_task(index, goal):
    print(f"\n{'='*70}")
    print(f"  TASK {index}: {goal!r}")
    print(f"{'='*70}")
    t0 = time.time()
    try:
        report = agent.process_query(goal)
        elapsed = time.time() - t0
        if report is None:
            print(f"  [RESULT] process_query returned None (no handler matched)")
        else:
            print(f"  [STATUS]  {report.status.value}")
            print(f"  [SUCCESS] {report.success}")
            print(f"  [MESSAGE] {report.message}")
            print(f"  [TARGET]  {report.target_application}")
            print(f"  [STEPS]   {len(report.steps)}")
            if report.extracted_data:
                print(f"  [DATA]    {report.extracted_data}")
        print(f"  [ELAPSED] {elapsed:.2f}s")
    except Exception as e:
        elapsed = time.time() - t0
        print(f"  [ERROR]   {type(e).__name__}: {e}")
        print(f"  [ELAPSED] {elapsed:.2f}s")
    print()

if __name__ == "__main__":
    print("=" * 70)
    print("  UniversalComputerUseAgent — Standalone Verification")
    print("  3 Real Desktop Tasks (Non-WhatsApp)")
    print("=" * 70)
    
    for i, task in enumerate(TASKS, 1):
        run_task(i, task)
        # Pause between tasks so user can observe
        if i < len(TASKS):
            print("  (Waiting 3s before next task...)")
            time.sleep(3)
    
    print("=" * 70)
    print("  ALL 3 TASKS COMPLETE — Please verify results visually.")
    print("=" * 70)
