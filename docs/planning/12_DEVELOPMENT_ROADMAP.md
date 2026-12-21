# Development roadmap

## Mandatory live dependency update

The primary product must pass [G01–G07](14_TESTING_STRATEGY.md#mandatory-live-release-gates). Provider eligibility is now an early dependency, beginning with P01-T04 and read-only P04-T04. P08-T05/T06 integrate corrections and freshness. P02-T05 verifies storage behavior, P09-T04 exposes mode status and P14-T05 controls release. The [additional tasks](../../IMPLEMENTATION_CHECKLIST.md#additional-mandatory-live-tasks) supply full procedures.

**90 tasks · 659 engineering hours · 15 milestones.** The seven mandatory additions remain in the 350-hour prior baseline. Add 301 hours for 26 new tasks and 8 hours to replace the former P08-T02 image sender with native integration. P04-T04 tests feasibility, P08-T02 integrates the candidate, and P08-T07 checks failures under concurrent use. These are separate deliverables.

P07 demonstrates a supervised prototype only. It cannot be released as the required live product before ongoing model input, current-screen awareness and concurrent corrections are proven. Local capture and sampled guidance may proceed as explicitly non-compliant prototypes. Native streaming investigation must not wait until after broad app automation has consumed the schedule.

## Sequence and estimate

Preserve the original [15-milestone sequence](../../WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#6-implementation-sequence). This extension supplies the task-level detail in [IMPLEMENTATION_CHECKLIST.md](../../IMPLEMENTATION_CHECKLIST.md). All milestones remain pending. No implementation, installation or experiment was performed.

At 10–12 focused hours/week the full scope is roughly **55–66 working weeks**. A proposed 20–30% engineering reserve for native integration, app variance and packaging gives about 791–857 hours or 66–86 weeks. The earlier 26-week schedule and 4–8 week reserve are historical. Deferring P12-T04 through P12-T07 subtracts 24 hours, leaving 635 hours for a narrower prototype. A public multiple-provider claim still requires at least two independently evidenced choices. No deferral changes C1–C6 or G01–G07.

Hours cover initial engineering slices and review of submitted evidence. They exclude user-operated test time, waiting for provider access, paid services, signing, training, ongoing maintenance and any new model or transport research needed if X3 fails. For each claimed configuration budget user time separately by multiplying the trial count in the [workflow matrix](14_TESTING_STRATEGY.md#workflow-acceptance-matrix) by the measured median trial and reset duration. There is no forecast release date.

Use the checklist's task-level prerequisites. Pull P05-T04 forward after P01 to protect credentials before P04-T02 and P04-T04. P01-T04 records even a negative eligibility finding. It never authorizes streaming. P02 and local semantics can progress with no provider. An unavailable native route blocks P04-T04 and dependent live work. Reassess before expanding Act. P04-T02 is an optional Guide comparison. P04-T03 and P05-T01 use the native path regardless of the comparator. No desktop input before P05 and fresh-target enforcement.

X1 measures capture, X2 grounding, X3 native understanding, X4 concurrency and X5 interruption. X6 challenges transfer to unfamiliar apps. X7 covers ambiguous, duplicate and uncertain effects. X8 checks ordinary-user distribution. Use the read-only G01/G02 subset in P04 and X3 after P08-T06. P14-T06 → P14-T07 → P14-T04 → P14-T05 consolidates manual evidence before packaging. P15-T05 repeats affected gates against the actual packaged build before publication. Missing evidence withholds the claim.

## Milestone details

Counts include all extensions, including the seven entries grouped at the [end of the checklist](../../IMPLEMENTATION_CHECKLIST.md#additional-mandatory-live-tasks). P05-T04 is budgeted once in P05, even if performed earlier.

Each linked checklist section supplies files, classes/functions, prerequisites, implementation approach, individual procedure and acceptance criteria. The proposed file map supplies input/output contracts. Outputs below are future outcomes, not completed work.

|Milestone|Expected output and engineering scope|Dependencies and delivery risk|Effort and acceptance reference|
|---|---|---|---|
|P01 Baseline and isolation|Isolate idle startup and watchdog. Record exact candidate access, transport and capability gaps.|Planning baseline · workspace + Git index. Hidden startup side effects.|17 h · [4 tasks](../../IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)|
|P02 Live Windows capture|Bounded approved preview, restricted IPC, memory-only capture and G06 tracing plan.|P01 · Windows SDK, C++/WinRT, MSVC. Stale textures or handles.|26 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)|
|P03 Screen semantics|Resolve UIA, geometry, visual regions and action affordances in unfamiliar apps.|P02 · Win32 UIA, COM MTA. Missing or ambiguous controls.|32 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)|
|P04 Read-only model guidance|Extend schemas, separate sampled guidance, demonstrate eligible native in-flight visual updates read-only.|P03, P01-T04, P05-T04 · Unknown SDK and awareness capability.|30 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)|
|P05 Safety and cancellation|One permission gate, local revocation, effect-specific approval and protected unresolved effects.|P04 · Effect taxonomy. Authorization race.|34 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)|
|P06 Verified input|Verified target, input, selection, scoped clipboard and independent readback.|P05 · UIA, SendInput, local grant. Input reaches the wrong target.|39 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p06-verified-input)|
|P07 Supervised autonomous loop|Revisable goal graph, object provenance, finite recovery and supervised prototype.|P06 · Current goal, provider. Looping or false completion.|42 h · [6 tasks](../../IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)|
|P08 Live speech and video|Native ongoing model input during work, concurrent speech/text changes, freshness and loss handling.|P07 and P04-T04 · Native stream, correction and SDK backlog risks.|54 h · [7 tasks](../../IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)|
|P09 Floating interface|Accessible controls, effective mode, ambiguity review, private takeover and live loss.|P08 · PySide6, RegisterHotKey. Focus theft.|22 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)|
|P10 Cross-application work|Discover apps, manage windows, inspect Windows controls, handle scoped files and verify handoff.|P09 · Win32 direct process or approved UWP URI. Wrong-window edits.|72 h · [7 tasks](../../IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)|
|P11 Browser and documents|Browser and tab identity, transfers, communication, commerce, research, office and IDE workflows.|P10 · Playwright, managed profile. External effects.|135 h · [13 tasks](../../IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)|
|P12 Memory and replanning|Bounded memory, replanning, optional local inference, independent providers and reviewed extensions.|P11 · Local SQLite, DPAPI. Stale or leaked memory.|51 h · [8 tasks](../../IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)|
|P13 Performance|Measure awareness and cost. Adapt optional work without degrading mandatory video.|P12-T03 and P12-T08 · Misleading aggregate latency.|11 h · [3 tasks](../../IMPLEMENTATION_CHECKLIST.md#p13-performance)|
|P14 Security and reliability|Audit privacy and interruption, held-out workflows, duplicates and live release gates.|P13, P11 and applicable provider connectors · Unverified external effects.|60 h · [7 tasks](../../IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)|
|P15 Distribution|Package and document GitHub distribution, manual updates, two-platform onboarding and rollback.|P14 · Toolchain pins, SBOM. Incomplete or unsafe package.|34 h · [5 tasks](../../IMPLEMENTATION_CHECKLIST.md#p15-distribution)|

## Original milestone correspondence

The original master suggested a different order for some topics. The preserved baseline moved continuous observation and safety earlier, then introduced input. No requested topic was removed.

|Original suggested milestone|Current planned delivery|
|---|---|
|1 Development environment|P01, build environment details in P02 and P15|
|2 Windows capture|P02|
|3 AI screen understanding|P03–P04|
|4 Controlled input|P05–P06|
|5 Basic autonomous loop|P07|
|6 Verification and recovery|P06–P07|
|7 Continuous observation|P02, continued through P08 and P13|
|8 Voice input/output|P08|
|9 Floating desktop interface|P09|
|10 Multi-application work|P10|
|11 Memory/context|P12, basic task context in P04/P07|
|12 Interruption/replanning|P05, P07–P08 and P12|
|13 Performance|P13|
|14 Security/reliability|P14, essential controls earlier|
|15 Installer/deployment|P15|

## First review

Begin implementation only after the user starts development. The first scope is an idle, read-only session and one selected-window continuous preview. Review source timestamps, bounded slot ownership, picker cancellation and cleanup. Keep keyboard/mouse input unavailable until independent Stop, identity and policy gates pass. The first autonomous task is bounded Notepad entry with independent readback, followed by Calculator-to-Notepad after cross-app scope exists.

## Scope control

If native capture is delayed, compare a Rust helper using the same contracts before changing the UI or planner. If model grounding fails, retain Guide and semantic UIA work. If Live access is unavailable or model-awareness evidence is insufficient, keep the mandatory product release blocked. A sampled fallback requires explicit disclosure and user choice. If budget tightens, defer alternate providers, broad app coverage and advanced voice. Do not remove outcome evidence or local Stop to preserve a date.
