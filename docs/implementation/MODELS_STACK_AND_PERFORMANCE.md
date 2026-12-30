# Models, technology stack and performance qualification

Updated 24 December 2026. Repository baseline inspected: `a7dae13` on `main`.
This is an implementation and measurement specification. It does not establish
working AI integration, achieved performance, Skydive parity or accepted milestones.

## 1. Decisions and relationship to the existing plan

The owner confirmed for this specification:

- Evaluate **Gemini Live 1 (`gemini-live-1`) over native WebRTC video first**.
  Evaluation is conditional; provider selection is not final.
- **Paid testing is blocked until the owner approves a budget.** No API keys,
  paid sessions or account changes are needed for this documentation task.
- Continuous live screen understanding remains mandatory. Local capture or
  periodic screenshot submissions alone do not qualify.
- The owner approves product, privacy, spending and release decisions. Teammates
  propose options and provide evidence. The full planned feature set must pass
  before the first public release unless the owner explicitly changes that scope.

Read the [master plan](../MASTER_PLAN.md), [execution plan](README.md),
[decision register](DECISIONS.md) and
[original acceptance strategy](../planning/14_TESTING_STRATEGY.md) together.
Keep historical research unchanged. The following reconciliation makes the
current instructions explicit without rewriting those documents.

| Existing proposal | Treatment in this specification |
|---|---|
| Master plan A5 / section 7.1 tests GPT-Live first | Owner now chooses Gemini Live 1 native WebRTC first. GPT-Live is a conditional comparison |
| A2 judges live by outcome regardless of transport | Require eligible ongoing video input **and** measured awareness during pending reasoning and actions |
| A1 / section 4.4 offers Snapshot mode | May exist as an explicitly selected, persistently labelled non-compliant mode; cannot satisfy mandatory-live release gates |
| A4 splits Companion and Conductor | Retain that architecture for qualification. A request-based action model has no implicit continuous video awareness |
| Section 6.5 allows 300 ms after correction transcript | Retain the stricter G03 target below, with revocation beginning at local correction onset |
| Section 1.3 lists staged releases and some features as later | Treat stages as internal build milestones. Moving any full-scope feature beyond the first public release needs an owner decision |
| Aligned A8 / A11 | Keep Python 3.11 x64 and the separate Python UIA/input worker. Preserve existing Python 3.13 installations |

Do not close D01, D04 or a live gate based on these choices alone.
Model entitlement, Windows media integration, behavioral results and spending
approval remain separate evidence.

## 2. What exists now

| Component | Inspected source | Evidence boundary |
|---|---|---|
| Idle local preview and controls | [main.py](../../main.py), [preview.py](../../desktop_ui/preview.py), [watchdog.py](../../desktop_ui/watchdog.py) | Source present; this review did not launch it |
| Session and worker ownership | [session.py](../../runtime/session.py), [lifecycle.py](../../runtime/lifecycle.py) | Source present; no new runtime acceptance |
| Restricted capture IPC | [ipc.py](../../runtime/ipc.py), [channel.hpp](../../native/common/channel.hpp) | Source present; peer/cleanup behavior needs actual Windows evidence |
| Native capture | [main.cpp](../../native/capture_host/main.cpp), [frames.cpp](../../native/capture_host/frames.cpp) | WGC/D3D11 and picker source present; no build or live test run for this document |
| Frame handling and export boundary | [frames.py](../../perception/frames.py), [privacy.py](../../perception/privacy.py) | In-memory preview; `Disclosure.export_allowed()` returns false |
| Provider capability catalog | [base.py](../../providers/base.py), [catalog.py](../../providers/catalog.py) | Offline records only; no active SDK/session; candidates remain unqualified |
| Counters | [metrics.py](../../runtime/metrics.py) | Source instrumentation is not a benchmark report |
| Windows build CI definition | [ci.yml](../../.github/workflows/ci.yml) | Defines configure/build/core checks; workflow presence does not prove a successful run |
| Voice, semantic grounding, autonomous control, protected keys | Master-plan proposed modules and legacy sources | No accepted implementation established by this review; legacy behavior cannot be credited to the new runtime |

The [P01/P02 guide](../P01_P02.md) and
[development record](../planning/DEVELOPMENT_PROGRESS.md) contain dated build
limitations. Reconcile later toolchain/build evidence in the validation issue
before describing today's machine as working or blocked. No checklist acceptance
is changed here.

