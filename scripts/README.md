# Scripts

| Script | Purpose |
| --- | --- |
| `install_hooks.ps1` | Enables versioned Git hooks (`.githooks/commit-msg`, `.githooks/pre-commit`). Run once per clone. |
| `check_commit_msg.py` | Shared commit-subject and PR-title validator (<=50 chars, generalized format) used by both `.githooks/commit-msg` and CI. |
| `check_links.py` | Checks relative local Markdown links across key root and folder docs (used by CI). |
| `check_picker_recovery.py` | User-run Windows preview timing check for [#31](https://github.com/Karanultra/Personal_AI_Assistant/issues/31). Prints control and cleanup observations on exit. |
| `check_capture_source.py` | Observe picker cancellation and source closure for [#33](https://github.com/Karanultra/Personal_AI_Assistant/issues/33). Prints local state and counts. |
| `check_frame_pressure.py` | Exercise [#34](https://github.com/Karanultra/Personal_AI_Assistant/issues/34) with a moving clock and a deliberately slow reader. |
| `check_control_identity.py` | Compare the read-only UIA worker against two dedicated native Windows processes for [#38](https://github.com/Karanultra/Personal_AI_Assistant/issues/38). |
| `check_window_invalidation.py` | Check real focus changes, stale control IDs and hook cleanup for [#39](https://github.com/Karanultra/Personal_AI_Assistant/issues/39). |
| `check_display_map.py` | Verify read-only marks against moving native controls for [#40](https://github.com/Karanultra/Personal_AI_Assistant/issues/40). |
| `check_evidence_fusion.py` | Check unique and duplicate names in native controls and a painted canvas for [#41](https://github.com/Karanultra/Personal_AI_Assistant/issues/41). |
| `check_affordances.py` | Compare native editor controls and painted text for [#42](https://github.com/Karanultra/Personal_AI_Assistant/issues/42). |
| `check_disclosure.py` | Inspect local pixel and text filtering with two dedicated windows for [#43](https://github.com/Karanultra/Personal_AI_Assistant/issues/43). |
| `check_contracts.py` | Review the documented proposal and result contracts offline for [#47](https://github.com/Karanultra/Personal_AI_Assistant/issues/47). |
| `check_secret_vault.py` | Verify Windows credential storage and offline restarts with disposable data for [#51](https://github.com/Karanultra/Personal_AI_Assistant/issues/51). |
| `check_sampled_guide.py` | Check public sample handling and refusal offline for [#44](https://github.com/Karanultra/Personal_AI_Assistant/issues/44). |
| `check_live_guide.py` | Verify the dedicated public panel offline, then optionally test Gemini Live 1 for [#46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46). |
| `run_random_live_tasks.py` | Generates randomized unseen prompts with expected safety invariants for manual user verification. |
| `run_live_manual_tests.py` | Legacy manual desktop test script (do **not** use to validate P01–P02 preview). |
| `run_final_real_world_acceptance.py` | Legacy acceptance script (do **not** use to validate P01–P02 preview). |

## Examples

### Check real control ownership on Windows

Use the project environment with `requirements.txt` installed. From this checkout's root in PowerShell, run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_control_identity.py
```

Keep the two small **Control check A** and **Control check B** windows visible.
Both have a real Win32 **Close** button. Let them close automatically. The
script reads only its own test windows, sends no desktop input and saves no
screenshots or control dumps. Each test window has a 15-second safety limit.

The Windows worker reads A, B and A again. The checker compares process IDs,
creation times, window handles, control labels and child rectangles with
Win32 observations. A complete run reports three matching reads, nine
descriptors with distinct IDs, cleanup and a final `PASS #38`. Record the
console summary and the tested commit. A traceback, an early close or missing
output is inconclusive or failed. Preserve the exact error privately and
remove personal paths before sharing. This check covers the two native
windows only. Focus transitions and stale IDs are separate work under #39.

### Check focus changes and cleanup on Windows

From the same environment and checkout root, run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_window_invalidation.py
```

1. Click **1. Focus A** and wait for B to appear.
2. Click **2. Focus B**. Wait for the console to ask you to close B.
3. Click **3. Close B**. Leave A open for automatic cleanup.

Use **Cancel check** in A to stop. Each operator step allows 25 seconds.
The script launches two temporary native windows and a read-only worker.
It observes changes in foreground focus and inspects controls only in its
own windows. It does not send desktop input or save control contents.

For a pass, three initially valid IDs from A must fail after focus moves to
B. Three fresh IDs from B must fail after B closes. The close notification
must release B once and remove only its two hooks. Stop must release A and
remove the remaining two hooks on the subscribing thread. The script prints
`PASS #39` only after the windows exit. Preserve the console summary and
tested commit. Report an error, early exit or missing result separately.

### Check desktop coordinates on Windows

Run from the repository root with the Windows dependencies installed. Keep
the center of the primary display clear. The trial leaves display settings
unchanged and reads only its own dedicated windows.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_display_map.py
```

1. Click **1. Check per-monitor DPI** within 60 seconds. Keep that window
   in front. A black square should appear inside **Mark area**, disappear
   during a same-size move, then reappear inside the moved button.
2. After the first window closes, click **2. Check 96 DPI** in the second
   window. Watch for the same behavior. Alt+F4 cancels the active trial.
3. Report the printed DPI values, any visible mismatch and the final result.
   A pass requires four placements, two withdrawals and both windows closed.
   A visible mismatch needs investigation even if the console reports PASS.

The controller checks UI Automation bounds, native ownership, foreground,
hit testing and the actual marker rectangle. It projects a point through a
cropped, padded view and checks the inverse without taking a screenshot.
The UIA timestamp supplies the source time. The surface generation is held
constant across each move. This is a local geometry check with no input
injection or export. Process DPI can be the same in both trials. Physical
mixed-DPI movement and monitor rotation need separate hardware evidence.

### Check native and painted labels on Windows

Use a Windows x64 CPython 3.12 virtual environment with the project dependencies.
The normal UI Automation path has no OCR dependency. The operator check also
uses the [tesserocr wheel](https://pypi.org/project/tesserocr/2.13.0/) and
[English language data](https://github.com/tesseract-ocr/tessdata_fast/tree/87416418657359cb625c412a48b6e1d6d41c29bd).
Install these once from the repository root. Keep the data under the ignored
virtual environment.

```powershell
& .\.venv\Scripts\python.exe -m pip install --only-binary=:all: tesserocr==2.13.0
New-Item -ItemType Directory -Force -Path .\.venv\tessdata | Out-Null
$file = '.\.venv\tessdata\eng.traineddata'
Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/eng.traineddata' -OutFile $file -ErrorAction Stop
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -ne '7D4322BD2A7749724879683FC3912CB542F19906C83BCC1A52132556427170B2') {
    throw 'Unexpected English language data digest'
}
```

Run the check manually from the same directory.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_evidence_fusion.py
```

Click **Check evidence** within 60 seconds. Leave the window visible until it
closes. Alt+F4 cancels the trial. Look for the following results.

1. The unique button matches Win32. The two **Archive** buttons are ambiguous.
2. OCR locates **SUNRISE** inside the top painted row. The two **MARKET**
   lines are ambiguous. The script reads only the bitmap it draws itself.
3. Cancellation and invalidation reject earlier results. The target closes
   without callback errors before the controller prints `PASS #41`.

Keep the console output and tested commit. Report any error or missing result.
The trial uses local English text on a dedicated surface. Other scripts,
languages and recognition accuracy on unfamiliar applications need separate
evidence. A match grants no input or export authority.

### Check capability discovery on Windows

Use the [Windows and English OCR setup](#check-native-and-painted-labels-on-windows)
above. Run this check manually from the repository root.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_affordances.py
```

1. Click **1. Check editor**. The test compares a real multiline edit field and
   a button with their Win32 rectangles. The two **Bookmark** buttons should
   require clarification. Disabled **Publish** and excluded patterns should
   produce no target.
2. When the editor closes, click **2. Check canvas**. The painted **GARDEN**
   label should resolve to the first row with OCR provenance and no native
   action. Repeated **RIVER** and **Archive** labels should require clarification.

Keep each window in front. Each prompt allows 60 seconds. Alt+F4 cancels the
trial. No typing is needed. The test uses two short-lived processes, reads
only their controls and the canvas drawing buffer, and sends no input.
Save the tested commit and console result. Expect `PASS #42` after both
windows close and earlier results are rejected on invalidation and cancellation.
Report any diagnostics or unexpected behavior even if the last line says PASS.

The index uses the same evidence checks for both windows. Only reported,
allowed UI Automation patterns are described. A description never authorizes
input or export. The trial covers these two surfaces and English text only.

### Check local disclosure on Windows

From the project root with the Windows runtime requirements installed, run

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_disclosure.py
```

1. Leave both windows visible. Click **1. Check public**. The script compares
   the approved native button against a local bitmap and checks every other
   pixel for opaque black. Only that button's label may pass. The other
   button must have actually painted for this check to pass.
2. Click **2. Check private** when it becomes enabled. Leave the prefilled
   password field alone. The public grant must fail on the other window.
   UI Automation must identify a password field without returning its value.
   Even a separate allowance for the private button must yield no result.
3. Look for **PASS #43** after both windows close. Alt+F4 cancels. Each
   click has a 60-second deadline and each automatic stage has 15 seconds.

This trial renders only its own native buttons to memory. It reads the two
test windows through UI Automation. It never reads the desktop surface,
records media or contacts a provider. This checks one explicitly approved
region in a full-size, unrotated client image. Display-wide filtering,
arbitrary secret detection and transport are outside the trial.

### Review proposal and result contracts offline

Run the following from the project root with the runtime requirements installed.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_contracts.py
```

The check reads the [v2 schemas](../docs/planning/06_AGENT_INTELLIGENCE.md#schema).
It checks all 29 kinds against local denials, rejects truncated responses and
empty proof, and checks that even a complete JSON object waits for the final
signal. No provider is contacted and no desktop action is attempted.

Create one `PendingRequest` per operation from local state. Feed bytes to
`ProposalBuffer` and set `complete=True` only on clean provider completion.
Cancel the buffer on disconnect. The request must check current scope, owner,
revisions, deadline and cancellation independently. Keep provider bytes out
of `Verdict.validate`. That path is for local records and requires a trusted
resolver that checks evidence provenance, comparison and current identity.
Keep raw errors private. Contract validation alone never authorizes input.

### Check credential storage offline on Windows

Run this from the project root as an ordinary Windows user with pywin32
installed. No key, network connection, sign-in or elevation is needed.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_secret_vault.py
```

The script creates a disposable credential in a fresh temporary directory.
It inspects the two persisted files, profile representations and captured
diagnostics. Four short-lived child processes check normal readback, a route
change, a damaged record and a missing record. Cloud access stays disabled.
Look for **PASS #51** after cleanup. Never paste a provider key into this check.

The active settings entry point re-exports `providers.settings`. Keep it
separate from `legacy/config.py`. Supply a private local directory to
`SecretVault` from the controller. Settings contain just the route and an
opaque handle. A failed lookup raises `VaultError`. Export only its
`report()` and keep the underlying operating system error private.

The vault uses [Windows current-user DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).
Other software running as the same user can potentially unprotect the data.
The borrowed mutable buffer is cleared on exit. Python and Windows may hold
other temporary copies. This check covers the dedicated offline path only.
Provider consent, billing and credential migration remain separate.

### Check sampled guidance offline on Windows

Use the project environment from the repository root. No AI account, key,
model download or elevation is needed. Leave the test windows in front.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_sampled_guide.py
```

1. Click **1. Preview public** once. The program draws its own native buttons
   into memory, checks the foreground window and passes only the approved
   button through the local disclosure filter. Expect the original sample
   time to survive and cloud guidance to be unavailable.
2. In the new window, click **2. Decline sharing** once. The request must
   end before reading the source, with no sample timestamp or proposal.
3. Look for **PASS #44** after both windows close. Alt+F4 cancels.
   Each click has a 60-second limit. Keep raw diagnostics private.

The script uses a profile without a credential handle. It guards selected
Python socket events and attempts to open vault key files. Those checks
do not provide a system-wide network trace. There is no sender, SDK login,
desktop input or billing in this check. The sampled mode label explicitly
says live AI monitoring is unavailable.

The separate offline parser tests use the documented
[GenerateContent candidate format](https://aistudio.google.com/api-reference/generate-content)
and [structured output streaming](https://aistudio.google.com/docs/structured-output#streaming).
They require one text response, a normal `STOP`, clean stream exhaustion and
a current request before a read-only proposal can be returned. The catalog's
`gemini-jpeg` profile selects the sampled comparison only. No Live WebSocket
events are sent or decoded. This check establishes neither provider compatibility
nor model awareness during a pending decision.

### Check visual updates during a pending task on Windows

This operator trial requires a single 1920 × 1080 SDR display. Use the project
virtual environment from the repository root. The native build also requires
Visual Studio 2022 C++ tools and the Windows SDK. Run these setup commands once.

```powershell
& .\.venv\Scripts\python.exe -B -m pip install --only-binary=:all: -r scripts\requirements-live.txt
cmake -S native/capture_host -B build/capture -G "Visual Studio 17 2022" -A x64
cmake --build build/capture --config Release --target public_panel capture_host
```

#### Check the panel without a key

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_live_guide.py
```

1. Click **Choose public window**. In the Windows picker use window mode and
   select only **Public word panel - Windows Agent**. Do not select a display.
2. Keep that window in front and the pointer below the white panel. The trial
   checks the window at its initial size and again at full screen. The preview
   should show the approved public panel. A mismatched image cannot be shared.
3. Wait two seconds or click **Finish offline check**. Confirm cleanup in PowerShell. This step
   uses no credentials or Google connection. Stop here if it fails.

#### Optional operator-authorized connection

Check the [Projects page](https://aistudio.google.com/projects) for **Free tier**
with billing disabled on the exact project used for the key. The script relies on
your confirmation. It cannot verify a project's billing state from the key.
Cancel if unsure. Do not link billing or upgrade. Google may use unpaid content
for product improvement and human review under its
[terms](https://aistudio.google.com/docs/terms#unpaid-services).

Use a dedicated [Gemini API key](https://aistudio.google.com/api-keys) for
this test. Never send it to chat, logs, screenshots or GitHub. Run this command
in a local, interactive PowerShell session with transcription disabled.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_live_guide.py --live
```

1. In the separate **Gemini test key** dialog, paste the full key in the masked
   field, confirm the project tier and choose **Continue to local preview**.
   Never paste a key in the console. Cancel if the field stays empty.
   The trial uses a temporary current-user DPAPI vault. Normal exit removes
   the protected record. Revoke the dedicated key in AI Studio after use.
2. Choose the same public window again. Review the local preview before clicking
   **Share panel with Google Gemini Live 1**. Only that click allows a connection.
   Stop or Esc cancels. Focus loss, a layout change or stale media ends sharing.
3. Click **Change words now** once when it lights up during each pending task.
   Keep the pointer outside the word panel. Do not type or read out the words.
   Observe the updated local preview. The trial stops at 30 turns or five minutes.
4. Report only the aggregate counts, latency, stage and outcome. Keep identifiers,
   transcripts, raw diagnostics and key material private.

Video startup has one 14-second deadline for the offer, both HTTP requests,
the event channel and initial video packets. Each HTTP connection has up to
five seconds within that budget. A timeout stops the trial without retrying.
Report the last stage and elapsed startup time. Waiting for response headers
does not prove that Google received the request. If no turn started, G01 and
G02 remain unmeasured. Check quota before authorizing another attempt.

On an HTTP 400, 401 or 403 rejection, the trial can show a known error code.
For `API_KEY_INVALID`, use **Copy API key** for the dedicated test key
and paste it only in the masked field. Never post the key or raw response.
If Google returns HTTP 429, the trial stops without reconnecting. Check
[Rate Limit](https://aistudio.google.com/rate-limit) for the same free-tier
project. Wait for any reported delay and available quota before starting a
new authorized trial. A delay is not a guarantee of availability. Keep billing off.

For an assisted run, append `--auto-change` to the live command. Enter the key
in the masked window, choose only **Public word panel - Windows Agent** and
inspect the preview before clicking **Share panel with Google Gemini Live 1**.
Keep the panel in front. The trial changes the visible words once per pending
turn after at least half a second and a fresh preview. It sends no mouse or
keyboard input. Stop or Esc remains available. The report labels assisted
changes separately and returns directly to the caller. No manual change clicks
are needed. Report this as an assisted trial, never as hand-operated changes.

For the **fixed timer** experiment, run the following from the same folder.

```powershell
& .\.venv\Scripts\python.exe -B .\scripts\check_live_guide.py --live --auto-change --timer
```

The same masked prompt, picker and Share approval apply. Each task asks
Gemini to call one argument-free timer and watch for the latest pair. The panel
changes while the task and timer are pending. The timer reports only
`elapsed` after 1.35 seconds regardless of the video or the words. It cannot
invoke other functions, inspect the screen or control the desktop. There is
one numbered user request per turn. The round number carries no information
about the displayed words. A later request cannot satisfy the earlier one.

In speech mode, on accepting the first timer call, the client requests removal
of the timer and switches to a fixed reading instruction. It does not wait
for the timer deadline to send that update. The instruction is independent
of the screen.
It restores the timer between requests. A repeat delivery of the same
call ID during the same turn gets no second result. In speech mode a
distinct second call stops the trial. Arguments are rejected in both modes.
At idle, the client may replace a silent timed start if it handed off
the neutral panel and there was no timer, challenge or report.
In structured mode only, the same rule also permits model speech alone
after `in_progress`, with at least one non-interim fragment. A nonblank
user, unknown, conflicting or pre-progress fragment blocks replacement.
The summary lists each skipped start and counts those with model speech.
It also counts nonblank fragments from the last structured start by
source and flags interim and pre-progress fragments. A fragment
without a source can inherit a known source from its active transcript
start within this request. The client tracks up to eight active transcript
IDs and clears them on idle or shutdown. The attribution count overlaps
the source counts. The diagnostic does not retain transcript text.
Both kinds of blank start share six replacements. The trial stops at
30 changes, 36 starts, seven skipped starts or five minutes,
whichever comes first. The report also counts any change that
was interrupted before the pending request completed. An interrupted
change cannot be replaced, discarded or credited to a later request.

When a trial stops, the first stop reason is retained through shutdown.
A later cleanup warning can appear separately. If a request was interrupted,
the summary includes its phase and whether the change, local video handoff,
elapsed result and report occurred. Only completed turns contribute to the
G01 and G02 summary. Keep the interrupted change in the overall count.
Share only these aggregate details and the final safe `BLOCKED` line.

Both timed modes request proactive video on the continuous WebRTC track.
In a structured trial with proactive video off, 27 consecutive replies
matched the previous pair. Requesting proactive video does not establish
that the model processed any given frame. A rejected setting ends the
trial with no fallback.
Timed mode uses minimal thinking and clears the words between requests. The blank
panel still shows the public pattern and motion bar. The trial waits for
that panel to reach the video track and at least 650 ms of quiet after
the last idle or transcript event before asking again. Activity outside
a request is excluded. An unsolicited timer or unknown function stops the trial.
Each new panel requests a video keyframe. Handoff measures
local delivery to the encoder and does not confirm remote decoding.
All 30 changed frames must reach video handoff during their own timers.
Report this separately from the original uninterrupted counting test. A
successful timed run would establish awareness during a task with a timer,
leaving uninterrupted mid-speech recognition unverified.

To test a direct reply, append `--report-pair` to the timed command. Review
the extra consent notice before sharing. In this mode only, a second
argument-free timer request with a fresh ID can share the original result
before the first report. If the 1.35-second timer is still pending, both IDs
receive the same fixed `elapsed` status together. If the result was already
sent, the extra ID receives that status immediately. Both cases use the
same single extra slot. Neither changes the original start, elapsed time,
panel or turn deadline. The summary counts pending and late requests
separately from repeat deliveries. A third distinct timer ID, reuse from a
previous turn or a new timer request after the first report stops the trial.

The client offers only `wait_interval` at session creation and at the start of
each following structured request. On the first validated timer call it
immediately replaces the timer declaration with `report_pair`. This update
is independent of panel contents and timing. It gives no signal that the
words have appeared. A report before the timer starts stops the trial.
The first report or idle without an answer withdraws all functions,
including on a skipped start. Before each following structured
request, the client keeps the tools withdrawn through a continuous 1.3 s
of quiet after the neutral handoff or latest provider activity, whichever
comes last. The eight-second timeout still applies. Once the request passes
the readiness and start checks, the client queues the timer declaration and the
numbered input back-to-back, checking consent before each send. These are
two separate messages. Their local order cannot confirm remote processing.
No timer can start until the client requests a turn and receives
`in_progress`. Setup itself never counts as a start.
It enforces one timer followed by
one scored answer even if a remote update takes effect late. The report function
cannot read the screen or control Windows. Only the first complete report
can count. The changed panel must reach video handoff during the timer.
The report must arrive after the timer returns `elapsed` and before idle.
It must match the current pair exactly in visual order.
The client asks Gemini to end the turn silently on the fixed receipt.
Only a provider idle status finishes the turn. The 14-second turn deadline
still covers the entire request. The summary measures the interval from
queuing the first receipt locally to idle. If that wait times out, the
failure includes the wait so far, the last subsequent progress or action
status and the count of subsequent nonblank model transcript fragments.
Sending a receipt cannot establish remote delivery. The diagnostic
does not affect scoring or permit a retry.
The structured panel changes from a light blank field to two rows of white
words on a dark rectangle. The marker and motion bar remain visible.
With `--auto-change --timer --report-pair`, the panel stays neutral for
the first 625 ms of the original 1.35-second timer. The turn must also
have been pending for at least 500 ms. The client then picks the pair
locally and changes the panel on an eligible preview tick. This allows
up to 725 ms for changed frames before the fixed deadline. The later
reveal shortens the wait for the timer result and gives the video track
less time to deliver the new pair.
Manual and spoken trials keep their original timing. Record this variant
separately. The full update clock still starts at the panel change, before
painting or sending the new frame. The two additional p95 values split
correct updates at local encoder handoff. Each percentile is computed
independently. Neither replaces the end-to-end limit or confirms receipt.
For completed structured turns pending at least two seconds with timer
overlap, the summary groups local changed-frame handoffs by first-report
outcome. Each group shows the number of turns in parentheses followed
by the minimum and maximum distinct frames handed off per turn before
the timer result. Unknown means at least one word was reported unreadable.
Missing means no report before idle. These counts give no extra credit
and cannot establish remote decoding.
The summary separates the time to any first report after elapsed and
before idle from the time to a correct update. Both start at the panel
change and cover completed turns with at least two seconds of overlap.
The first measure includes stale and incorrect replies. Only correct
updates contribute to the G02 latency calculation. Missing and early
reports cannot earn credit. The summary counts early reports separately.
For incorrect first answers after elapsed, it checks for the exact previous
pair first, then `unknown`, reversed pairs, one correct position and
finally other misses. These local
counts and the number of recognized updates taking at least three seconds
reveal no words and never change the score. A wrong or early answer cannot
be corrected by speech or another report.
Before idle, the client can discard up to three extra reports per turn
and 30 across the trial. This spreads the previous total allowance over
turns with bursts. Every report must have a fresh call ID and exactly two
valid words. The client sends the same fixed `received` receipt for each
accepted call. It never compares extra pairs with the panel. They cannot
replace the first answer or timestamp, restart the timer or create a new
request. Exceeding either limit stops the trial. Exhausting the allowance
still leaves the first report of each new turn eligible. The summary gives
the total discarded and the largest number discarded in any one turn,
including interrupted turns. For completed turns it also counts how many
first reports classified as `unknown` were followed by at least one extra
report before idle. This count cannot establish whether an extra was correct.

If a completed change reached idle without an answer, it remains a miss.
Separately, before the next numbered request, the client may validate and discard one
late report with a fresh ID. It sends only the fixed `received` receipt,
counts the discard separately and waits for another idle event and quiet
period within the original timeout. No report can reopen a turn or score
against the next one. Reused IDs, malformed arguments, further reports,
calls before the requested turn begins and calls during shutdown stop the
trial. Report this run separately from speech. The same timing and accuracy
targets apply.

The timer experiment has produced correct individual responses but has
not met the 30-change requirement. Keep live monitoring unavailable.
Report incomplete runs separately, including the number of completed
changes. Never combine partial runs to reach the target.

The [WebRTC trial](https://aistudio.google.com/docs/live-api/live-interactions#webrtc)
uses a native video track and a fixed text instruction. No microphone is opened.
Received audio is discarded. WebRTC involves sending connection metadata to
Google. Only the opaque 640 × 360 public drawing matched against the selected
capture may be supplied to the encoder. There is no general desktop export,
JPEG fallback, retry, recording, local input automation or authorization to act.
Stopping cuts local admission. In-flight traffic may arrive later.

Assess only the read-only portions of [G01](../docs/MASTER_PLAN.md#g01) and
[G02](../docs/MASTER_PLAN.md#g02). In speech mode count a correct pair only
from a model transcript after video handoff and before the same turn goes idle.
Both words must start after handoff. A fragment that finishes a word
started before handoff cannot supply a new word. The first
matching fragment is diagnostic only. The final transcript determines timing.
Require 30 distinct changes during at least two seconds of pending work per turn,
at least 27 correct, p95 update below 3 seconds, at least 15 local frames/s,
p95 paint below 150 ms and no source or paint gap over 250 ms. A missing overlap,
incomplete trial or failed target keeps live qualification blocked. RTP packet
counts do not identify which frames the model used. This trial cannot establish
awareness during desktop actions or authorize a release.

### Time picker recovery on Windows

Use the [built helper and project environment](../docs/P01_P02.md). From the repository root in PowerShell, run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_picker_recovery.py
```

Keep the internet connected. Leave the source unselected throughout. This runs the real preview and Windows picker. The script observes the controls and never chooses a source or clicks a button.

1. Click **Choose source**. Wait over 20 seconds with the picker open. Confirm **Stop** is reachable and click it. If blocked, cancel in Windows and report what blocked you.
2. Check that the preview stays empty. Try **Choose source** again and cancel the picker in Windows. A successful retry matters even if the button looks enabled.
3. Open the picker again and close the preview with **X** while selection is pending. Check that the picker and helper exit. Read the report in PowerShell.
4. For the separate timeout trial, run the same command again and wait for the two-minute picker deadline. Record the displayed message, any unexpected restart or late activity, then retry explicitly and close.

The report measures time from Stop release to **Choose source** becoming enabled. Compare it with the 15-second recovery limit. The human wait is separate. Cleanup is the session controller's status at the time sampled. Independently verify helper exit in Task Manager. The last 120 observations print on exit, with no screenshots or files written by the script. Leave any unobserved cases pending.

### Check source consent and release on Windows

Build the [x64 Release helper](../docs/P01_P02.md#build-on-windows) in this checkout.
Open a new blank Notepad window without private tabs, then run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_capture_source.py
```

1. Click **Choose source**. Leave the picker open for a few seconds and verify the
   preview stays empty. Click **Cancel** in Windows. Expect Idle, no active
   capture, zero paints and confirmed cleanup.
2. Click **Choose source** again. Select only the blank Notepad window. Verify
   the preview shows that window alone. Wait for a local paint.
3. Close that Notepad window while the preview runs. Expect **Source closed**,
   an empty preview, enabled retry and confirmed cleanup. Wait a second before
   closing the preview. Check that the helper exited.

Record the operator observation as well as the console counts. Both trials
need picking updates with `media while picking=False`. Zero updates leave that
check inconclusive. The counters cover what the preview received. The operator
confirms which surface was approved. The script never selects a source or
saves media. A process exit code alone cannot establish acceptance.

### Check frame freshness with a busy reader

Build the [x64 Release helper](../docs/P01_P02.md#build-on-windows) in the same
checkout. From the project root run

```powershell
.\.venv\Scripts\python.exe -B .\scripts\check_frame_pressure.py
```

1. Leave both windows open. Click **Choose source** in the preview and grant
   only **Moving clock** in the Windows picker. Keep the clock visible.
2. Confirm that the preview follows the stopwatch while the reader is slow.
   The test holds one slot for 120 ms per copy during the first 60 seconds.
   The other slots remain available to the native helper. One deliberate
   300 ms hold must be rejected after the copy exceeds the 250 ms limit.
3. The clock enlarges itself and returns to its original size during the run.
   Verify that each resize changes the reported dimensions and generation.
   After the slowdown ends, watch the preview catch up to the current clock.
   Wait for at least the 80-second report, press **Stop**, wait for cleanup
   and close the preview.

The console reports counts, source times, dimensions and memory every ten
seconds. A completed hold compares the slot header and an in-memory checksum
before release. No pixel values, checksums or images are logged. Check that
source time and sequence advance, all three slots are used, and the preview
remains coherent. Gaps in frame numbers are expected when the reader falls
behind. They are separate from the helper's drop counter.

Record UI and helper private bytes separately from their working sets (RSS).
The fixed slot mapping uses 113,246,464 bytes. Report the observed memory
range after warm-up, plus any errors, stalled counters or untested cases.
This short check leaves the ten-minute memory, GPU and 1080p motion checks in
[X1](https://github.com/Karanultra/Personal_AI_Assistant/issues/7) pending.

### Other scripts

```powershell
# Install Git hooks
.\scripts\install_hooks.ps1

# Generate 10 random unseen prompts for manual testing
python scripts/run_random_live_tasks.py --count 10 --seed 42
```
