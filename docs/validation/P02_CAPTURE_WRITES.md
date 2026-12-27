# Local capture write review for P02-T05

This procedure covers the capture and preview portion of G06. The offline checks do not prove that a running application made zero screenshot files. Keep [#36](https://github.com/Karanultra/Personal_AI_Assistant/issues/36) and [#37](https://github.com/Karanultra/Personal_AI_Assistant/issues/37) acceptance separate. Repeat G06 for transport in P08 and the release build in P14.

## 1. Check the local build

Follow the [Windows build instructions](../P01_P02.md) to install dependencies and build the native helper. Run these commands from the repository root in a normal PowerShell window. The short [offline checks](../../tests/core/test_capture_writes.py) do not start capture.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests/core -p test_capture_writes.py -v
Get-FileHash -Algorithm SHA256 -LiteralPath .\build\capture\capture_host.exe | Format-List
git rev-parse HEAD
git status --short --branch
```

Record the actual build, local changes, helper hash and exact command for every run. Run the preview without administrator privileges.

### Storage paths to verify

- [IPC](../../runtime/ipc.py) creates a pagefile-backed mapping without a file path. Three slots hold at most 4,096 × 2,304 pixels each. Including headers this mapping is 113,246,464 bytes. It excludes GPU surfaces, staging, Python copies and Qt allocations.
- [Native frame publication](../../native/capture_host/frames.cpp) copies rows into the mapping. [The channel](../../native/common/channel.hpp) uses a named pipe for fixed 1,096-byte status messages. Verify any apparent pipe write against the endpoint and message length in the trace.
- [Frame admission](../../perception/frames.py) copies a validated slot. [The session](../../runtime/session.py) replaces a single pending frame. [The widget](../../desktop_ui/preview.py) clears the image and frame references. Releasing references does not guarantee secure erasure.
- [The disclosure policy](../../perception/privacy.py) disables export and omits pixel bytes from the frame representation. No screenshot encoder or model SDK was identified on this path. File activity from libraries, error handling and transient work still needs observation.

## 2. Prepare a private trace

Only the operator should start [Microsoft Process Monitor](https://learn.microsoft.com/en-us/sysinternals/downloads/procmon) after authorizing its use and reviewing its license. It can record sensitive paths, commands and activity from other applications. Use an approved private test desktop with unrelated apps closed. Keep PML and CSV files in a private, non-synced folder outside this repository. Never post or upload them. If the machine or trace scope is unsuitable, leave the check pending.

1. In Process Monitor stop capture, clear old events, reset filters and leave **Drop Filtered Events** off. Keep file system and process/thread events available. Registry, network and profiling data are unnecessary. Avoid boot logging. Check available space for the ten-minute run.
2. Use the English columns **Time of Day**, **Process Name**, **PID**, **Operation**, **Path**, **Result** and **Detail**. Keep the original chronological order. Do not limit by path, file type, operation, success or file existence.
3. Start a fresh capture **before** each launch in section 3. Record the local start and end times, expected phases, all process IDs and any exact errors. Stop tracing after the helper and Python processes exit and the prompt returns. Check for missing events, dropped events, unexpected children or an early stop. Save a private native PML so stacks and event properties remain available. Clear old events between trials.
4. Use **Tools → Process Tree** to identify this run using the executable paths, parentage, timestamps and command line. Note each Python PID, including any virtual environment launcher, and every descendant `capture_host.exe` PID, including retries. Confirm the helper is from this checkout. Check unexpected children and possible dump writers separately in the original PML.
5. Export the relevant process lifetimes to CSV with the header, all file events and process events including **Process Start** and **Process Exit**. Include each owned process, all descendants and all outcomes. A display filter is useful only after checking the full process tree. Use one CSV per trial in UTF-8 or BOM-marked UTF-16. Preserve the original PML. A CSV cannot establish that events were never filtered or lost.

## 3. Run each scenario separately

For each trial start the preview with the following command after starting the trace. Select a single nonprivate test window through **Share your window**. Never select an entire display. If the picker is behind the preview, bring the existing picker forward. Stop whenever necessary and record incomplete scenarios.

```powershell
.\.venv\Scripts\python.exe -B .\main.py
```

| Scenario | Operator steps and observations |
| --- | --- |
| Motion, idle, Stop and shutdown | Choose a window playing nonsensitive local motion at 1080p, such as a moving clock. Run ten minutes. Enable Slow preview for the first minute, then disable it. Pause the source from minute four through minute six. Verify the preview follows resumed motion. Click Stop and close the preview. |
| Resize during motion | Select a resizable test window. Move, resize, minimize and restore it. Check that resolution and generation change. Stop and close the app. |
| Cancel in the picker | Click Choose source, then Cancel in the Windows picker without selecting anything. Verify the empty preview and picker dismissal. Close the app. |
| Stop or close during selection | Leave the picker unselected for over 20 seconds. Click Stop, verify that both the picker and helper disappear, then close the app. In a separate run close the preview directly while selecting. Record a lingering picker even if its helper has exited. |
| Unexpected helper exit and recovery | Choose a blank Calculator window and perform a public test calculation. Only in an authorized fault test, end just this run's helper using Task Manager after verifying the exact path, parent and PID. If unsure, skip the fault and record it as pending. Confirm the preview clears, record the error, select Calculator again, then Stop and close the preview. Include both helper PIDs. |

For the fault test, the following optional read-only query in a second normal PowerShell window lists candidate helpers. Check the parent against Process Monitor. A name match alone is insufficient.

```powershell
Get-CimInstance -ClassName Win32_Process -Filter "Name = 'capture_host.exe'" -ErrorAction Stop |
    Select-Object ProcessId,ParentProcessId,ExecutablePath
```

## 4. Review each CSV locally

Run this block once per trial from the directory in section 1. Enter the path without surrounding quotes. Enter space-separated numeric PIDs from that trial. The [checker](../../scripts/check_capture_writes.py) reads the export in one pass and prints aggregate counts and record numbers. It does not open referenced files, print their paths or save a report.

```powershell
$trace = Read-Host 'Full local CSV path'
$previewIds = (Read-Host 'Python PIDs for this run') -split '\s+'
$helperIds = (Read-Host 'Capture helper PIDs for this run') -split '\s+'
$reviewArgs = @($trace)
foreach ($processId in $previewIds) { $reviewArgs += @('--preview-pid', $processId) }
foreach ($processId in $helperIds) { $reviewArgs += @('--helper-pid', $processId) }
.\.venv\Scripts\python.exe -B .\scripts\check_capture_writes.py @reviewArgs
$LASTEXITCODE
```

- Exit **2** means incomplete input or process coverage. Check headers, encoding, missing lifetimes, PID reuse and filters. Recover from the full PML or repeat the affected trial. Treat any other nonzero exit as an unsuccessful review.
- Exit **0** means the checker completed triage. **Manual G06 review is still required.** Each group lists its first five records. For all flagged records, rerun the Python line with `--all-rows` before `@reviewArgs`. CSV record 1 is the header. Quoted multiline values count as one record. These numbers are distinct from Process Monitor event sequence numbers.
- Go through **every** candidate in the original trace. Inspect paths, timestamps, results, process ownership, requested access, write sizes, stacks, mapping protection, rename destinations and deletion details. Include Temp, AppData, caches, the working directory, diagnostic files, extensionless files, streams, temporary and already-deleted files. Follow opens through the last close. Review failed attempts and unclassified operations as well. Check shared mappings and possible delegated writes in the full PML.
- Known reads and explicitly read-only opens are omitted from the candidate list. A filter mistake, missing writes in a partial trace, a different executable, an application-launched child, or an OS-mediated dump may need investigation outside the checker. A named pipe classification is a hint only. Verify the exact endpoint, sender and size. Distinguish user-created diagnostic files and OS paging from application writes.
- Record locally for each trial the build, process identities, phase timings, evidence of complete coverage, results by category, reason for each allowed write, outstanding questions and exact errors. Leave missing evidence and unknown writes **pending**. Mark any application-originated capture file, media spool, recording or frame dump **failed**, even if deleted. Only the operator can confirm the capture subset after every required scenario is covered with zero such artifacts. Handle the private trace under local retention rules.

Process Monitor can leave the Result field blank on individual operations. The checker groups flagged events with a blank result separately and rejects missing lifecycle results. After Process Exit it allows file handle closure, a limited set of registry events and successful Process Profiling samples with an empty path. It still flags late writes and repeated process starts. Check other late events for incomplete coverage or PID reuse.

Project references include [the G06 procedure](../P01_P02.md), [P02-T05](../MASTER_PLAN.md#p02-t05) and [the release gates](../planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates).