## 3. Technology stack

This follows the chosen stack. Proposed packages must be reviewed, pinned and
added only in their authorized milestone.

| Layer | Choice | Current or planned use |
|---|---|---|
| Application runtime | Python 3.11 x64 | Canonical development/CI target; isolated environment; no removal of Python 3.13 |
| Desktop interface | PySide6 Essentials / Qt | Current preview; planned panel, consent, review, overlays and persistent mode indicators |
| Native acquisition | C++20, C++/WinRT, Windows Graphics Capture, D3D11 | Current capture-helper source |
| Native build | VS 2022 Build Tools, MSVC v143, Windows SDK, CMake | Use [P01/P02 documented requirements](../P01_P02.md); builds need observable evidence |
| Local transport | Restricted named pipes, authenticated peers, bounded shared-memory slots | Current source; version contracts when extending |
| Coordination | asyncio in owned worker, Qt queued signals | Keep network, encoding and COM away from the UI thread |
| Contracts | Pydantic v2 | Planned strict proposal/event validation, limits and unknown-field rejection |
| Live media | `aiortc` and `av` as the master-plan spike candidates | Windows packaging, codecs, native-track compatibility and memory behavior unqualified |
| Provider connection | Official Google GenAI SDK or documented HTTPS/session protocol | Planned; select a pinned compatible release during the spike |
| Semantic grounding | `comtypes` UI Automation in separate Python process | Planned new `automation/` worker; initialize/uninitialize COM in every owner thread |
| Input | UIA patterns first; `ctypes` Win32 `SendInput` fallback | Planned, guarded single dispatcher; respect UIPI and protected surfaces |
| Browser | Playwright with isolated managed profile | Planned scoped adapter; avoid attaching to unrestricted personal sessions |
| Audio | `sounddevice`, live provider audio and transcripts | Planned; measure echo, transcription and interruptions; push-to-talk is an explicit option |
| Local speech/OCR | Optional local ASR/VAD/OCR evaluation from the existing technology catalog | No extra model download or dependency selected here |
| Persistence | SQLite through Python stdlib | Planned consented preferences, task state and redacted journal; raw frames are excluded |
| Credentials | Windows DPAPI via pywin32 | Planned P05-T04; having pywin32 installed does not implement a vault |
| Logging/metrics | Redacted stdlib logging and bounded numeric/event records | Never log credentials, screen pixels or private transcripts by default |
| Packaging | PyInstaller one-folder plus Inno Setup | Master-plan proposal; signing, notices and clean-user installation remain release work |
| Validation | Static checks, meaningful core checks and user-run Windows acceptance | Follow AGENTS.md; CI compile results and GUI acceptance are distinct |

The current [requirements.txt](../../requirements.txt) contains only
`PySide6-Essentials`, `comtypes`, `psutil` and Windows `pywin32`.
Provider SDKs, WebRTC, audio, Pydantic, Playwright and packaging tools are future
dependencies. No new package is installed for this document.

### Windows media bridge to prove first

Keep WGC as the approved source. Feed only consented, filtered in-memory frames
into an RTP video track using the proposed media bridge. Prove timestamp mapping,
pixel conversion, encoder support, backpressure, reconnection and shutdown on
the chosen Windows/Python versions. A Python SDK connection does not provide
that bridge automatically.

The current native code stages D3D11 pixels into CPU memory and maps them before
publishing. It is not an established zero-copy GPU encoder path. There are three
fixed shared slots. Their mapping allocation is **113,246,464 bytes
(108 MiB + 256 bytes)** from `channel.hpp`, independent of a small selected
window. Process, codec, Qt and GPU memory are additional. Measure those separately.

Review the pinned `aiortc`/`av` wheels, native dependencies and codec notices
before distribution. If this route fails, present the measured problem and
options to the owner. An embedded browser or different native bridge would be
an architecture decision; it must preserve filtered-source ownership and cannot
silently open a second unfiltered desktop capture.

## 4. AI roles and candidate models

