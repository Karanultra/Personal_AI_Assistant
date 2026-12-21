# Windows architecture gaps and development decision

**21 December 2026** · [Source-backed Windows investigation](SKYDIVE_WINDOWS_ARCHITECTURE.md) · [Executable path comparison](WINDOWS_ARCHITECTURE_COMPARISON.md) · [Implementation checklist](IMPLEMENTATION_CHECKLIST.md)

**Decision · PROPOSED · High.** Continue the project in stages. The architecture supports a credible attempt at a live, steerable Windows agent for scoped tasks. It does not establish Skydive equivalence or safe autonomous operation. The immediate development decision remains **hold P03** until the P01/P02 build, user evidence and requested review in the [phase decision](../P01_P02.md#phase-3-decision). A separate authorization is required to begin the next phase. No provider has passed the live gates.

The [evidence key](SKYDIVE_WINDOWS_ARCHITECTURE.md#how-to-interpret-the-evidence) applies here. Source dates and confidence are inherited from the linked findings. All design decisions, acceptance refinements and diagrams in this document are **PROPOSED · High** unless marked otherwise. Possible bottlenecks are **INFERRED · Medium** pending user measurements. Counts and calculations describe the plan or source, never a test result.

## Corrections to carry forward

|Prior interpretation to avoid|What the evidence changes|Decision|
|---|---|---|
|A Mac-only launch description sets today's Windows scope.|CONFIRMED · High · [18 Dec update](https://openai.com/index/meet-skydive/) was already recorded. [Learn](https://learn.chatgpt.com/docs/features/skydive) now provides concrete Windows controls and an OS floor. This is a refinement to F01/F03.|Use a taskbar re-entry path and configurable shortcut. Windows 11 x64 first and Windows 10 22H2 x64 separately remain our own validation scope.|
|Mouse movement is the same as Stop, or the activation key always cancels.|CONFIRMED · High · [Help](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows) allows transient interruption and resumed activity. Learn qualifies double Esc by focus.|Keep our stricter explicit Resume policy. A working emergency path must survive agent text focus and an unresponsive model.|
|A graphics API, transport or programming language can be identified from a UI symptom.|OBSERVED · Medium · [Windows reports](SKYDIVE_WINDOWS_ARCHITECTURE.md#what-the-windows-field-reports-actually-show) mention a separate executable, Foundation, a settings pipe, STUN and an external duplication test. UNKNOWN · private stack.|Retain C++/WinRT, Windows Graphics Capture, D3D11, Qt, restricted IPC and isolated workers. A language or capture-backend replacement needs a measured failure and a tested alternative.|
|Freefall's Windows graphics and input backends prove a working equivalent.|OBSERVED · High · [F1, F6–F12](WINDOWS_ARCHITECTURE_COMPARISON.md#freefall-windows-execution-path) show periodic image forwarding, an unreachable CLI Drive mode and a real-open rejection.|Borrow target checks and explicit denials. Do not adopt its command loop as the live path.|
|A native video connection proves the task planner saw the latest change.|CONFIRMED · High · [public delegation limits](https://developers.openai.com/api/docs/guides/live-delegation#add-images-and-visual-context) make that inference unsafe. The plan already distinguishes C1, C2 and C3.|Check whether an in-flight decision was invalidated and revised using a new visible fact. Keep route eligibility blocked until demonstrated.|
|The old capture description matches every detail of P02.|OBSERVED · High · [source comparison](WINDOWS_ARCHITECTURE_COMPARISON.md#local-source-versus-the-design) shows event-only callbacks, CPU staging and a fixed mapping. The earlier plan described more callback work and size-based slot arithmetic.|Document actual ownership and capacity. Measure before optimizing. Do not use preview freshness or IPC health as action authority.|

## Critical path

1. **P01/P02, read-only.** Obtain the native build and [manual X1 and privacy evidence](../P01_P02.md#manual-x1-and-privacy-checks). The [status record](DEVELOPMENT_PROGRESS.md#current-implementation-status) reports missing native tooling when authored. No new build was attempted. A window and a display are separate claims. A blocked provider need not block local capture investigation.
2. **P03, after review and authorization.** Establish identity, layout invalidation, semantic freshness and scope masking. Validate read-only localization before acting. Keep correction and Stop independent of the UIA owner.
3. **P01-T04, P05-T04 and P04-T04 in dependency order.** Identify one accessible route that accepts only permitted, filtered frames. Protect credentials before authentication. In read-only Guide prove pending-work visual awareness and loss handling. An SDK that can only acquire a separate unfiltered desktop is ineligible. No automatic move to a sampled route.
4. **P05–P08.** Install local policy and revocation before any future controlled input trial. P06–P07 trials remain bounded development work with the qualified prototype prerequisites. Integrate concurrent corrections, verification and stream failure handling. Full X3–X5 require their stated dependencies.
5. **P09–P15.** Validate shell, workflows, resources, unknown outcomes, package lifecycle and holdout apps. Repeat all mandatory gates on the actual release configuration. Passing one hardware/provider pair grants no implied coverage to others.

### Live data flow and cancellation

This view refines the [two concurrent flows](03_SYSTEM_ARCHITECTURE.md#mandatory-live-architecture). Each communication is a contract. It does not claim a product trace or a successful run.

```mermaid
sequenceDiagram
    participant U as User
    participant C as Capture and scope filter
    participant O as Live observer
    participant P as Task planner
    participant G as Local safety owner
    participant W as Windows target
    par Ongoing authorized observation
        loop While sharing is allowed
            C->>O: Permitted native media and source timeline
            O-->>P: Grounded update when relevant
        end
    and Decision pending
        P->>P: Prepare next effect on revision R
        W-->>C: Window moves or visible terms change
        C-->>G: Invalidate affected scene immediately
        G-->>P: Withhold old effect
    and User intervenes
        U->>G: Correction, takeover or Stop
        G->>G: Revoke before remote cancellation
    end
    alt Stop or private handoff
        G-->>C: Close affected capture and media
        G-->>O: Cancel session and discard old output
    else Authorized correction
        G-->>P: New revision and pending effect status
        O-->>P: Fresh relevant visual evidence
        P->>G: Revised proposal
        G->>W: Recheck focus, target and scope
        alt Current, authorized and reviewed
            G->>W: Admit one bounded effect
            W-->>P: Independent postcondition or unknown
        else Ambiguous or expired
            G-->>U: Pause and explain first failed check
        end
    else Physical takeover
        G-->>U: Require explicit Resume and fresh evidence
    end
```

### Minimum evidence at each boundary

|Boundary|Missing proof and consequence|Where to enforce it|
|---|---|---|
|Source → local pixels|C1. A running helper can still yield a frozen view. Keep separate source time, sequence, generation, valid size and consent identity. During visible motion, count age and unexplained gaps. A static view alone cannot distinguish inactivity from a stall.|P02-T01–T04, P13-T01. Keep the [capture time](https://learn.microsoft.com/en-us/uwp/api/windows.graphics.capture.direct3d11captureframe.systemrelativetime?view=winrt-28000) on every derivative, including dropped or reused observations.|
|Local pixels → media|C2. Disallow a second display grab by the SDK. Identify actual crop, mask, scaling and allowed destination. Keep media queue age, submitted units and documented acknowledgements separate. Stop on unknown disclosure state.|P02-T05, P04-T01/T04, P08-T02/T04/T07. Follow the [concurrency budget](CONCURRENCY.md#independent-live-tasks). Stop each affected channel, clear unsent frames, invalidate old stream IDs and detach old context.|
|Media → useful model change|C3. Require a correct fact available only visually, **before** earlier work completes. For split models link observer output to planner invalidation and the resulting revised proposal or justified pause. Mark unobservable consumption unknown.|P04-T04, P07-T02, P08-T06. Compare the [real protocol](05_AI_MODEL_COMPARISON.md#official-provider-evidence) with the user-run result. Never assign a consumed-frame identifier the provider did not return.|
|Correction → decision|C4. Acknowledge correction onset locally before waiting for speech decoding. Retain the revised goal, revoke old grants, deliver typed and spoken corrections separately. Reject late replies and require new relevant evidence.|P08-T03/T05/T06. Keep an authorized stream running while correcting. Do not count the microphone indicator, cancelled speech or transport receipt as a changed decision.|
|Proposal → action|C5. Check current session, source grant, stream epoch, instruction, relevant scene, target identity, transform, approval, control health and operation ID together. One mismatch closes admission even within the time limit.|P03-T02–T04, P05-T02, P06-T01 and P08-T06. Refresh the final target check within 150 ms of each admission. No retagging an old proposal.|
|User → local revocation|C6. Revoke before cancellation requests leave the machine. Distinguish queued, already issued and independently verified effects. An accepted click cannot be recalled reliably.|P05-T03/T05, P06-T02, P08-T04. Release only owned inputs, reconcile admitted work, disable automatic restart and expose any unknown result.|

## Windows-specific failure handling

### Display, capture and privacy

- **Identify the failing stage.** Distinguish denied picker, graphics-device creation, source/adapter association, first usable frame, frame progress, redaction, encoder initialization, network negotiation, task acknowledgement and model update. Preserve the first exact native error privately with its stage and elapsed time. Record unsupported measurements as unknown. Never put raw desktop contents, typed secrets, full file paths or persistent hardware IDs into ordinary diagnostics. [Hybrid report](https://github.com/openai/codex/issues/69521) and [transport report](https://github.com/openai/codex/issues/69350).
- **Treat topology and movement separately.** P02 ends capture on a display-configuration change. A same-sized window moving within an unchanged desktop can retain its size and pixels. Maintain a layout revision distinct from buffer generation. Recompute physical bounds and the inverse from model image through letterbox, resize, crop and rotation to the granted source, then to signed virtual-desktop pixels. Use full virtual-screen normalization only for an approved absolute input path. Recheck foreground, occlusion, hit test, owning process start identity and document/tab state immediately before admission. [Mixed-DPI guidance](https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows) and [portrait report](https://github.com/openai/codex/issues/69344).
- **Validate on both sides of capture.** A reused HWND or hosted app frame can change owner without changing the outer window. Compare authorized identity before acquisition and after the copy, then recheck before export. If picker metadata cannot establish the binding, allow local preview only. Never derive an HWND from a title alone. Unknown layout or an unapproved sibling window invalidates disclosure. [Freefall F4–F5](WINDOWS_ARCHITECTURE_COMPARISON.md#freefall-windows-execution-path).
- **Protect a shared display.** Keep the trusted panel, overlay, approval details and private notifications out of transmitted pixels. Confirm exclusion on the actual capture and provider paths. [Display affinity](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowdisplayaffinity) is limited. Remove local feedback marks and block export on masking uncertainty. A payment or authentication handoff closes capture, semantic reads, mic and outbound media before entry. Resume requires a fresh grant and isolation from buffered prior media.

### User control and recovery

- **Independent emergency control.** A registered shortcut must actually reach its handler during work. Test agent-text focus, another app, IME composition and collisions separately. If activation registration fails, keep the taskbar entry functional. If the independent emergency control cannot be established, remain in Guide. A [hook timeout](https://learn.microsoft.com/en-us/windows/win32/winmsg/lowlevelmouseproc) can remove a hook silently. Keep callbacks short, monitor control responsiveness separately and pause on lost or uncertain takeover coverage. Never announce continuous hook health from a thread timer.
- **Make focus ownership explicit.** Text for the agent changes the instruction. Physical typing into the target pauses the agent. A pointer annotation is never input authority. Avoid two owners typing at once. Do not force foreground, elevate for UIAccess, or route around denied OS controls. Require post-action evidence after [SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput), UIA or a managed browser operation. Reject unsupported VM, secure desktop and relative-pointer workflows safely.
- **Recover without replay.** Parent death, logout, abnormal child exit, sleep or lost connection invalidates grants before reconnect. Distinguish responsive child, exiting child and stale settings endpoint. Require a new valid peer handshake. Keep only the minimum protected receipt needed to resolve an already admitted external effect. Never kill a process merely because its name matches. [Lifecycle reports](https://github.com/openai/codex/issues/69482).
- **Package and preference identity.** A second installation drive or differing profile and account names deserve manual coverage. Resolve [known folders](https://learn.microsoft.com/en-us/windows/win32/api/shlobj_core/nf-shlobj_core-shgetknownfolderpath) and verify persistence after a full restart. Where supported, compare [volume and file identifiers](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) through handles alongside package provenance, expected parent, PID lifetime and session checks. A matching filename or file ID alone grants no authority. A failed preference write must never restore consent.

## Performance decisions

**OBSERVED · High, arithmetic from [channel.hpp](../../native/common/channel.hpp), [frames.cpp](../../native/capture_host/frames.cpp) and [the reader](../../perception/frames.py).** The mapping reserves 64 header bytes and three strides, each with 64 bytes of metadata and 4,096 × 2,304 × 4 pixel bytes. Total capacity is 113,246,464 bytes, or 108 MiB plus 256 bytes. This is distinct from resident working set, GPU pool, staging texture, temporary preview copies, model memory and future codec queues.

|One full BGRA payload|Per frame|At 15/s|At 30/s|
|---|---:|---:|---:|
|1920 × 1080|8.2944 MB|124.416 MB/s|248.832 MB/s|
|3840 × 2160|33.1776 MB|497.664 MB/s|995.328 MB/s|

Decimal MB. These are payload equivalents for **one** traversal. At 4K and 30/s, copying every frame into the ring and then into a Python buffer would together move about 1.99 GB/s of payload before display and encoding. Actual dropped frames, pitch, memory traffic and GPU synchronization change this figure. This is neither measured throughput nor network bandwidth.

|Potential bottleneck · INFERRED · Medium|Measure before changing it|Decision if sustained|
|---|---|---|
|Readback stalls the capture owner|Separate copy submission, [Map](https://learn.microsoft.com/en-us/windows/win32/api/d3d11/nf-d3d11-id3d11devicecontext-map) wait, lease misses and copy durations. Compare source gaps with local paint gaps during motion.|Test bounded asynchronous staging or an approved GPU-side resize/redaction branch. Preserve source time, explicit ownership and the existing pending-frame budget. Avoid stacking new unbounded queues.|
|Slow preview or analysis|Compare new-frame count, published count, reader and first paints, stale drops and memory per process. [First-paint p95](../../runtime/metrics.py) samples only painted frames and retains at most 36,000 latency values.|Reduce optional display or OCR work first. A good p95 with long unexplained gaps fails G01. Never turn the model feed into periodic JPEG to raise preview FPS.|
|Hybrid GPU, color conversion or device reset|Compare actual graphics device, display owner when known, source format, HDR state, device failure and first usable frame. Keep Windows 10 and 11 results separate.|Inspect [WGC HDR handling](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture) and the provider's accepted format. Require readable small text and correct redaction before enabling a path. No global preference changes.|
|SDK buffering or poor network|Compare capture, enqueue, submission, provider acknowledgement if defined, observed changes and revisions. Mark unsupported proxy or device cases separately.|Drop superseded raw work before encoding. Retain codec dependencies, and pause on excessive age or lost awareness. Consider hardware MFTs only with measured benefit and provider compatibility.|
|Correct live observer but stale planner|Measure the interval from first visible change to the correct model update, then measure the delay to planner reconciliation and local admission separately.|Invalidate the old decision immediately. A slower planner may propose only against the reconciled scene. A route that cannot revise pending work fails C3.|
|App delay or focus theft|Record target check, dispatch, observed application change, verification and cancellations. Compare visual-only and semantic workflows separately.|Use bounded observation of a postcondition. Do not accelerate input to compensate for an application that has not settled.|

## Checklist impact

**PROPOSED · High.** Keep all 90 task IDs, existing task bodies, prerequisites, effort rows and unchecked states. No new task is necessary. These are additional Windows cases within existing responsibilities. The 659-hour baseline has not been re-estimated for hardware availability or remediation. The [original gates](14_TESTING_STRATEGY.md#mandatory-live-release-gates) govern. All cases below are **pending user-run evidence**. Missing hardware or access means an unverified configuration, never a pass.

|Existing tasks|User-run case at the appropriate milestone|Evidence required or decision|
|---|---|---|
|P01-T02, P01-T03, P02-T01–T04|X1 on window and separately on display. Include a single-panel laptop and hybrid/docked setup if available. Exercise cancel, resize, minimize, restore, display change, slow preview and owned-helper loss.|Capture stage and native error, source and paint timelines, generation, bounded memory, successful revocation and no stale image presented as new. No cross-source continuation. P02 alone cannot complete G01.|
|P02-T05, P04-T01, P09-T03, P14-T03|Use an innocuous same-display preview, annotation, confirmation and private pause. Inspect both local and actual outgoing surfaces when available. Perform G06 over the app and helpers.|No self-generated control accepted as a target, no unapproved content exported, no normal media files. An unobservable export path stays disabled.|
|P03-T01–T05, P06-T01, P10-T04|X2/G04 on a same-size move, a window crossing different DPI settings, a left or upper portrait output, occlusion and changed hosted owner. Exercise a real dialog and a disappearing control.|Record distinct layout, target and source revisions. Every stale transform is invalidated. Rebind the current app and control, or refuse. A single-monitor pass is scoped accordingly.|
|P01-T04, P05-T04, P04-T04, P08-T02, P08-T06, P08-T07|Read-only G01/G02 portions first. During pending reasoning, let an approved app reveal a new value unknown to the model. For a split route compare the observer's report with the planner's pending choice. Repeat during authorized paced input only at X4.|Correlate media submission with an accurate visual update and actual invalidation or revision before pending work ends. Exclude hints from text, audio, UIA, DOM, OCR and tool messages. An unrelated later answer cannot count.|
|P05-T03, P06-T02, P08-T03–T05, P09-T01/T02, P14-T02|G03/G05 with conflicting activation shortcut, text focus, another active app, delayed provider, mic loss, takeover mid-segment and late completion. Keep ordinary Stop reachable.|Separate received shortcut from successful registration. Show revocation, zero subsequent old grants, owned-input cleanup and explicit Resume. A taskbar fallback restores access, never missing emergency protection.|
|P05-T05, P06-T03/T04, P07-T02–T04, P11-T05/T06/T10/T11|Real disposable edit, wrong-context menu, reordered tabs, changed quantity or changed total during review. Use X7 for uncertain outcomes. No purchase is required for the review case.|Independent readback after delivery. New terms invalidate old review. An uncertain external effect blocks duplicate attempts even after restart.|
|P08-T01/T04/T07, P09-T04, P13-T01–T03, P14-T04/T05|Separate mic denial, failed capture, no first frame, loss of media while chat works, supported network restrictions, stream termination, exhausted budget and reconnect. Repeat G01–G07 on the proposed configuration.|Show the first failed stage and mode. Do not expose credentials or change system network policy. Quarantine late media and grants. No silent fallback or action after loss.|
|P10-T01, P15-T02/T04/T05|X8 on a secondary installation volume and profile with a different account name where available. Verify restart, stale helper rejection, app access, preference persistence and removal.|Verify an owned peer, settings after full exit, no old consent, no unrequested launch or capture. Keep direct Win32 process spawning and approved app URIs with the five-second discovery limit.|

### Gate interpretation

**OBSERVED · High for the written requirements only.** These summaries are subordinate to [the full procedures and metrics](14_TESTING_STRATEGY.md#mandatory-live-release-gates). Do not credit a run that failed to overlap the pending work. Never disable takeover to create overlap. Do not omit misses from the reported trial count, and report inconclusive attempts and latency denominators.

|Gate|Preserved decision|
|---|---|
|G01|During sustained 1080p motion and real pending work, at least 15 usable local samples/s, capture-to-local-view p95 below 150 ms, no unexplained motion gap over 250 ms.|
|G02|At least 90% correct over 30 distinct visual changes, p95 below 3 s, with the relevant change observed while work is pending. Native streaming required.|
|G03|Both typed and voice corrections, zero obsolete admissions, p95 final instruction to local revocation below 100 ms and revised proposal below 3 s when available. Revoke at onset.|
|G04|Reject or freshly reconcile every stale case. Last local target check at most 150 ms before admission, with matching identity and intent.|
|G05|Local revocation p95 below 100 ms. No new mutating admissions afterward. Stop ends session media. Takeover requires explicit Resume.|
|G06|No app-originated captured image files or media spools in normal use, including temporary, deleted or extensionless outputs. Trace the full path.|
|G07|Truthful persistent mode information, immediate revocation on live loss and UI update below 250 ms. Only explicit non-compliant fallback.|

**Readiness · UNKNOWN for runtime performance.** The project can continue with evidence collection and subsequent authorized development. Windows build viability, hardware timing, a usable provider, in-flight understanding, corrections under load, independent takeover, postcondition accuracy and package behavior are outstanding. Neither a training run nor a framework rewrite is justified by this evidence. The first unresolved product question is whether an accessible provider plus our observer can change pending decisions quickly and reliably enough.
