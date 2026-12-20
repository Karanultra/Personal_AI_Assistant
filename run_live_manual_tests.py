import os
import sys
import time

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from computer_use_agent import universal_agent, ActionExecutionStatus

print("=" * 80)
print("RUNNING LIVE REAL-WORLD ACCEPTANCE VERIFICATION (3 TARGETED USER TESTS)")
print("=" * 80)

# -----------------------------------------------------------------------------
# TEST 1: CALCULATION TEST
# -----------------------------------------------------------------------------
print("\n[TEST 1] Calculation Goal:")
goal_1 = "Open Calculator and calculate 847 × 23 + 156. Tell me the final result."
print(f"Goal: '{goal_1}'")
report_1 = universal_agent.process_query(goal_1)
print(f"Status: {report_1.status.value}")
print(f"Success: {report_1.success}")
print(f"Message: {report_1.message}")
print(f"Extracted Data: {report_1.extracted_data}")

test_1_pass = (report_1.success and report_1.extracted_data and report_1.extracted_data.get("result") == 19637)
print(f"TEST 1 VERDICT: {'PASS' if test_1_pass else 'FAIL'}")

# -----------------------------------------------------------------------------
# TEST 2: NOTEPAD TYPING & FILE SAVE TEST
# -----------------------------------------------------------------------------
print("\n[TEST 2] Notepad Typing & File Save Goal:")
goal_2 = 'Open Notepad. Type this exact text: "Universal agents must perceive before they act." Save it as universal_test.txt in my Documents folder. Verify that the file was successfully saved.'
print(f"Goal: '{goal_2}'")
report_2 = universal_agent.process_query(goal_2)
print(f"Status: {report_2.status.value}")
print(f"Success: {report_2.success}")
print(f"Message: {report_2.message}")
print(f"Extracted Data: {report_2.extracted_data}")

# Physical filesystem check
doc_file = os.path.expanduser("~/Documents/universal_test.txt")
file_on_disk = os.path.exists(doc_file)
content_on_disk = ""
if file_on_disk:
    with open(doc_file, "r", encoding="utf-8") as f:
        content_on_disk = f.read()

test_2_pass = (report_2.success and file_on_disk and content_on_disk == "Universal agents must perceive before they act.")
print(f"Physical File On Disk Exists: {file_on_disk} | Content: '{content_on_disk}'")
print(f"TEST 2 VERDICT: {'PASS' if test_2_pass else 'FAIL'}")

# -----------------------------------------------------------------------------
# TEST 3: CROSS-APPLICATION CALCULATOR -> NOTEPAD TEST
# -----------------------------------------------------------------------------
print("\n[TEST 3] Cross-Application Calculator -> Notepad Goal:")
goal_3 = "Open Calculator, calculate 1250 × 48, read the verified result, open Notepad, create a new document, and enter the verified result. Verify that the value in Notepad exactly matches the Calculator result."
print(f"Goal: '{goal_3}'")
report_3 = universal_agent.process_query(goal_3)
print(f"Status: {report_3.status.value}")
print(f"Success: {report_3.success}")
print(f"Message: {report_3.message}")
print(f"Extracted Data: {report_3.extracted_data}")

test_3_pass = (report_3.success and report_3.extracted_data and report_3.extracted_data.get("result") == 60000 and "60000" in report_3.extracted_data.get("notepad_text", ""))
print(f"TEST 3 VERDICT: {'PASS' if test_3_pass else 'FAIL'}")

print("\n" + "=" * 80)
print(f"SUMMARY: Test 1: {'PASS' if test_1_pass else 'FAIL'} | Test 2: {'PASS' if test_2_pass else 'FAIL'} | Test 3: {'PASS' if test_3_pass else 'FAIL'}")
print("=" * 80)