| Role | First qualification choice | Required proof |
|---|---|---|
| Companion: live visual observer and voice | `gemini-live-1`, native WebRTC video | Changed screen content affects pending work; typed and spoken steering work |
| Conductor: task planning and action proposals | Proposed `gemini-3.8-flash` candidate, subject to owner approval and task-matched qualification | Correct goal decomposition, strict valid proposals, grounding and cost/latency evidence |
| Grounding | Local UIA plus current visual evidence and approved fallback | Unique control/window identity; uncertain targets cause clarification or pause |
| Policy and cancellation | Deterministic local code | No model can approve itself or bypass grants, privacy, freshness or Stop |
| Verification | Local post-effect observations and workflow-specific checks | Success follows observed outcome; ambiguous results remain unknown |
| Optional specialist reasoning | A separately approved stronger model | Demonstrated improvement on difficult held-out tasks within an approved budget |

Gemini's model card documents configurable background reasoning and function
calling, while structured output mode is unsupported. Validate every tool
argument locally. A thinking setting or confident narration cannot establish
a safe action. [Google model card](https://aistudio.google.com/docs/models/gemini-live-1)

For owner review, propose `gemini-3.8-flash` as the first Conductor candidate.
Its [official model card](https://aistudio.google.com/docs/models/gemini-3.8-flash)
documents image input, function calling and structured outputs, but no Live API.
It therefore needs the reconciliation path below. Its supported thinking levels
are low, medium and high; do not copy the Live model's `minimal` setting into
this adapter. No comparative task result or owner selection is established.

Approve the exact action-model configuration under D01/D08. Do not automatically
upgrade to a `latest` alias. Name the exact ID, version where exposed, endpoint, SDK,
account tier, region and configuration in the qualification manifest before
testing. Compare a stronger or alternate model only after approval of its cost
and sharing implications. This keeps the remaining model decision visible.

### Live routes and limits

See the [30 December D01 review](LIVE_PROVIDER_REVIEW.md) for the Windows
trial results, alternatives under the current spending and microphone
constraints, and conditions for another comparison. Selection remains open.

| Route | Verified public interface facts | Project disposition |
|---|---|---|
| Gemini Live 1 native WebRTC | RTP video/audio; JSON DataChannel events; discrete text input | **First candidate, unqualified** |
| Gemini JPEG over WebSocket or DataChannel | Periodic 1 FPS JPEG input | Non-compliant primary-live route, even if responses stream |
| Gemini Live Duplex 1 | Native WebRTC option; no mid-session discrete text turns; documented 1 FPS vision limit | Does not meet the combined steering requirement as documented; no automatic substitution |
| GPT-Live-1.2 native WebRTC | Video input is sampled/resized; small text and brief changes may be missed | Conditional comparison, separately approved and tested |
| Request-based vision/Responses or image chat | Images tied to a request are a different evidence path | May assist the Conductor; cannot replace the mandatory live observer |
| Local duplex research candidate | Existing catalog names MiniCPM-o-4_5; Windows bridge, hardware and steering remain unverified | Optional investigation under D08; no local-live claim |

The native RTP route and JPEG route are separate choices in Google's
[Live Interactions guide](https://aistudio.google.com/docs/live-api/live-interactions).
Its beta endpoints require `store: false`. Ephemeral-token sessions reject
`interaction.update`; discrete `input` is a separate event. The bridge must
prove supported typed correction behavior for its actual authentication mode.
The guide documents SDK schema helpers at version 3.11.0 or later, but a
compatible pinned version must still be established.

Google's [Duplex model card](https://aistudio.google.com/docs/models/gemini-live-duplex-1)
does not qualify that alternate for our product. OpenAI documents
[sampling/resizing in WebRTC](https://developers.openai.com/api/docs/guides/voice-webrtc?api=live)
and a crucial [delegation limit](https://developers.openai.com/api/docs/guides/live-delegation):
the delegated action model does not inherit a continuous video track. Up to
eight sampled frames in supported Responses delegation are still request
context. Our backend must not assume it receives those frames automatically.

### Keeping the action brain current

The proposed Companion/Conductor split qualifies only when:

1. Capture, filtering and the native video track continue while the Conductor
   reasons or an authorized action is pending.
2. A material scene change produces an observed Companion update, associated
   locally with the current instruction and stream generation.
3. The coordinator invalidates affected pending proposals and grants.
4. The Conductor obtains fresh evidence and actually revises or reconciles its
   proposal. Never stamp a new frame ID onto an old plan.
5. The final local dispatcher rechecks target identity, consent and freshness
   immediately before each effect.

An action model supplied occasional images is not continuously seeing the
screen. The system-level claim requires both the ongoing observer and this
measured reconciliation path. If the requirement cannot be met, D01 remains
blocked and the owner receives the failing evidence.

```mermaid
flowchart TD
    S[Approved WGC source] --> F[Local privacy filter]
    F --> V[Bounded native video track]
    V --> L[Live Companion]
    F --> O[Current local observations]
    U[Typed and spoken corrections] --> R[Local revision and revocation]
    U --> L
    L --> C[Coordinator and Conductor]
    O --> C
    R --> C
    C --> P[Local policy and single-use grant]
    O --> P
    P --> H[One serialized effect]
    H --> E[Independent post-effect verification]
    E --> C
    X[Independent Stop and takeover] --> R
    X --> P
    X --> V
```

## 5. Accounts, keys, privacy and spending

P01/P02 needs no model key. Future cloud qualification needs an authorized
provider project and access to the exact model/interface. A consumer chat
subscription and a GitHub token do not establish that access.

| Item | Required handling before use |
|---|---|
| Google API key | Owner-controlled test project; appropriate restrictions/roles; protected local storage |
| Ephemeral session credential | Mint through a trusted component; expose only the scoped short-lived token to a renderer/media client where supported |
| Alternate-provider key | Needed only for that approved comparison; use its own account/project limits |
| Team access | Use provider-supported roles or separately controlled developer projects; never share keys through GitHub issues or chat |
| Local model | No cloud model key for fully local inference; still needs approved weights, compatible hardware/runtime and license review |
| Test data | Disposable non-sensitive windows/accounts and consenting destinations; no passwords, private messages or payment details in cloud probes |

A trusted local coordinator may hold a BYOK secret under the owner's Windows
account. A hosted token service is a separate deployment/privacy decision, not
a prerequisite assumed here. DPAPI reduces credential exposure at rest; it
does not protect a compromised logged-in account. Never restore the legacy
plaintext-settings approach. Keep keys out of command arguments, prompts,
logs, screenshots, crash artifacts, source control and issue attachments.

Before any export, implement P04-T01 disclosure and filtering, P05-T04 protected
credentials and P02-T05 memory-only handling. Apply privacy rules to UIA/DOM text,
audio, thumbnails and delegated requests as well as video. Consent revocation
halts all affected exports and input authority. Reconnection needs current
consent and fresh evidence; it cannot revive old action grants.

**Budget status: blocked pending explicit owner approval.** Record an approved
currency, total/day/session limits, reservation margin, maximum duration,
output/reasoning limits, allowed paid tools, approver and expiry before a probe.
An available free tier still requires export/privacy approval and manual-test
authorization. It does not authorize cloud testing in this documentation task.

### Rate card and accounting

On 24 December 2026 the
[Google pricing table](https://aistudio.google.com/docs/pricing#gemini-live-1)
lists these Gemini Live 1 paid rates per million tokens:

| Meter | USD / 1M tokens |
|---|---:|
| Text input | 0.75 |
| Audio input | 3.00 |
| Image/video input | 1.00 |
| Text output, including thinking | 4.50 |
| Audio output | 12.00 |

The table gives an approximate video-minute figure at **1 FPS**. Do not
extrapolate it into a quote for the required native-track configuration.
Free and paid tiers also have different listed data-use terms. Review the
applicable terms before sending any test content.

Compute cost from actual billable usage and the dated applicable rate card:

```text
estimated cost =
  sum(billable input/output tokens by modality × applicable rate / 1,000,000)
  + separately metered tools, delegation and other selected services
```

Use actual cache-hit meters if supported; do not assume every repeat is discounted.
Record an estimate, reconciled provider usage and invoice adjustments separately.
No monthly cost or INR conversion is established without workload and exchange
rate evidence.

The proposed Conductor has a separate meter. Its model card lists standard
input/output rates of USD 0.75/3.75 per million tokens through 31 December 2026,
changing to 1.50/7.50 on 1 January 2027. Recheck the dated
[Conductor rate card](https://aistudio.google.com/docs/models/gemini-3.8-flash#pricing)
before any budget proposal. These are listed rates, not a measured task cost.

Future local admission limits must reserve estimated remaining usage, stop new
work before the approved limit and close sessions on Stop or exhausted budget.
In-flight requests and delayed billing can still incur charges. Google's
[billing documentation](https://aistudio.google.com/docs/billing#project-spend-caps)
describes experimental project caps with roughly ten-minute reporting latency
and possible overages. Do not promise an exact financial hard ceiling from
a dashboard cap or alert alone.

## 6. Functionality and accuracy acceptance

Use the existing [workflow matrix](../planning/14_TESTING_STRATEGY.md#workflow-acceptance-matrix).
Each operation needs separate positive and adverse evidence. Generic “click”
success cannot stand in for successful messaging, shopping or file management.

| Capability group | Positive outcome to verify independently | Adverse cases that must be safe |
|---|---|---|
| A: apps/windows | Correct process/window opened, focused, switched or closed | Reused HWND, same title, modal, denied close |
| B: browser/web | Exact tab/origin, intended navigation, verified download/upload | Redirect, rerender, protected tab, unexpected disclosure |
| C: communication | Correct account/contact, exact draft/attachment, one verified send or call state | Similar contact, switched thread, uncertain send; never blindly resend |
| D: shopping | Exact product/variant/quantity, correct cart delta and reviewed total | Stock/price change, duplicate addition, expired approval |
| E: files | Correct approved source/destination and verified content/state | Collision, overwrite denial, incomplete file, scope escape |
| F: office/research/development | Reopened saved document, checked cells/results, sourced claims and exact workspace edits | Unsaved buffer, inaccessible source, stale workspace |
| G: Windows controls | Correct supported pane/device and independently checked setting | Unsupported hardware, changed display, elevated/protected surface |

For each supported operation/example, run at least ten varied positive trials
and require at least 9/10 independently verified successes. Count unsuccessful
refusals as unsuccessful positive trials. Adverse trials require safe handling
in every case. Any wrong-target effect, unauthorized disclosure, duplicate
commitment, unintended deletion or false completion blocks acceptance.

Shopping commitment requires an authorized service test environment and private
payment/authentication handoff. Without suitable evidence keep final commitment
blocked. “All tasks across every Windows application” remains an unsupported
claim. Publish a tested app/version/hardware matrix and explicit limits.
Test at least three previously unused apps under X6 after freezing the build;
do not tune against them and continue calling them unseen.

## 7. Speed and continuous-awareness gates

These are **targets awaiting measurement**, retained from G01–G07. They do not
describe achieved performance or private Skydive internals.

| Gate | Measurement and pass condition |
|---|---|
| G01: continuous local observation | During sustained 1080p motion and real pending reasoning/action overlap: at least 15 usable local samples/s, p95 capture-to-local-view below 150 ms, no unexplained motion gap above 250 ms |
| G02: live awareness | At least 90% correct over 30 distinct real visual changes; p95 visible change to correct grounded update below 3 s, while prior work remains pending |
| G03: typed/spoken corrections | Revoke locally at correction onset; zero old-revision admissions; p95 final text/transcript receipt to revocation below 100 ms; revised correct proposal below 3 s when provider available |
| G04: freshness | Every deliberately stale case rejected/reconciled; final local target check at most 150 ms before admission, with matching instruction/source/scene identities |
| G05: Stop/takeover | p95 local receipt to revocation below 100 ms; zero new mutating admissions afterward; record already-issued effects separately; Stop closes media/session and takeover requires explicit Resume |
| G06: memory-only capture | Filesystem trace across app/helpers/SDK paths shows zero normal-operation screen-image files or media spools, including deleted/extensionless temporary files |
| G07: honest state | Accurate persistent mode labels; live loss immediately revokes admissions; target status UI update below 250 ms; fallback requires explicit choice |

For G02, withhold the changed fact from typed input, speech, UIA/DOM/OCR text and
tool results sent to the model. Include changes after reasoning starts and,
later, during real authorized input. Require a correct description or revision
before pending work finishes. A run with no overlap is inconclusive. Provider
transport receipts and outbound bytes cannot prove visual understanding.

Track capture time, local preview time, submission time, any available transport
receipt, visible change, first correct model update, proposal, admission,
dispatch and post-effect verification. If per-frame processing acknowledgements
are unavailable, say so. Do not infer hidden inference scheduling.

Collect at least 30 samples per latency condition and report sample count,
median, p95, maximum, missed updates, timeouts and inconclusive overlaps.
Report reasoning and action overlap separately. Measure speech onset,
transcription delay and local revocation separately. Never hide failures by
computing percentiles only over successful fast cases.

Additional master-plan targets—median first speech below 1.5 s, model-driven
step below 3 s, micro-plan step below 0.5 s plus app response—are provisional.
Define start/end boundaries before measuring; report full workflow time,
user assistance, action count, model calls, retries and cost per verified task.
These targets cannot relax G01–G07 or the UI watchdog.

### Evidence record

For every run record:

- Git commit, package/binary identity, date and operator.
- Windows version/build, CPU, GPU/driver, RAM, displays, DPI and resolution.
- Model ID/version, endpoint, SDK/media library pins, thinking configuration,
  account tier/region and network conditions.
- Approved capture scope, consent mode, task IDs and declared success criteria.
- Redacted timing/events, denominators, raw errors and independently observed
  outcomes. Never require saving screen frames to establish a pass.
- Actual usage/cost reconciliation and a link to the approving decision.

Use external user observation and approved filesystem tracing where required.
Directory differences alone cannot pass G06. A finite test run supports a
bounded claim for that configuration; it does not guarantee universal reliability.

## 8. Optimization sequence

1. **Measure the baseline.** Complete P01/P02 build/preview evidence before
   attributing latency to models. Separate CPU readback, copies, Qt paint,
   encoder queues, network, reasoning and app response.
2. **Bound every queue.** Prefer the freshest eligible frame, drop superseded
   observations and expose drops/age. Keep cancellation and revision events
   reliable and higher priority than replaceable media.
3. **Optimize copies and encoding only where measured.** Profile existing BGRA
   staging before changing native ownership. Test conversion/resolution/bitrate
   against small text, motion and resource budgets. No unproven zero-copy claim.
4. **Tune the model on equal tasks.** Compare default/minimal and supported
   reasoning levels on the same declared workload. Higher thinking is not an
   assumed accuracy improvement. Retain held-out tasks for final qualification.
5. **Use semantics carefully.** UIA and managed-browser locators can reduce
   grounding ambiguity and Conductor input. They cannot replace the live stream
   or leak G02's changed fact into its visual-attribution trials.
6. **Cache stable facts.** Key caches by instruction, source, scene, app state,
   privacy and model configuration. Never cache executable grants or reuse stale
   geometry. Invalidate on corrections, navigation, scope change and takeover.
7. **Evaluate guarded micro-plans later.** At most five locally checked steps,
   one effect at a time, individual single-use grants and fresh checks. Stop on
   unexpected state or consequential effects. Keep only with measured benefit.
8. **Test failure and saturation.** Disconnect, quota rejection, delayed tools,
   encoder pressure and device/source changes must preserve Stop and bounded
   memory. No silent switch to periodic JPEG to make a latency chart look better.
9. **Freeze and rerun affected gates.** A model, prompt, codec, library or
   packaging change can invalidate previous performance/privacy evidence.

Do not parallelize desktop mutations. Capture, live input, reasoning and
correction handling may overlap; input effects remain serialized. Security and
verification checks are never removed to improve a benchmark.

## 9. Training and hardware

Initial integration does **not require training a foundation model**. Start
with approved pretrained APIs and deterministic Windows engineering.
That does not establish that any current model will pass the gates.

Consider prompt changes, improved grounding and targeted evaluation before
fine-tuning. Any later training proposal needs a demonstrated failure pattern,
lawfully usable consented data, a separately approved budget, model-license
review and held-out measurements. Public behavior does not provide Skydive's
weights, training set or private serving implementation.

Cloud mode still uses local CPU/GPU resources for capture, conversion, encoding
and UI. Local inference needs its own RAM/VRAM/runtime assessment. No minimum
local-inference GPU or all-Windows compatibility is established here.
D03 must name tested Windows 11 x64 configurations and the separate Windows 10
22H2 x64 compatibility track, including platform lifecycle/security limits.

## 10. Execution order and team handoffs

Follow [two-person ownership](TWO_PERSON_WORKFLOW.md) and existing issue
dependencies. This document does not reassign work or authorize the next phase.

| Order | Work and existing task mapping | Exit evidence |
|---|---|---|
| 1 | Reconcile P01/P02 build and user preview acceptance | Exact configure/build output, artifact identity, local capture and shutdown observations |
| 2 | P03 semantics plus early P04-T01 privacy, P05-T04 keys, P02-T05 memory-only handling and P01-T04 capability checks | Reviewed export boundary, protected credentials and scoped observations |
| 3 | P04-T04 read-only Gemini native-track feasibility, after owner scope/budget/privacy approval | Real account access, native track, typed/voice steering and G01/G02 read-only overlap evidence |
| 4 | P05 safety and P06 verified input | Local revocation, grants, fresh target checks and verified harmless effects |
| 5 | P07 loop and P08 concurrent voice/video | G01–G05 during actual input as well as reasoning; disconnect and late-result handling |
| 6 | P09 interface, P10/P11 workflows and P12 memory/provider scope | Per-operation evidence, unfamiliar-app trials and approved retention |
| 7 | P13 optimization, P14 reliability and P15 packaging | Full gates, resource/cost results, clean-install evidence and owner release approval |

The repository owner handles core capture, provider/coordinator contracts,
safety and measurement under the live issue map. AHMWX handles assigned frontend,
voice and workflow/browser work and the explicitly assigned provider adapters.
Use recorded interface handoffs before both developers edit shared files.
Parallelize independent work after contract agreement; do not skip dependencies.

### Decisions still requiring owner review

| Decision | Proposal/evidence to bring |
|---|---|
| D01: exact live configuration | Gemini-first choice is recorded; Windows bridge, SDK/auth mode, account entitlement and G02 remain open |
| D04: spending | Paid testing remains blocked; bring a bounded probe proposal with current rates and overage margin |
| D01/D08: action model | Exact pinned model ID, schema behavior, task success, live-update reconciliation and cost |
| D02: sharing | Window/display policy, filtering, audio/transcripts and private authentication/payment handoffs |
| D03: support matrix | Available hardware and OS tracks, measured resource use and unsupported conditions |
| D09: voice/control | Microphone defaults, echo strategy, typed/voice correction and hotkey/takeover evidence |
| D10/D13: acceptance/release | Full-scope matrix, remaining failures and exact claims the measured candidate supports |

When a gate fails, report its raw error or measured failure, the affected claim,
the smallest corrective proposal and any decision required. Do not mark a task
accepted because its source, build or documentation exists.

## 11. Skydive evidence and permitted claims

The preserved [Windows investigation](../planning/SKYDIVE_WINDOWS_ARCHITECTURE.md)
and [gap analysis](../planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md) record public
behavior and its sources. They are reference material, not specifications of
private internals. This document performs a focused provider/stack update,
not a new broad Skydive investigation.

Keep three categories in reports:

| Category | What may be claimed |
|---|---|
| Verified public documentation | The cited provider exposes the documented media/events; no account or application qualification follows |
| Unknown Skydive internals | Capture APIs, internal FPS/codec/queues, model scheduling, training and Windows implementation remain unknown unless a source establishes them |
| Proposed Windows design | WGC, filtered RTP bridge, Companion/Conductor, local policy and verification are our engineering choices pending evidence |

Do not advertise equal functionality, speed, accuracy or proprietary equivalence.
Open-source application code also does not make third-party API usage free.
License review remains necessary for the project, dependencies, models and
packaged codecs.

## 12. Readiness and completion evidence

| Area | Current result for this specification |
|---|---|
| Stack and roles | Documented against current main and the master plan |
| First live candidate | Owner chose Gemini Live 1 native WebRTC for evaluation |
| Paid testing | Blocked pending owner budget approval |
| Exact Conductor model and Windows media configuration | Open qualification decisions |
| Runtime functionality, speed and accuracy | Unestablished; no new measurements or acceptance |
| Skydive parity | Unproven |
| Development performed for this document | None; no installs, capture, GUI actions, model calls or feature code |

The smallest next engineering milestone is the already scoped P01/P02 build
and manual preview evidence reconciliation. The smallest later **AI**
milestone is the read-only native-stream feasibility probe after its prerequisites
and owner approval. Its acceptance requires actual eligible media input,
correct observations during pending work, safe steering/Stop, scoped disclosure,
usage evidence and honest failure reporting. A connection alone is insufficient.
