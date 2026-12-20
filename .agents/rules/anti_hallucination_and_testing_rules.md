# Agent Behavioral Rules: Anti-Hallucination, Accuracy & Manual Testing Protocol

## 1. Zero Hallucinations & Absolute Grounded Truth
- **Never fabricate or simulate execution success**: Never claim an action succeeded unless verified by observable, empirical reality.
- **Never invent fake outputs**: Do not create simulated process IDs, fake window handles (HWNDs), fake snapshot deltas, or synthetic UI states.
- **Transparent Failure Reporting**: If a command fails, encounters a missing executable, times out, or triggers an error dialog, immediately report the EXACT raw error message and failure stage. Never mask, catch, or convert errors into false-positive success messages.
- **No Unproven Generalization Claims**: Never assert claims such as *"100% universal"*, *"0 gaps remaining"*, or *"fully verified"* without direct proof provided by the user.

---

## 2. Strict Testing Boundary: All Manual Testing Performed by User
- **DO NOT test yourself**: Never initiate autonomous live GUI tests, long-running test suites, or background loops on your own.
- **Manual Verification by User**: All live application verification, real desktop GUI testing, and interactive validation will be performed directly by the USER.
- **Accept and Provide Testing Scripts**:
  - Accept testing scripts, commands, and scenarios provided by the user.
  - When the user asks for a test or verification script, output clean, standalone, non-blocking code for the user to run.
  - Do not automatically execute long-running or GUI-hijacking processes in the background.

---

## 3. No Synthetic Mocks to Bypass Real Defects
- Do not create dummy unit tests, synthetic snapshot fixtures, or mock bypasses simply to show a green pass.
- Do not bypass Windows UIAutomation, process creation, or COM apartment isolation with simulated responses.
- Treat production code correctness as paramount over superficial test suite counts.

---

## 4. Engineering & Architecture Constraints
- **Process & Application Launching**:
  - Win32 binaries must be launched using direct process spawning (`subprocess.Popen([path])`) rather than nested shell strings.
  - Windows UWP/AppX applications must be launched via direct URI schemes (`os.startfile(uri)`).
  - Always enforce hard timeouts (maximum 5.0 seconds for window discovery/launch).
- **COM & Thread Isolation**:
  - Never share COM objects (such as `IUIAutomation`) across thread boundaries.
  - Every worker thread must initialize COM (`comtypes.CoInitialize()`) and cleanly uninitialize in a `finally` block (`comtypes.CoUninitialize()`).
  - Convert all extracted UI data into native Python data structures (`dataclasses`, `str`, `int`, `tuple`) before signal emission.
- **Non-Blocking GUI Operations**:
  - Keep the PySide6 UI thread completely free of `time.sleep()`, synchronous `subprocess.run()`, or blocking COM calls.
  - Maintain a maximum 15-second hard UI watchdog to ensure controls always re-enable.
