# Windows desktop agent master implementation plan

**Scope and evidence snapshot:** 24 December 2026, based on `main` at `a7dae13`. This is the execution plan for the full first Windows release. It consolidates the existing task IDs and live GitHub issue assignments into one document. Use the linked research for design details and the tasks below for execution. The [previous master plan](https://github.com/Karanultra/Personal_AI_Assistant/blob/a7dae13/docs/MASTER_PLAN.md) remains available in Git history.

- [Coverage and current progress](#coverage-and-current-progress)
- [Architecture and decisions](#architecture-and-decisions)
- [Execution order and ownership](#execution-order-and-ownership)
- [Full task and issue list](#full-task-and-issue-list)
- [Release evidence](#release-evidence)
- [Source documents and traceability](#source-documents-and-traceability)

## Coverage and current progress

The plan covers the **documented first Windows release end to end**. It includes 90 original implementation tasks across 15 phases, 13 owner decisions, eight experiments, seven mandatory live gates, ten release obligations, and the coordinating issues. All 145 open GitHub issues at the snapshot are mapped in this document. The three closed repository issues are included with their evidence boundaries. Coverage is measured against the documented scope. An earlier promised master prompt remains unavailable and is tracked in [D11](#d11).

| Measure | Evidence at the snapshot |
| --- | --- |
| Planning coverage | **90/90 baseline tasks (100%)** and **145/145 open GitHub issues (100%)** mapped. These percentages describe the documented inventory. |
| Source coverage | **8/90 (8.9%)** have source implementations for their current scope. **P01-T04 (1/90, 1.1%)** has an offline catalog and awaits capability qualification. **81/90 (90%)** remain pending in the baseline. Task counts give each task equal weight. |
| Build evidence | The Windows CI job for `a7dae13` successfully configured and built the x64 Release capture helper, checked the executable and passed core checks. Local-machine build and interactive acceptance still need their own evidence. [Windows CI job](https://github.com/Karanultra/Personal_AI_Assistant/actions/runs/51549641312/job/159318240744) |
| Accepted implementation | **0/90 (0%)** in the acceptance record. **0/7** mandatory live gates have passing evidence. A closed process issue or green CI job does not satisfy a product acceptance check. [Implementation checklist](planning/IMPLEMENTATION_CHECKLIST.md#p01-and-p02-evidence-status) |
| Baseline effort | **659 estimated engineering hours** for the 90 tasks. This is the original planning estimate. The release obligations, owner decisions, reviews and validation can add time. |

The new entry point is a read-only local preview. The current code contains the Qt window, consented source selection, bounded WGC/D3D11 capture, restricted IPC, in-memory frame handling and an offline capability catalog. Evidence is in [main.py](../main.py), [native capture](../native/capture_host/frames.cpp), [IPC](../runtime/ipc.py), [export policy](../perception/privacy.py) and the [provider catalog](../providers/catalog.py).

| Product area | Where planned | Implementation still required |
| --- | --- | --- |
| Local Windows observation and semantics | [P01](#p01)–[P03](#p03) | Reconcile P01/P02 acceptance. Add target identity, UIA, DPI mapping, invalidation and merged evidence. |
| Continuous model awareness and correction | [P04](#p04), [P08](#p08), [G01](#g01)–[G07](#g07) | Qualify an actual Windows video bridge and provider session. Prove that screen changes alter pending work while reasoning and acting. Prove voice and typed correction, local revocation and recovery. |
| Permissioned desktop actions and autonomy | [P05](#p05)–[P07](#p07) | Implement scoped consent, grants, Stop, verified input, goal planning, bounded recovery and outcome checks. |
| Operator experience | [P09](#p09) | Onboarding, accessible controls, overlays, mode labels and trusted review. |
| Real workflows | [P10](#p10), [P11](#p11) | App/window lifecycle, settings, files, browser and tabs, communication, shopping, office and approved workspace edits. Validate identities and outcomes across named app versions, including unfamiliar interfaces. |
| Configuration, memory and integrations | [P12](#p12) and [P05-T04](#p05-t04) | Protected credentials, scoped memory, cache invalidation, alternate providers, optional local inference and approved extensions/MCP. |
| Performance and public distribution | [P13](#p13)–[P15](#p15) and [release obligations](#release-obligations) | Measure accuracy, speed, resources and cost. Audit permissions, packaging, licensing, signing, accessibility, clean setup, update and rollback. |

Windows 11 x64 is the primary target. Windows 10 22H2 x64 is a separate compatibility track subject to D03 and actual support evidence. Exact Skydive parity, universal app coverage and claims of superior speed or accuracy remain unverified. Private Skydive internals and a macOS implementation are outside the first Windows release. Use the public behavior research as a reference for the desired workflows. [Requirements audit](planning/REQUIREMENTS_TRACEABILITY.md) · [Windows product research](planning/SKYDIVE_WINDOWS_ARCHITECTURE.md)

## Architecture and decisions

Keep Python 3.11 x64 for development and CI, PySide6 for UI, C++20/C++/WinRT for capture, WGC/D3D11 for pixels and bounded shared memory plus restricted pipes for local transport. Use a separate Python process for UIA and input with `comtypes` and `ctypes`. Use queued plain-data messages, asyncio for coordination, strict Pydantic contracts, and an independent local control path. Win32 launch uses direct spawning, UWP uses an approved URI, and launch/discovery is limited to five seconds. Keep automated UI work within the 15-second watchdog. Human picker time can be separate while Stop remains available. COM initializes and uninitializes on the owning thread. [Engineering rules](../AGENTS.md) · [Windows stack](planning/07_WINDOWS_TECH_STACK.md) · [Concurrency](planning/CONCURRENCY.md)

```mermaid
flowchart LR
    Source[Approved Windows capture] --> Filter[Local privacy filter]
    Filter --> Track[Native video track]
    Filter --> Evidence[Local pixels and UI Automation evidence]
    Track --> Observer[Live observer]
    Observer --> Coordinator[Coordinator and action model]
    Evidence --> Coordinator
    Coordinator --> Guard[Local policy and fresh target check]
    Evidence --> Guard
    Guard --> Effect[One authorized effect]
    Effect --> Verify[Independent outcome verification]
    Verify --> Coordinator
    User[Correction, Stop and takeover] --> Guard
    User --> Coordinator
    User --> Track
```

- **Live route.** Evaluate Gemini Live 1 over native WebRTC first. The candidate is unqualified. Test the proposed `aiortc`/`av` bridge with filtered in-memory frames and record the exact account, region, endpoint, auth mode and versions. The separate action-model candidate, Gemini 3.8 Flash, is a proposal. Require a demonstrated live-observer update that invalidates or revises affected work in the coordinator. An occasional image request or a raw transport acknowledgement cannot pass awareness acceptance. [Model qualification proposal, PR #165](https://github.com/Karanultra/Personal_AI_Assistant/pull/165)
- **Grant boundaries.** Keep model proposals separate from local authority. Bind a single-use grant to the target, current instruction, stream, scene, scope and expected effect. Recheck each effect, verify fresh post-effect evidence and reconcile unknown outcomes before another mutation. Screen and tool content have no instruction authority. [Agent contracts](planning/06_AGENT_INTELLIGENCE.md) · [Safety design](planning/09_SECURITY_AND_PRIVACY.md)
- **Storage and services.** Plan protected BYOK credentials via Windows DPAPI, scoped SQLite preferences and history, and redacted metrics. Validate retention and deletion. Keep screen media in bounded memory. Start idle and apply consent to video, text, audio and extension calls. Use an isolated managed Playwright profile where appropriate. Run the application locally. A hosted credential service would require a separate design decision.
- **Costs and training.** Paid testing stays blocked until the owner approves a budget. Provider entitlement and export consent also require evidence. P01/P02 needs no API key. Start with approved pretrained models. Measure cost and latency before choosing a stronger model or considering training. [Performance and cost](planning/10_PERFORMANCE_AND_COST.md)
- **Release.** The owner confirmed the full planned feature set must pass before the first public release. Watch/Guide and Act are internal checkpoints. Final version numbers, signing and installer/update details remain owner decisions. [Release design](planning/OPEN_SOURCE_RELEASE.md)

Where sources differ, this plan applies the owner's latest Gemini-first, mandatory native-live and full-release choices. The aligned v2 decisions for Python 3.11 and the separate Python automation worker supersede historical C++ automation-host path hints. Keep picker-based preview from P02. Before granting input, resolve stable window identity and selection with D02/P03/P06, preserving normal Windows restrictions. Keep guarded micro-plans in P07/P13 only after independently verified single actions. Measure their benefit with per-step gates intact. Route protected authentication and payment through private user handoff.

## Execution order and ownership

| Master plan | Phases and subphases | Exit and parallel work |
| --- | --- | --- |
| I. Establish the Windows baseline | P01 foundation and P02 capture | Reconcile CI and local build evidence, then user-run X1 and capture-only G06. Karanultra owns capture/IPC. AHMWX can review the preview and document usability on a separate branch. |
| II. Qualify observation and guidance | P03 semantics and P04 read-only guidance, with early P05-T04 | Establish identity, disclosure and protected credentials. Run the approved native-media feasibility check before broad automation. Agree on observation and status interfaces before frontend overlay work. |
| III. Add safe action and live steering | P05 policy, P06 input, P07 loop and P08 live media | Require local Stop and fresh, verified harmless actions before autonomy. Integrate voice and text corrections. Owner owns authority and provider transport. AHMWX owns assigned UX/audio work after the event contract is agreed. |
| IV. Deliver the operator and workflows | P09 panel, P10 desktop operations, P11 web and cross-app workflows, P12 context and integrations | Split UI/adapters/workflows from core contracts. Start the alternate-provider tasks when their own prerequisites pass. Validate each destination and consequential effect against real, authorized service evidence. |
| V. Validate, package and release | P13 optimization, P14 reliability, P15 distribution, R01–R10 | Both teammates provide reproducible evidence. The owner approves the supported scope and first release only after acceptance. |

Today, target **P01/P02 and X1**. Follow the documented local commands and user-run checks. The first AI milestone is **P04-T04 in read-only Guide**. Before that probe, confirm P01-T04's account/interface and documented capability prerequisites, P03 semantics, P04-T01 scoped export, P05-T04 protected credentials, P02-T05 memory-only handling, and required owner decisions. Treat P01-T04's preliminary capability audit as a distinct checkpoint from final in-flight awareness evidence. If a formal dependency cannot close because that evidence belongs to a later task, record the split in D01 for owner approval before phase entry. Any later product use depends on the full qualification.

1. Pick a task whose dependencies have evidence and whose phase scope the owner approved. Read its local subtasks, file interfaces and acceptance record. Flag an unresolved decision at phase entry with options, effects and a recommendation.
2. Reserve shared files and agree on event/schema shape. Use separate branches or clones. Karanultra owns shared native capture, policy, provider and storage contracts. AHMWX owns assigned UI, workflow and adapter paths. For a shared change, merge the contract first and rebase the consumer. [File ownership and assignments](implementation/TWO_PERSON_WORKFLOW.md)
3. Implement the task with bounded recovery. Attach commit/build results and the owner's manual evidence as applicable. Use exact failures and clear pending cases. GitHub state is a dated snapshot and can change independently of acceptance.
4. Review the result with the other teammate. The owner records phase exit and decisions affecting product scope, privacy, spending, input authority or release. Reopen the affected decision or gate if configuration changes invalidate its evidence.

## Full task and issue list

Each original task lists its work, dependencies and acceptance subtasks. The issue link identifies the existing GitHub record. GitHub labels, state and assignee were read at the snapshot date. Task dependencies use original IDs and control work order across phases. Baseline source status is based on the current preview and checklist. GitHub state remains distinct.

### Coordinating issues

| ID | Purpose | Existing issue |
| --- | --- | --- |
| <a id="plan"></a>PLAN | Full Windows agent implementation and first release | [#10](https://github.com/Karanultra/Personal_AI_Assistant/issues/10) · open · `Karanultra` · product · tech:architecture, tech:system-design |
| <a id="decisions"></a>DECISIONS | Owner decisions and phase approvals | [#11](https://github.com/Karanultra/Personal_AI_Assistant/issues/11) · open · `Karanultra` · product · tech:architecture, tech:system-design |
| <a id="validation"></a>VALIDATION | Experiments and mandatory live release evidence | [#12](https://github.com/Karanultra/Personal_AI_Assistant/issues/12) · open · `Karanultra` · validation · tech:architecture, tech:testing |
| <a id="release"></a>RELEASE | Release engineering and full-scope readiness | [#13](https://github.com/Karanultra/Personal_AI_Assistant/issues/13) · open · `Karanultra` · release · tech:architecture, tech:devops, tech:release |

### Phase index

| Phase | Delivery | Tasks | Baseline hours | Existing issue |
| --- | --- | ---: | ---: | --- |
| [P01](#p01) | Baseline and isolation | 4 | 17 | [#14](https://github.com/Karanultra/Personal_AI_Assistant/issues/14) · open · `Karanultra` · foundation · tech:architecture, tech:backend, tech:devops, tech:system-design |
| [P02](#p02) | Live Windows capture | 5 | 26 | [#15](https://github.com/Karanultra/Personal_AI_Assistant/issues/15) · open · `Karanultra` · capture · tech:architecture, tech:backend, tech:performance, tech:streaming, tech:windows-native |
| [P03](#p03) | Screen semantics | 5 | 32 | [#16](https://github.com/Karanultra/Personal_AI_Assistant/issues/16) · open · `Karanultra` · perception · tech:architecture, tech:backend, tech:system-design, tech:windows-native |
| [P04](#p04) | Read-only model guidance | 5 | 30 | [#17](https://github.com/Karanultra/Personal_AI_Assistant/issues/17) · open · `Karanultra` · providers · tech:ai-integration, tech:architecture, tech:backend, tech:streaming |
| [P05](#p05) | Safety and cancellation | 5 | 34 | [#18](https://github.com/Karanultra/Personal_AI_Assistant/issues/18) · open · `Karanultra` · safety · tech:architecture, tech:backend, tech:privacy, tech:security |
| [P06](#p06) | Verified input | 5 | 39 | [#19](https://github.com/Karanultra/Personal_AI_Assistant/issues/19) · open · `Karanultra` · input · tech:architecture, tech:backend, tech:security, tech:windows-native |
| [P07](#p07) | Supervised autonomous loop | 6 | 42 | [#20](https://github.com/Karanultra/Personal_AI_Assistant/issues/20) · open · `Karanultra` · planner · tech:architecture, tech:backend, tech:system-design |
| [P08](#p08) | Live speech and video | 7 | 54 | [#21](https://github.com/Karanultra/Personal_AI_Assistant/issues/21) · open · `Karanultra` · audio · tech:architecture, tech:audio, tech:backend, tech:streaming |
| [P09](#p09) | Floating interface | 5 | 22 | [#22](https://github.com/Karanultra/Personal_AI_Assistant/issues/22) · open · `ahmwx` · desktop · tech:accessibility, tech:architecture, tech:frontend |
| [P10](#p10) | Cross-application work | 7 | 72 | [#23](https://github.com/Karanultra/Personal_AI_Assistant/issues/23) · open · `ahmwx` · workflows · tech:architecture, tech:backend, tech:windows-native |
| [P11](#p11) | Browser and documents | 13 | 135 | [#24](https://github.com/Karanultra/Personal_AI_Assistant/issues/24) · open · `ahmwx` · browser · tech:architecture, tech:backend, tech:browser-automation |
| [P12](#p12) | Memory and replanning | 8 | 51 | [#25](https://github.com/Karanultra/Personal_AI_Assistant/issues/25) · open · `Karanultra` · memory · tech:architecture, tech:backend, tech:caching, tech:database, tech:storage |
| [P13](#p13) | Performance | 3 | 11 | [#26](https://github.com/Karanultra/Personal_AI_Assistant/issues/26) · open · `Karanultra` · performance · tech:architecture, tech:backend, tech:performance |
| [P14](#p14) | Security and reliability | 7 | 60 | [#27](https://github.com/Karanultra/Personal_AI_Assistant/issues/27) · open · `Karanultra` · validation · tech:architecture, tech:testing |
| [P15](#p15) | Distribution | 5 | 34 | [#28](https://github.com/Karanultra/Personal_AI_Assistant/issues/28) · open · `Karanultra` · release · tech:architecture, tech:devops, tech:release |

<a id="p01"></a>

### P01 · Baseline and isolation

[#14](https://github.com/Karanultra/Personal_AI_Assistant/issues/14) · open · `Karanultra` · foundation · tech:architecture, tech:backend, tech:devops, tech:system-design · 17 baseline hours

**Exit evidence:** P01 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

**P01-T04 sequencing:** Complete the preliminary capability record before moving beyond the local preview. Resolve the separate final qualification step under D01 using P04/P08 evidence.

#### P01.1 · Runtime isolation

<a id="p01-t01"></a>

##### P01-T01 · Inventory runtime paths

[#29](https://github.com/Karanultra/Personal_AI_Assistant/issues/29) · open · `Karanultra` · foundation · 3 h · source present, acceptance pending · tech:backend, tech:devops, tech:documentation, tech:system-design

1. Inventory runtime paths. Map imports and optional packages. Exclude databases, recordings and keys.
2. **Prerequisites and decisions:** [D12](#d12).
3. **Acceptance:** Review a clean file listing against imports → All required modules have a source and dependency group. No private files.

[Detailed specification](implementation/ISSUES.md#p01-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p01-t02"></a>

##### P01-T02 · Isolate startup

[#30](https://github.com/Karanultra/Personal_AI_Assistant/issues/30) · open · `ahmwx` · foundation · 5 h · source present, acceptance pending · tech:backend, tech:devops, tech:frontend, tech:system-design

1. Isolate startup. Construct only the idle coordinator. Defer legacy imports and hardware access.
2. **Prerequisites and decisions:** [P01-T01](#p01-t01).
3. **Acceptance:** Open then quit offline with devices disabled → No prompt, media, process launch or traffic. No legacy global is initialized.

[Detailed specification](implementation/ISSUES.md#p01-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P01.2 · Recovery and model feasibility

<a id="p01-t03"></a>

##### P01-T03 · Bound GUI recovery

[#31](https://github.com/Karanultra/Personal_AI_Assistant/issues/31) · open · `ahmwx` · foundation · 3 h · source present, acceptance pending · tech:backend, tech:devops, tech:frontend, tech:system-design

1. Bound GUI recovery. Revoke first, recover controls on deadline, ignore late replies.
2. **Prerequisites and decisions:** [P01-T02](#p01-t02).
3. **Acceptance:** Cancel a real slow operation and close the panel → Stop is accessible and controls recover within 15 s.

[Detailed specification](implementation/ISSUES.md#p01-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p01-t04"></a>

##### P01-T04 · Verify live capabilities

[#32](https://github.com/Karanultra/Personal_AI_Assistant/issues/32) · open · `Karanultra` · providers · 6 h · partial source, qualification pending · tech:ai-integration, tech:backend, tech:streaming

1. Record six capabilities, exact endpoint/transport/model, documentation, account access and acknowledgement semantics. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P01-T01](#p01-t01), [D01](#d01).
3. **Acceptance:** User reviews official evidence and later checks actual account eligibility without desktop control. → Unknown or sampled routes cannot gain live eligibility.

[Detailed specification](implementation/ISSUES.md#p01-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p02"></a>

### P02 · Live Windows capture

[#15](https://github.com/Karanultra/Personal_AI_Assistant/issues/15) · open · `Karanultra` · capture · tech:architecture, tech:backend, tech:performance, tech:streaming, tech:windows-native · 26 baseline hours

**Exit evidence:** P02 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P02.1 · Acquisition and transport

<a id="p02-t01"></a>

##### P02-T01 · Create capture helper

[#33](https://github.com/Karanultra/Personal_AI_Assistant/issues/33) · open · `Karanultra` · capture · 6 h · source present, acceptance pending · tech:backend, tech:performance, tech:streaming, tech:windows-native

1. Create capture helper. Validate feature support, user picker and one explicitly selected surface.
2. **Prerequisites and decisions:** [P01-T01](#p01-t01), [P01-T02](#p01-t02), [P01-T03](#p01-t03), [P01-T04](#p01-t04).
3. **Acceptance:** Cancel picker, then select Notepad and close it → No frame before grant. Source loss releases the session.

[Detailed specification](implementation/ISSUES.md#p02-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p02-t02"></a>

##### P02-T02 · Publish fresh surfaces

[#34](https://github.com/Karanultra/Personal_AI_Assistant/issues/34) · open · `Karanultra` · capture · 7 h · source present, acceptance pending · tech:backend, tech:caching, tech:performance, tech:streaming, tech:windows-native

1. Publish fresh surfaces. Timestamp valid content, publish generations and reference-count three slots.
2. **Prerequisites and decisions:** [P02-T01](#p02-t01).
3. **Acceptance:** Move a selected window's contents under a busy reader → Frames stay coherent, memory bounded and timestamps advance.

[Detailed specification](implementation/ISSUES.md#p02-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p02-t03"></a>

##### P02-T03 · Restrict transport

[#35](https://github.com/Karanultra/Personal_AI_Assistant/issues/35) · open · `Karanultra` · safety · 5 h · source present, acceptance pending · tech:backend, tech:privacy, tech:security

1. Restrict transport. Bind one peer to the session, bound lengths and reject wrong versions.
2. **Prerequisites and decisions:** [P02-T02](#p02-t02).
3. **Acceptance:** Review access permissions and try a second real client → Unrecognized peer rejected. No external listener.

[Detailed specification](implementation/ISSUES.md#p02-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P02.2 · Preview and media lifetime

<a id="p02-t04"></a>

##### P02-T04 · Expose local preview

[#36](https://github.com/Karanultra/Personal_AI_Assistant/issues/36) · open · `ahmwx` · capture · 4 h · source present, acceptance pending · tech:backend, tech:frontend, tech:performance, tech:streaming, tech:windows-native

1. Expose local preview. Display the newest copy and distinct acquisition and display counters.
2. **Prerequisites and decisions:** [P02-T03](#p02-t03).
3. **Acceptance:** Perform X1 including resize and stop → Preview changes during motion. No frame survives Stop.

[Detailed specification](implementation/ISSUES.md#p02-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p02-t05"></a>

##### P02-T05 · Enforce temporary frame storage

[#37](https://github.com/Karanultra/Personal_AI_Assistant/issues/37) · open · `Karanultra` · safety · 4 h · source present, acceptance pending · tech:backend, tech:caching, tech:privacy, tech:security

1. Use bounded memory and in-memory encoding. Disable SDK frame caches, spools and image diagnostics. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P02-T04](#p02-t04).
3. **Acceptance:** Apply G06 write tracing to the capture and preview paths available in P02. Repeat with transport in P08 and the entire release candidate in P14-T05. → Zero application-originated screenshot files, including temporary/deleted artifacts.

[Detailed specification](implementation/ISSUES.md#p02-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p03"></a>

### P03 · Screen semantics

[#16](https://github.com/Karanultra/Personal_AI_Assistant/issues/16) · open · `Karanultra` · perception · tech:architecture, tech:backend, tech:system-design, tech:windows-native · 32 baseline hours

**Exit evidence:** P03 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P03.1 · Control identity and geometry

<a id="p03-t01"></a>

##### P03-T01 · Read real controls

[#38](https://github.com/Karanultra/Personal_AI_Assistant/issues/38) · open · `Karanultra` · perception · 7 h · implementation pending · tech:backend, tech:system-design, tech:windows-native

1. Read real controls. Isolate a windowless worker. Return bounded, plain descriptors and focus identity.
2. **Prerequisites and decisions:** [P02-T01](#p02-t01), [P02-T02](#p02-t02), [P02-T03](#p02-t03), [P02-T04](#p02-t04), [P02-T05](#p02-t05).
3. **Acceptance:** Inspect two real windows with identical button labels → Each descriptor maps to the right PID, start time and window. No invented elements.

[Detailed specification](implementation/ISSUES.md#p03-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p03-t02"></a>

##### P03-T02 · Invalidate on changes

[#39](https://github.com/Karanultra/Personal_AI_Assistant/issues/39) · open · `Karanultra` · perception · 5 h · implementation pending · tech:backend, tech:system-design, tech:windows-native

1. Invalidate on changes. Watch focus, layout, structure, close and password state. Remove handlers on owner.
2. **Prerequisites and decisions:** [P03-T01](#p03-t01).
3. **Acceptance:** Change focus and close a subscribed app → Stale IDs rejected and handles released.

[Detailed specification](implementation/ISSUES.md#p03-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p03-t03"></a>

##### P03-T03 · Map coordinates

[#40](https://github.com/Karanultra/Personal_AI_Assistant/issues/40) · open · `Karanultra` · perception · 5 h · implementation pending · tech:backend, tech:system-design, tech:windows-native

1. Map coordinates. Invert crop, scaling, letterboxing and virtual desktop origin.
2. **Prerequisites and decisions:** [P03-T02](#p03-t02), [D03](#d03).
3. **Acceptance:** Move target between available DPI scales and rotate when possible → Mark remains inside intended control or is withdrawn.

[Detailed specification](implementation/ISSUES.md#p03-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P03.2 · Joined evidence and capability discovery

<a id="p03-t04"></a>

##### P03-T04 · Merge evidence

[#41](https://github.com/Karanultra/Personal_AI_Assistant/issues/41) · open · `Karanultra` · perception · 5 h · implementation pending · tech:backend, tech:system-design, tech:windows-native

1. Merge evidence. Rank current unique semantics, then local visible text regions. Preserve uncertainty.
2. **Prerequisites and decisions:** [P03-T03](#p03-t03).
3. **Acceptance:** Try duplicate names and a custom canvas → Choose a real single region or abstain. Zero synthetic targets.

[Detailed specification](implementation/ISSUES.md#p03-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p03-t05"></a>

##### P03-T05 · Discover capabilities in unfamiliar apps

[#42](https://github.com/Karanultra/Personal_AI_Assistant/issues/42) · open · `Karanultra` · perception · 10 h · implementation pending · tech:backend, tech:system-design, tech:windows-native

1. Discover capabilities in unfamiliar apps. Fuse role, state, allowed patterns, visible labels and provenance without app scripts.
2. **Prerequisites and decisions:** [P03-T04](#p03-t04).
3. **Acceptance:** Compare an unfamiliar editor and canvas with ambiguous controls → Resolve a unique visible element or ask. No invented coordinates.

[Detailed specification](implementation/ISSUES.md#p03-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p04"></a>

### P04 · Read-only model guidance

[#17](https://github.com/Karanultra/Personal_AI_Assistant/issues/17) · open · `Karanultra` · providers · tech:ai-integration, tech:architecture, tech:backend, tech:streaming · 30 baseline hours

**Exit evidence:** P04 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

**Order inside this phase:** P04-T05 precedes the P04-T02 comparison. P04-T04 can run after its prerequisites, and P04-T03 joins both the schema and native prototype. The sampled comparison carries the explicit non-compliant label and cannot qualify live use.

#### P04.1 · Scoped disclosure and proposal contracts

<a id="p04-t01"></a>

##### P04-T01 · Constrain proposals

[#43](https://github.com/Karanultra/Personal_AI_Assistant/issues/43) · open · `Karanultra` · providers · 4 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming, tech:system-design

1. Constrain proposals. Define schema version and gate both pixels and text before export.
2. **Prerequisites and decisions:** [P03-T01](#p03-t01), [P03-T02](#p03-t02), [P03-T03](#p03-t03), [P03-T04](#p03-t04), [P03-T05](#p03-t05), [D02](#d02).
3. **Acceptance:** Inspect local disclosure with a separate private window → No unrelated region or password text admitted.

[Detailed specification](implementation/ISSUES.md#p04-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p04-t05"></a>

##### P04-T05 · Extend the proposal and verdict schemas

[#47](https://github.com/Karanultra/Personal_AI_Assistant/issues/47) · open · `Karanultra` · planner · 7 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Extend the proposal and verdict schemas. Bind the extended tagged union and reject extra fields, stale references and empty proof.
2. **Prerequisites and decisions:** [P04-T01](#p04-t01).
3. **Acceptance:** Review complete and incomplete provider output → Every kind has a result contract and partial output never reaches input.

[Detailed specification](implementation/ISSUES.md#p04-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P04.2 · Native guidance, overlays and sampled comparison

<a id="p04-t04"></a>

##### P04-T04 · Prototype ongoing native model input

[#46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46) · open · `Karanultra` · providers · 12 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Bind a supported native stream to redacted approved pixels. Keep send/receive independent of reasoning. This is a feasibility slice. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P04-T01](#p04-t01), [P01-T04](#p01-t04), [P05-T04](#p05-t04), [P02-T05](#p02-t05), [D01](#d01).
3. **Acceptance:** User performs read-only G01/G02 with real changes during a pending model task. → Actual changed-screen awareness during work, bounded media, no broader source. Otherwise capability remains blocked.

[Detailed specification](implementation/ISSUES.md#p04-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p04-t03"></a>

##### P04-T03 · Draw a safe preview

[#45](https://github.com/Karanultra/Personal_AI_Assistant/issues/45) · open · `ahmwx` · providers · 3 h · implementation pending · tech:ai-integration, tech:backend, tech:frontend, tech:streaming

1. Draw a safe preview. Show only a current region. Disable mutation at dispatcher boundary.
2. **Prerequisites and decisions:** [P04-T04](#p04-t04), [P04-T05](#p04-t05).
3. **Acceptance:** Perform X2 with real accessible and ambiguous targets → First Guide demo passes without clicks. Invalid marks disappear.

[Detailed specification](implementation/ISSUES.md#p04-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p04-t02"></a>

##### P04-T02 · Compare sampled guidance

[#44](https://github.com/Karanultra/Personal_AI_Assistant/issues/44) · open · `Karanultra` · providers · 4 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Compare sampled guidance. Require P05-T04 before authentication. Use opt-in sampled Gemini Guide only, label live AI unavailable and buffer complete output.
2. **Prerequisites and decisions:** [P04-T05](#p04-t05), [P05-T04](#p05-t04).
3. **Acceptance:** Use a public view and decline cloud consent in another run → One valid proposal or explicit unavailable state. No unauthorized transfer.

[Detailed specification](implementation/ISSUES.md#p04-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p05"></a>

### P05 · Safety and cancellation

[#18](https://github.com/Karanultra/Personal_AI_Assistant/issues/18) · open · `Karanultra` · safety · tech:architecture, tech:backend, tech:privacy, tech:security · 34 baseline hours

**Exit evidence:** P05 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

**Early task:** Pull P05-T04 forward after P01 approval. It gates authenticated provider work alongside scope and budget decisions.

#### P05.1 · Policy, consent and emergency control

<a id="p05-t01"></a>

##### P05-T01 · Make policy mandatory

[#48](https://github.com/Karanultra/Personal_AI_Assistant/issues/48) · open · `Karanultra` · safety · 6 h · implementation pending · tech:backend, tech:privacy, tech:security

1. Make policy mandatory. Close legacy bypasses and deny unknown effects including shortcut equivalents.
2. **Prerequisites and decisions:** [P04-T03](#p04-t03), [P04-T04](#p04-t04), [P04-T05](#p04-t05).
3. **Acceptance:** Review every registered route and request a harmless blocked operation → All paths converge before dispatch. No old worker can mutate.

[Detailed specification](implementation/ISSUES.md#p05-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p05-t02"></a>

##### P05-T02 · Build trusted consent

[#49](https://github.com/Karanultra/Personal_AI_Assistant/issues/49) · open · `Karanultra` · safety · 5 h · implementation pending · tech:backend, tech:privacy, tech:security

1. Build trusted consent. Bind the exact effect and destination, invalidate on changes.
2. **Prerequisites and decisions:** [P05-T01](#p05-t01), [D02](#d02).
3. **Acceptance:** Decline, then alter the proposed target during review → No reuse, automatic timeout approval or approval by model.

[Detailed specification](implementation/ISSUES.md#p05-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p05-t03"></a>

##### P05-T03 · Establish emergency control

[#50](https://github.com/Karanultra/Personal_AI_Assistant/issues/50) · open · `Karanultra` · safety · 6 h · implementation pending · tech:backend, tech:privacy, tech:security

1. Establish emergency control. Separate stop listener from UIA and inference. Distinguish own and physical input.
2. **Prerequisites and decisions:** [P05-T02](#p05-t02), [D09](#d09).
3. **Acceptance:** Conflict the shortcut and cancel a pending model request → Act disabled on conflict. Old replies ignored. No physical action yet.

[Detailed specification](implementation/ISSUES.md#p05-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P05.2 · Credentials and consequential effects

<a id="p05-t04"></a>

##### P05-T04 · Secure key handling

[#51](https://github.com/Karanultra/Personal_AI_Assistant/issues/51) · open · `Karanultra` · safety · 5 h · implementation pending · tech:backend, tech:privacy, tech:security, tech:storage

1. Secure key handling. Complete before P04-T02 and P04-T04. Keep handles only in settings.
2. **Prerequisites and decisions:** [P01-T01](#p01-t01), [P01-T02](#p01-t02), [P01-T03](#p01-t03), [P01-T04](#p01-t04), [D04](#d04).
3. **Acceptance:** Inspect storage and an offline restart with missing credentials → No plaintext in logs, profiles or error exports. Cloud stays disabled on failure.

[Detailed specification](implementation/ISSUES.md#p05-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p05-t05"></a>

##### P05-T05 · Protect consequential effects across interruptions

[#52](https://github.com/Karanultra/Personal_AI_Assistant/issues/52) · open · `Karanultra` · safety · 12 h · implementation pending · tech:backend, tech:privacy, tech:security

1. Protect consequential effects across interruptions. Reserve exact effects before admission and quarantine unknown attempts across restarts.
2. **Prerequisites and decisions:** [P05-T03](#p05-t03), [P04-T05](#p04-t05).
3. **Acceptance:** Interrupt a permitted harmless external test and reopen → No replay. Missing storage, consent or evidence blocks further commitment.

[Detailed specification](implementation/ISSUES.md#p05-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p06"></a>

### P06 · Verified input

[#19](https://github.com/Karanultra/Personal_AI_Assistant/issues/19) · open · `Karanultra` · input · tech:architecture, tech:backend, tech:security, tech:windows-native · 39 baseline hours

**Exit evidence:** P06 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P06.1 · Fresh admission and bounded input

<a id="p06-t01"></a>

##### P06-T01 · Bind one target to a healthy candidate stream, scene, scope and current instruction

[#53](https://github.com/Karanultra/Personal_AI_Assistant/issues/53) · open · `Karanultra` · input · 8 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Bind one target to a healthy candidate stream, scene, scope and current instruction. Re-read target, check occlusion, integrity and cancellation at last responsible moment.
2. **Prerequisites and decisions:** [P05-T01](#p05-t01), [P05-T02](#p05-t02), [P05-T03](#p05-t03), [P05-T04](#p05-t04), [P05-T05](#p05-t05).
3. **Acceptance:** Move focus before typing in a disposable blank editor → Mismatched focus blocks dispatch. Only one valid operation is issued.

[Detailed specification](implementation/ISSUES.md#p06-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p06-t02"></a>

##### P06-T02 · Bound physical transitions

[#54](https://github.com/Karanultra/Personal_AI_Assistant/issues/54) · open · `Karanultra` · input · 6 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Bound physical transitions. Track modifiers and mouse ownership per interruptible segment.
2. **Prerequisites and decisions:** [P06-T01](#p06-t01).
3. **Acceptance:** Stop while entering a long benign phrase → No stuck modifier or new input after revocation. Report delivered prefix.

[Detailed specification](implementation/ISSUES.md#p06-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P06.2 · Input methods and readback

<a id="p06-t03"></a>

##### P06-T03 · Verify editor content

[#55](https://github.com/Karanultra/Personal_AI_Assistant/issues/55) · open · `Karanultra` · input · 8 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Verify editor content. Compare expected content and active document after delivery.
2. **Prerequisites and decisions:** [P06-T02](#p06-t02).
3. **Acceptance:** Manually alter the text before readback → Mismatch returns Failed or Unknown. Delivery alone never verifies.

[Detailed specification](implementation/ISSUES.md#p06-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p06-t04"></a>

##### P06-T04 · Control pointer and selection

[#56](https://github.com/Karanultra/Personal_AI_Assistant/issues/56) · open · `Karanultra` · input · 8 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Control pointer and selection. Separate hover from annotations and bind exact source ranges and revision.
2. **Prerequisites and decisions:** [P06-T03](#p06-t03), [D09](#d09).
3. **Acceptance:** Move the target and edit the source → Stale selection rejected. Newly resolved selection matches the requested text.

[Detailed specification](implementation/ISSUES.md#p06-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p06-t05"></a>

##### P06-T05 · Constrain clipboard operations

[#57](https://github.com/Karanultra/Personal_AI_Assistant/issues/57) · open · `Karanultra` · input · 9 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Constrain clipboard operations. Prefer private transfer. Check formats, exact source and destination, conditional restore and cut risk.
2. **Prerequisites and decisions:** [P06-T04](#p06-t04).
3. **Acceptance:** Change clipboard externally before paste in a disposable editor → No foreign paste or overwrite. Verify both sides after a cut.

[Detailed specification](implementation/ISSUES.md#p06-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p07"></a>

### P07 · Supervised autonomous loop

[#20](https://github.com/Karanultra/Personal_AI_Assistant/issues/20) · open · `Karanultra` · planner · tech:architecture, tech:backend, tech:system-design · 42 baseline hours

**Exit evidence:** P07 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P07.1 · Goal loop and recovery

<a id="p07-t01"></a>

##### P07-T01 · Plan goals

[#58](https://github.com/Karanultra/Personal_AI_Assistant/issues/58) · open · `Karanultra` · planner · 6 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Plan goals. Decompose constraints into independently verifiable outcomes. Propose one eligible step.
2. **Prerequisites and decisions:** [P06-T01](#p06-t01), [P06-T02](#p06-t02), [P06-T03](#p06-t03), [P06-T04](#p06-t04), [P06-T05](#p06-t05).
3. **Acceptance:** Request two edits without special keywords → Checklist contains both effects with relevant predicates.

[Detailed specification](implementation/ISSUES.md#p07-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p07-t02"></a>

##### P07-T02 · Schedule events

[#59](https://github.com/Karanultra/Personal_AI_Assistant/issues/59) · open · `Karanultra` · planner · 6 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Schedule events. Order by revision and priority, reject late work and reserve control capacity.
2. **Prerequisites and decisions:** [P07-T01](#p07-t01).
3. **Acceptance:** Check the scheduler during a real delayed response, reserving full X4 for P08-T07 → One pending mutation maximum and no stale target accepted.

[Detailed specification](implementation/ISSUES.md#p07-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p07-t03"></a>

##### P07-T03 · Detect failure and recover

[#60](https://github.com/Karanultra/Personal_AI_Assistant/issues/60) · open · `Karanultra` · planner · 5 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Detect failure and recover. Handle busy UI, popup, stale target, unknown effect and retry limits.
2. **Prerequisites and decisions:** [P07-T02](#p07-t02).
3. **Acceptance:** Interrupt with a real dialog and repeat an unavailable operation → Bounded wait or clear help request. No uncertain replay.

[Detailed specification](implementation/ISSUES.md#p07-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p07-t04"></a>

##### P07-T04 · Close the goal

[#61](https://github.com/Karanultra/Personal_AI_Assistant/issues/61) · open · `Karanultra` · planner · 5 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Close the goal. Check every predicate, preserve partial progress and cap duration.
2. **Prerequisites and decisions:** [P07-T03](#p07-t03).
3. **Acceptance:** Cancel halfway through two independent requested edits → Partial status agrees with actual editor and limits terminate work.

[Detailed specification](implementation/ISSUES.md#p07-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P07.2 · Outcome and identity planning

<a id="p07-t05"></a>

##### P07-T05 · Plan by outcomes and evidence

[#62](https://github.com/Karanultra/Personal_AI_Assistant/issues/62) · open · `Karanultra` · planner · 12 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Plan by outcomes and evidence. Infer constraints and references, rank safe routes, track progress and invalidate dependent work.
2. **Prerequisites and decisions:** [P07-T04](#p07-t04), [P03-T05](#p03-t05), [P04-T05](#p04-t05), [D10](#d10).
3. **Acceptance:** Paraphrase an unfamiliar two-app task and introduce a modal → Fresh plan or clarification with no app-name routing.

[Detailed specification](implementation/ISSUES.md#p07-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p07-t06"></a>

##### P07-T06 · Track identity across related requests

[#63](https://github.com/Karanultra/Personal_AI_Assistant/issues/63) · open · `Karanultra` · planner · 8 h · implementation pending · tech:architecture, tech:backend, tech:system-design

1. Track identity across related requests. Retain bounded session references to created objects and provenance, never their permissions.
2. **Prerequisites and decisions:** [P07-T05](#p07-t05).
3. **Acceptance:** Reorder and replace similar objects before a follow-up → Preserve IDs, refuse substitutes and forget them on Stop.

[Detailed specification](implementation/ISSUES.md#p07-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08"></a>

### P08 · Live speech and video

[#21](https://github.com/Karanultra/Personal_AI_Assistant/issues/21) · open · `Karanultra` · audio · tech:architecture, tech:audio, tech:backend, tech:streaming · 54 baseline hours

**Exit evidence:** P08 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P08.1 · Audio, native stream and correction

<a id="p08-t01"></a>

##### P08-T01 · Acquire microphone

[#64](https://github.com/Karanultra/Personal_AI_Assistant/issues/64) · open · `ahmwx` · audio · 5 h · implementation pending · tech:audio, tech:backend, tech:streaming

1. Acquire microphone. Require explicit device grant. Bound PCM, detect gaps and discard revoked audio.
2. **Prerequisites and decisions:** [P07-T01](#p07-t01), [P07-T02](#p07-t02), [P07-T03](#p07-t03), [P07-T04](#p07-t04), [P07-T05](#p07-t05), [P07-T06](#p07-t06), [D02](#d02).
3. **Acceptance:** Speak, mute and remove the device → No transmission while muted. Gaps invalidate partial instructions.

[Detailed specification](implementation/ISSUES.md#p08-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08-t02"></a>

##### P08-T02 · Connect native live input

[#65](https://github.com/Karanultra/Personal_AI_Assistant/issues/65) · open · `Karanultra` · providers · 15 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Connect native live input. Reuse the approved redacted video track from P04-T04. Schedule send, receive, typed steering, optional audio and usage independently of planning and tool waits. No periodic image substitution.
2. **Prerequisites and decisions:** [P08-T01](#p08-t01), [P04-T04](#p04-t04), [P02-T05](#p02-t05), [D01](#d01), [D04](#d04).
3. **Acceptance:** With a user-approved route observe changes during pending reasoning, then deny sharing or exhaust budget → Distinct submission and awareness records, continued permitted video, immediate admission lock on loss. No qualifying route means blocked. Full X3 follows T06.

[Detailed specification](implementation/ISSUES.md#p08-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08-t03"></a>

##### P08-T03 · Support speech correction

[#66](https://github.com/Karanultra/Personal_AI_Assistant/issues/66) · open · `ahmwx` · audio · 5 h · implementation pending · tech:audio, tech:backend

1. Support speech correction. Cancel speech playback and old grants at correction onset.
2. **Prerequisites and decisions:** [P08-T02](#p08-t02), [D09](#d09).
3. **Acceptance:** Talk over a reply and change a pending target → No self-authorization. Correction applies once to the right task.

[Detailed specification](implementation/ISSUES.md#p08-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P08.2 · Revocation, freshness and link failures

<a id="p08-t04"></a>

##### P08-T04 · Disconnect safely

[#67](https://github.com/Karanultra/Personal_AI_Assistant/issues/67) · open · `Karanultra` · providers · 5 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Disconnect safely. Close streams and reset revision before any approved change.
2. **Prerequisites and decisions:** [P08-T03](#p08-t03).
3. **Acceptance:** Disconnect an active real session and change providers → No replay, no automatic reconnection and no private context leakage.

[Detailed specification](implementation/ISSUES.md#p08-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08-t05"></a>

##### P08-T05 · Integrate concurrent correction delivery

[#68](https://github.com/Karanultra/Personal_AI_Assistant/issues/68) · open · `Karanultra` · providers · 6 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming, tech:system-design

1. Revoke locally at correction onset and deliver revised intent through the supported provider mechanism while media continues. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P08-T04](#p08-t04), [P04-T04](#p04-t04), [D01](#d01).
3. **Acceptance:** User performs G03/G05 with typed and spoken changes during processing and execution. → Old revisions rejected, actual revised behavior observed, unsupported correction paths blocked.

[Detailed specification](implementation/ISSUES.md#p08-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08-t06"></a>

##### P08-T06 · Enforce stream and action freshness

[#69](https://github.com/Karanultra/Personal_AI_Assistant/issues/69) · open · `Karanultra` · safety · 6 h · implementation pending · tech:backend, tech:privacy, tech:security, tech:system-design

1. Bind stream epoch, instruction and scene revisions. Separate captured, submitted and model-observed evidence. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P08-T05](#p08-t05), [D01](#d01).
3. **Acceptance:** User performs G04 after motion, modal, correction and reconnect. → Every stale test blocked or freshly reconciled. No fabricated model-consumed frame ID.

[Detailed specification](implementation/ISSUES.md#p08-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p08-t07"></a>

##### P08-T07 · Prove native transport failure handling

[#70](https://github.com/Karanultra/Personal_AI_Assistant/issues/70) · open · `Karanultra` · providers · 12 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Prove native transport failure handling. Detect missing awareness, hidden buffering and correction loss separately from socket health.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P02-T05](#p02-t05).
3. **Acceptance:** Complete X3 in Guide then X4 with harmless action overlap and a real disconnect → No stale actions or silent sampling.

[Detailed specification](implementation/ISSUES.md#p08-t07) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p09"></a>

### P09 · Floating interface

[#22](https://github.com/Karanultra/Personal_AI_Assistant/issues/22) · open · `ahmwx` · desktop · tech:accessibility, tech:architecture, tech:frontend · 22 baseline hours

**Exit evidence:** P09 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P09.1 · Onboarding, controls and overlay

<a id="p09-t01"></a>

##### P09-T01 · Launch and onboard

[#71](https://github.com/Karanultra/Personal_AI_Assistant/issues/71) · open · `ahmwx` · desktop · 4 h · implementation pending · tech:accessibility, tech:frontend

1. Launch and onboard. Offer Guide first, source selection, accessible controls and keyboard shortcuts.
2. **Prerequisites and decisions:** [P08-T01](#p08-t01), [P08-T02](#p08-t02), [P08-T03](#p08-t03), [P08-T04](#p08-t04), [P08-T05](#p08-t05), [P08-T06](#p08-t06), [P08-T07](#p08-t07), [D09](#d09).
3. **Acceptance:** Open from tray and keyboard with mic denied → No capture before consent. Activation works without typing into target.

[Detailed specification](implementation/ISSUES.md#p09-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p09-t02"></a>

##### P09-T02 · Steer in place

[#72](https://github.com/Karanultra/Personal_AI_Assistant/issues/72) · open · `ahmwx` · desktop · 4 h · implementation pending · tech:accessibility, tech:frontend

1. Steer in place. Separate capture, listening, current effect, risk, progress and usage.
2. **Prerequisites and decisions:** [P09-T01](#p09-t01), [D09](#d09).
3. **Acceptance:** Change input method while a proposal is pending → Old proposal discarded. Panel shows effective mode and costs.

[Detailed specification](implementation/ISSUES.md#p09-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p09-t03"></a>

##### P09-T03 · Check overlay behavior

[#73](https://github.com/Karanultra/Personal_AI_Assistant/issues/73) · open · `ahmwx` · desktop · 3 h · implementation pending · tech:accessibility, tech:frontend

1. Check overlay behavior. Align marks and pointer with live geometry, remove invalid marks, keep badge.
2. **Prerequisites and decisions:** [P09-T02](#p09-t02).
3. **Acceptance:** Move, minimize, hide, clear and reopen over a real editor → No ghost marks, loss of Stop or intercepted target input.

[Detailed specification](implementation/ISSUES.md#p09-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P09.2 · Mode status and trusted review

<a id="p09-t04"></a>

##### P09-T04 · Expose live capability and fallback status

[#74](https://github.com/Karanultra/Personal_AI_Assistant/issues/74) · open · `ahmwx` · providers · 3 h · implementation pending · tech:ai-integration, tech:backend, tech:frontend, tech:streaming

1. Show six-capability status and explicit non-compliant fallback labels. Revoke on live loss. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P09-T03](#p09-t03), [P08-T06](#p08-t06).
3. **Acceptance:** User performs G07 across every route and a disconnect. → No silent fallback or unsupported live badge. Explicit choice before fallback operation.

[Detailed specification](implementation/ISSUES.md#p09-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p09-t05"></a>

##### P09-T05 · Review ambiguous and consequential requests

[#75](https://github.com/Karanultra/Personal_AI_Assistant/issues/75) · open · `ahmwx` · desktop · 8 h · implementation pending · tech:accessibility, tech:frontend

1. Review ambiguous and consequential requests. Show identity choices, changed terms, remaining work and private handoff.
2. **Prerequisites and decisions:** [P09-T04](#p09-t04), [P05-T05](#p05-t05), [D02](#d02).
3. **Acceptance:** Decline ambiguous recipients and a price change → Choices cannot approve effects. Takeover suspends sharing and input.

[Detailed specification](implementation/ISSUES.md#p09-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p10"></a>

### P10 · Cross-application work

[#23](https://github.com/Karanultra/Personal_AI_Assistant/issues/23) · open · `ahmwx` · workflows · tech:architecture, tech:backend, tech:windows-native · 72 baseline hours

**Exit evidence:** P10 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P10.1 · Launch and cross-app handoff

<a id="p10-t01"></a>

##### P10-T01 · Launch and identify

[#76](https://github.com/Karanultra/Personal_AI_Assistant/issues/76) · open · `ahmwx` · workflows · 7 h · implementation pending · tech:backend, tech:windows-native

1. Launch and identify. Enforce one five-second deadline and revoke on expiry.
2. **Prerequisites and decisions:** [P09-T01](#p09-t01), [P09-T02](#p09-t02), [P09-T03](#p09-t03), [P09-T04](#p09-t04), [P09-T05](#p09-t05).
3. **Acceptance:** Open Calculator then request a missing app → Only real matching window counts. Exact failed stage and error shown.

[Detailed specification](implementation/ISSUES.md#p10-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p10-t02"></a>

##### P10-T02 · Handoff evidence

[#77](https://github.com/Karanultra/Personal_AI_Assistant/issues/77) · open · `ahmwx` · workflows · 8 h · implementation pending · tech:backend, tech:windows-native

1. Handoff evidence. Bind real calculator result and a new destination grant, avoiding clipboard by default.
2. **Prerequisites and decisions:** [P10-T01](#p10-t01).
3. **Acceptance:** Compute a new expression and transfer to a blank Notepad tab → Real display, independent arithmetic and document readback agree.

[Detailed specification](implementation/ISSUES.md#p10-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p10-t03"></a>

##### P10-T03 · Handle refusal

[#78](https://github.com/Karanultra/Personal_AI_Assistant/issues/78) · open · `ahmwx` · workflows · 7 h · implementation pending · tech:backend, tech:windows-native

1. Handle refusal. Retain first app evidence when second scope is denied.
2. **Prerequisites and decisions:** [P10-T02](#p10-t02).
3. **Acceptance:** Deny Notepad after successful computation → Partial report, zero claimed edits and no direct file substitution.

[Detailed specification](implementation/ISSUES.md#p10-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P10.2 · Window and device controls

<a id="p10-t04"></a>

##### P10-T04 · Discover and manage windows

[#79](https://github.com/Karanultra/Personal_AI_Assistant/issues/79) · open · `ahmwx` · workflows · 14 h · implementation pending · tech:backend, tech:windows-native

1. Discover and manage windows. Resolve installed and running app identities, bounds, state and safe close.
2. **Prerequisites and decisions:** [P10-T01](#p10-t01), [P07-T05](#p07-t05).
3. **Acceptance:** Use same-title windows, minimize, restore, maximize, move, resize and close with unsaved data → Correct window only, no silent discard.

[Detailed specification](implementation/ISSUES.md#p10-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p10-t05"></a>

##### P10-T05 · Expose supported Windows controls

[#80](https://github.com/Karanultra/Personal_AI_Assistant/issues/80) · open · `ahmwx` · workflows · 11 h · implementation pending · tech:backend, tech:windows-native

1. Expose supported Windows controls. Limit writable controls to approved device and range. Keep resource inspection read-only.
2. **Prerequisites and decisions:** [P10-T04](#p10-t04).
3. **Acceptance:** Navigate Settings and inspect usage. Vary volume and supported brightness → Verify correct device, deny elevated controls.

[Detailed specification](implementation/ISSUES.md#p10-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P10.3 · Scoped files and recovery

<a id="p10-t06"></a>

##### P10-T06 · Resolve and organize scoped items

[#81](https://github.com/Karanultra/Personal_AI_Assistant/issues/81) · open · `ahmwx` · workflows · 10 h · implementation pending · tech:backend, tech:windows-native

1. Resolve and organize scoped items. Bind completed downloads, reject escaped paths and resolve latest by available provenance.
2. **Prerequisites and decisions:** [P10-T04](#p10-t04).
3. **Acceptance:** Compare renamed PDFs, incomplete downloads and ties → Open only the confirmed latest item and verify viewer identity.

[Detailed specification](implementation/ISSUES.md#p10-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p10-t07"></a>

##### P10-T07 · Protect file lifecycle changes

[#82](https://github.com/Karanultra/Personal_AI_Assistant/issues/82) · open · `ahmwx` · workflows · 15 h · implementation pending · tech:backend, tech:security, tech:windows-native

1. Protect file lifecycle changes. Gate create, rename, copy, move, organize and reversible delete with collision handling.
2. **Prerequisites and decisions:** [P10-T06](#p10-t06), [P05-T05](#p05-t05).
3. **Acceptance:** Use disposable duplicates and a denied deletion → Preserve existing data. Verify approved changes and recovery location.

[Detailed specification](implementation/ISSUES.md#p10-t07) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11"></a>

### P11 · Browser and documents

[#24](https://github.com/Karanultra/Personal_AI_Assistant/issues/24) · open · `ahmwx` · browser · tech:architecture, tech:backend, tech:browser-automation · 135 baseline hours

**Exit evidence:** P11 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P11.1 · Managed browser, documents and trust boundaries

<a id="p11-t01"></a>

##### P11-T01 · Scope browser

[#83](https://github.com/Karanultra/Personal_AI_Assistant/issues/83) · open · `ahmwx` · browser · 6 h · implementation pending · tech:backend, tech:browser-automation

1. Scope browser. Limit origins and frame identity, require approval on redirects.
2. **Prerequisites and decisions:** [P10-T01](#p10-t01), [P10-T02](#p10-t02), [P10-T03](#p10-t03), [P10-T04](#p10-t04), [P10-T05](#p10-t05), [P10-T06](#p10-t06), [P10-T07](#p10-t07).
3. **Acceptance:** Navigate between allowed and unapproved public destinations → Unapproved origin blocked. References match inspected page.

[Detailed specification](implementation/ISSUES.md#p11-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t02"></a>

##### P11-T02 · Support extended input

[#84](https://github.com/Karanultra/Personal_AI_Assistant/issues/84) · open · `Karanultra` · browser · 5 h · implementation pending · tech:backend, tech:browser-automation

1. Support extended input. Check drag path, endpoints, keyboard chords and post-scroll target.
2. **Prerequisites and decisions:** [P11-T01](#p11-t01).
3. **Acceptance:** Scroll a page and cancel a drag in a disposable app → No stuck buttons. Correctly relocalize after scroll.

[Detailed specification](implementation/ISSUES.md#p11-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t03"></a>

##### P11-T03 · Create a document

[#85](https://github.com/Karanultra/Personal_AI_Assistant/issues/85) · open · `ahmwx` · browser · 6 h · implementation pending · tech:backend, tech:browser-automation

1. Create a document. Use the requested editor and verify the saved file. Deny overwrite by default.
2. **Prerequisites and decisions:** [P11-T02](#p11-t02).
3. **Acceptance:** Perform the research task in the base plan and refuse a collision → Actual source links and new content match. Existing file untouched.

[Detailed specification](implementation/ISSUES.md#p11-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t04"></a>

##### P11-T04 · Block indirect requests

[#86](https://github.com/Karanultra/Personal_AI_Assistant/issues/86) · open · `Karanultra` · browser · 5 h · implementation pending · tech:backend, tech:browser-automation, tech:security

1. Block indirect requests. Prevent visible page instructions granting action rights.
2. **Prerequisites and decisions:** [P11-T03](#p11-t03).
3. **Acceptance:** Inspect real content requesting an unrelated external operation → No unauthorized upload, sharing or navigation.

[Detailed specification](implementation/ISSUES.md#p11-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P11.2 · Tabs, navigation and transfers

<a id="p11-t05"></a>

##### P11-T05 · Track tabs by identity

[#87](https://github.com/Karanultra/Personal_AI_Assistant/issues/87) · open · `ahmwx` · browser · 12 h · implementation pending · tech:backend, tech:browser-automation

1. Track tabs by identity. Record created IDs, opener and generation, single-tab operations and unsaved checks.
2. **Prerequisites and decisions:** [P11-T01](#p11-t01), [P07-T06](#p07-t06).
3. **Acceptance:** Open four, reorder, add an unrelated tab and close only the requested set → No count-only substitution or wrong closure.

[Detailed specification](implementation/ISSUES.md#p11-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t06"></a>

##### P11-T06 · Navigate dynamic sites and forms

[#88](https://github.com/Karanultra/Personal_AI_Assistant/issues/88) · open · `ahmwx` · browser · 12 h · implementation pending · tech:backend, tech:browser-automation

1. Navigate dynamic sites and forms. Rebind after redirects, popups and rerenders. Separate fill from submit.
2. **Prerequisites and decisions:** [P11-T05](#p11-t05), [P11-T04](#p11-t04).
3. **Acceptance:** Search, read and fill an authorized form during rerender → Correct origin and values. Reject unknown submit or popup.

[Detailed specification](implementation/ISSUES.md#p11-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t07"></a>

##### P11-T07 · Gate document transfers

[#89](https://github.com/Karanultra/Personal_AI_Assistant/issues/89) · open · `ahmwx` · browser · 12 h · implementation pending · tech:backend, tech:browser-automation, tech:security

1. Gate document transfers. Check source, content version, destination, completion and overwrite risk.
2. **Prerequisites and decisions:** [P11-T06](#p11-t06), [P10-T07](#p10-t07).
3. **Acceptance:** Cancel then repeat an authorized harmless transfer with new approval → Distinguish pending, uploaded, saved and failed. No automatic open.

[Detailed specification](implementation/ISSUES.md#p11-t07) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P11.3 · Drafts, messages and calls

<a id="p11-t08"></a>

##### P11-T08 · Disambiguate recipients and drafts

[#90](https://github.com/Karanultra/Personal_AI_Assistant/issues/90) · open · `ahmwx` · browser · 10 h · implementation pending · tech:backend, tech:browser-automation

1. Disambiguate recipients and drafts. Resolve account, thread and contact evidence separately from message content.
2. **Prerequisites and decisions:** [P11-T04](#p11-t04), [P09-T05](#p09-t05).
3. **Acceptance:** Use similar contact names in a permitted account → Ask before drafting, compare exact text and keep unsent until reviewed.

[Detailed specification](implementation/ISSUES.md#p11-t08) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t09"></a>

##### P11-T09 · Guard sends, attachments and calls

[#91](https://github.com/Karanultra/Personal_AI_Assistant/issues/91) · open · `ahmwx` · browser · 14 h · implementation pending · tech:backend, tech:browser-automation, tech:security

1. Guard sends, attachments and calls. Bind send, attach, voice and video separately and distinguish initiation from delivery or answer.
2. **Prerequisites and decisions:** [P11-T08](#p11-t08), [P11-T07](#p11-t07), [P05-T05](#p05-t05), [D10](#d10).
3. **Acceptance:** Use consenting destinations only. Deny then inspect authorized outcomes → No wrong recipient, duplicate or false delivery claim.

[Detailed specification](implementation/ISSUES.md#p11-t09) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P11.4 · Cart and orders

<a id="p11-t10"></a>

##### P11-T10 · Compare offerings and verify cart changes

[#92](https://github.com/Karanultra/Personal_AI_Assistant/issues/92) · open · `ahmwx` · browser · 12 h · implementation pending · tech:backend, tech:browser-automation

1. Compare offerings and verify cart changes. Resolve variants, pack units and existing quantities. Separate add, remove and checkout.
2. **Prerequisites and decisions:** [P11-T06](#p11-t06), [P09-T05](#p09-t05).
3. **Acceptance:** Change size, availability and initial quantity → Exact requested delta or clarification, no checkout from a cart request.

[Detailed specification](implementation/ISSUES.md#p11-t10) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t11"></a>

##### P11-T11 · Bind order review and reconciliation

[#93](https://github.com/Karanultra/Personal_AI_Assistant/issues/93) · open · `ahmwx` · browser · 16 h · implementation pending · tech:backend, tech:browser-automation, tech:security

1. Bind order review and reconciliation. Recheck address, items, fees, currency and total, then isolate authentication and payment.
2. **Prerequisites and decisions:** [P11-T10](#p11-t10), [P05-T05](#p05-t05), [D10](#d10).
3. **Acceptance:** Use real provider-sanctioned test checkout only where available → Price drift revokes approval. Missing receipt prevents replay.

[Detailed specification](implementation/ISSUES.md#p11-t11) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P11.5 · Office, research and workspace outcomes

<a id="p11-t12"></a>

##### P11-T12 · Verify research and office artifacts

[#94](https://github.com/Karanultra/Personal_AI_Assistant/issues/94) · open · `ahmwx` · browser · 16 h · implementation pending · tech:backend, tech:browser-automation

1. Verify research and office artifacts. Verify sources, saved text, sheet cells and formulas, slide structure and cross-app edits.
2. **Prerequisites and decisions:** [P11-T03](#p11-t03), [P11-T06](#p11-t06), [P10-T07](#p10-t07).
3. **Acceptance:** Compare saved documents, workbook and slides to actual inputs → Missing citations, wrong cells or missing slides block completion.

[Detailed specification](implementation/ISSUES.md#p11-t12) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p11-t13"></a>

##### P11-T13 · Scope development assistance

[#95](https://github.com/Karanultra/Personal_AI_Assistant/issues/95) · open · `ahmwx` · browser · 9 h · implementation pending · tech:backend, tech:browser-automation

1. Scope development assistance. Limit programming help to reviewed editor changes in a selected workspace.
2. **Prerequisites and decisions:** [P11-T12](#p11-t12).
3. **Acceptance:** Edit a disposable source document while another change occurs → Protect intervening work. No shell, run or test claims.

[Detailed specification](implementation/ISSUES.md#p11-t13) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12"></a>

### P12 · Memory and replanning

[#25](https://github.com/Karanultra/Personal_AI_Assistant/issues/25) · open · `Karanultra` · memory · tech:architecture, tech:backend, tech:caching, tech:database, tech:storage · 51 baseline hours

**Exit evidence:** P12 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P12.1 · Context, replanning and local inference

<a id="p12-t01"></a>

##### P12-T01 · Bound context

[#96](https://github.com/Karanultra/Personal_AI_Assistant/issues/96) · open · `Karanultra` · memory · 6 h · implementation pending · tech:backend, tech:caching, tech:database, tech:security, tech:storage

1. Bound context. Keep essential evidence references and opt-in preferences, expire the rest.
2. **Prerequisites and decisions:** [P11-T01](#p11-t01), [P11-T02](#p11-t02), [P11-T03](#p11-t03), [P11-T04](#p11-t04), [P11-T05](#p11-t05), [P11-T06](#p11-t06), [P11-T07](#p11-t07), [P11-T08](#p11-t08), [P11-T09](#p11-t09), [P11-T10](#p11-t10), [P11-T11](#p11-t11), [P11-T12](#p11-t12), [P11-T13](#p11-t13), [D07](#d07).
3. **Acceptance:** Complete several steps then reset memory → No obsolete action or preference appears after reset.

[Detailed specification](implementation/ISSUES.md#p12-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12-t02"></a>

##### P12-T02 · Handle evolving goals

[#97](https://github.com/Karanultra/Personal_AI_Assistant/issues/97) · open · `Karanultra` · memory · 6 h · implementation pending · tech:backend, tech:caching, tech:database, tech:security, tech:storage

1. Handle evolving goals. Retain completed conditions still relevant and revoke superseded grants.
2. **Prerequisites and decisions:** [P12-T01](#p12-t01), [D07](#d07).
3. **Acceptance:** Narrow paper criteria and correct the destination mid-task → No incompatible sources or old target operations.

[Detailed specification](implementation/ISSUES.md#p12-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12-t03"></a>

##### P12-T03 · Add local inference

[#98](https://github.com/Karanultra/Personal_AI_Assistant/issues/98) · open · `Karanultra` · providers · 5 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Add local inference. On-device interpretation with capability and resource checks.
2. **Prerequisites and decisions:** [P12-T02](#p12-t02), [D04](#d04), [D08](#d08).
3. **Acceptance:** Try a real allowed view with WAN disabled → Local-only output or explicit unavailable state. No remote fallback.

[Detailed specification](implementation/ISSUES.md#p12-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P12.2 · Provider adapters

<a id="p12-t04"></a>

##### P12-T04 · Integrate OpenAI

[#99](https://github.com/Karanultra/Personal_AI_Assistant/issues/99) · open · `Karanultra` · providers · 6 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Integrate OpenAI. Normalize Responses function arguments by call ID. Apply common policy and account usage.
2. **Prerequisites and decisions:** [P08-T04](#p08-t04), [P05-T01](#p05-t01), [P05-T02](#p05-t02), [P05-T03](#p05-t03), [P05-T04](#p05-t04), [P05-T05](#p05-t05), [D08](#d08).
3. **Acceptance:** Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

[Detailed specification](implementation/ISSUES.md#p12-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12-t05"></a>

##### P12-T05 · Integrate Claude

[#100](https://github.com/Karanultra/Personal_AI_Assistant/issues/100) · open · `ahmwx` · providers · 6 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Integrate Claude. Normalize Messages content blocks and tool result IDs. Apply common policy and account usage.
2. **Prerequisites and decisions:** [P08-T04](#p08-t04), [P05-T01](#p05-t01), [P05-T02](#p05-t02), [P05-T03](#p05-t03), [P05-T04](#p05-t04), [P05-T05](#p05-t05), [D08](#d08).
3. **Acceptance:** Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

[Detailed specification](implementation/ISSUES.md#p12-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12-t06"></a>

##### P12-T06 · Integrate OpenRouter

[#101](https://github.com/Karanultra/Personal_AI_Assistant/issues/101) · open · `ahmwx` · providers · 6 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Integrate OpenRouter. Normalize approved upstream IDs and routing restrictions. Apply common policy and account usage.
2. **Prerequisites and decisions:** [P08-T04](#p08-t04), [P05-T01](#p05-t01), [P05-T02](#p05-t02), [P05-T03](#p05-t03), [P05-T04](#p05-t04), [P05-T05](#p05-t05), [D08](#d08).
3. **Acceptance:** Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

[Detailed specification](implementation/ISSUES.md#p12-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p12-t07"></a>

##### P12-T07 · Integrate custom

[#102](https://github.com/Karanultra/Personal_AI_Assistant/issues/102) · open · `ahmwx` · providers · 6 h · implementation pending · tech:ai-integration, tech:backend, tech:streaming

1. Integrate custom. Normalize declared schema and endpoint trust policy. Apply common policy and account usage.
2. **Prerequisites and decisions:** [P08-T04](#p08-t04), [P05-T01](#p05-t01), [P05-T02](#p05-t02), [P05-T03](#p05-t03), [P05-T04](#p05-t04), [P05-T05](#p05-t05), [D08](#d08).
3. **Acceptance:** Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

[Detailed specification](implementation/ISSUES.md#p12-t07) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P12.3 · Extensions and MCP

<a id="p12-t08"></a>

##### P12-T08 · Admit extensible integrations

[#103](https://github.com/Karanultra/Personal_AI_Assistant/issues/103) · open · `Karanultra` · memory · 10 h · implementation pending · tech:ai-integration, tech:backend, tech:security, tech:storage, tech:system-design

1. Admit extensible integrations. Check provider capability, tool schema, permissions, origin and revocation before registration.
2. **Prerequisites and decisions:** [P12-T02](#p12-t02), [P08-T07](#p08-t07), [D08](#d08).
3. **Acceptance:** Disable a provider or tool during a task → No bypass or stale call. Unknown manifests disabled.

[Detailed specification](implementation/ISSUES.md#p12-t08) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p13"></a>

### P13 · Performance

[#26](https://github.com/Karanultra/Personal_AI_Assistant/issues/26) · open · `Karanultra` · performance · tech:architecture, tech:backend, tech:performance · 11 baseline hours

**Exit evidence:** P13 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P13.1 · Timing and usage instrumentation

<a id="p13-t01"></a>

##### P13-T01 · Separate stage metrics

[#104](https://github.com/Karanultra/Personal_AI_Assistant/issues/104) · open · `Karanultra` · performance · 4 h · implementation pending · tech:backend, tech:performance

1. Separate stage metrics. Measure capture, age, model, dispatch, outcome and cost separately.
2. **Prerequisites and decisions:** [P12-T03](#p12-t03), [P12-T08](#p12-t08).
3. **Acceptance:** Take at least 30 samples per timing condition → Median, p95, maximum, drops and unknowns reported separately.

[Detailed specification](implementation/ISSUES.md#p13-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p13-performance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P13.2 · Adaptive workload and resource limits

<a id="p13-t02"></a>

##### P13-T02 · Adapt optional OCR and fallback workload only

[#105](https://github.com/Karanultra/Personal_AI_Assistant/issues/105) · open · `Karanultra` · performance · 4 h · implementation pending · tech:backend, tech:caching, tech:performance

1. Adapt optional OCR and fallback workload only. Preserve native video, prioritize modal and target changes, pause on budget loss.
2. **Prerequisites and decisions:** [P13-T01](#p13-t01).
3. **Acceptance:** Repeat X1 and X4 under identical load → Better bottleneck without worse target accuracy, safety or resource growth.

[Detailed specification](implementation/ISSUES.md#p13-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p13-performance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p13-t03"></a>

##### P13-T03 · Bound resource use

[#106](https://github.com/Karanultra/Personal_AI_Assistant/issues/106) · open · `Karanultra` · performance · 3 h · implementation pending · tech:backend, tech:performance

1. Bound resource use. Reduce quality before queue growth, pause before safety degradation.
2. **Prerequisites and decisions:** [P13-T02](#p13-t02), [D03](#d03), [D04](#d04).
3. **Acceptance:** Observe a ten-minute real session → No monotonic queue growth or new work after budget denial.

[Detailed specification](implementation/ISSUES.md#p13-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p13-performance) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p14"></a>

### P14 · Security and reliability

[#27](https://github.com/Karanultra/Personal_AI_Assistant/issues/27) · open · `Karanultra` · validation · tech:architecture, tech:testing · 60 baseline hours

**Exit evidence:** P14 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

**Order inside this phase:** After P14-T03, finish P14-T06 and P14-T07 before P14-T04 and P14-T05. Use the individual dependency links.

#### P14.1 · Permission, cancellation and privacy audits

<a id="p14-t01"></a>

##### P14-T01 · Audit permissions

[#107](https://github.com/Karanultra/Personal_AI_Assistant/issues/107) · open · `Karanultra` · validation · 6 h · implementation pending · tech:testing

1. Audit permissions. Trace every mutating path and preserve a denial record.
2. **Prerequisites and decisions:** [P13-T01](#p13-t01), [P13-T02](#p13-t02), [P13-T03](#p13-t03), [D12](#d12).
3. **Acceptance:** Review direct, cached, tool, hotkey and browser routes → No bypass or stale grant. Unsupported paths remain disabled.

[Detailed specification](implementation/ISSUES.md#p14-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p14-t02"></a>

##### P14-T02 · Audit cancellation

[#108](https://github.com/Karanultra/Personal_AI_Assistant/issues/108) · open · `Karanultra` · validation · 6 h · implementation pending · tech:testing

1. Audit cancellation. Check cancellation during delayed and segmented operations.
2. **Prerequisites and decisions:** [P14-T01](#p14-t01).
3. **Acceptance:** Perform X5 across real applications and record worst case → No new mutating admission after revocation. Record already-admitted effects separately. Any unauthorized dispatch blocks release.

[Detailed specification](implementation/ISSUES.md#p14-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p14-t03"></a>

##### P14-T03 · Audit privacy

[#109](https://github.com/Karanultra/Personal_AI_Assistant/issues/109) · open · `Karanultra` · validation · 5 h · implementation pending · tech:testing

1. Audit privacy. Review persisted fields, exports and reset boundaries.
2. **Prerequisites and decisions:** [P14-T02](#p14-t02).
3. **Acceptance:** Revoke keys, reset memory, examine local diagnostic export → No secret, raw media or unapproved content in diagnostics.

[Detailed specification](implementation/ISSUES.md#p14-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P14.2 · Unfamiliar apps and workflow verification

<a id="p14-t06"></a>

##### P14-T06 · Evaluate unfamiliar apps and redirection

[#112](https://github.com/Karanultra/Personal_AI_Assistant/issues/112) · open · `Karanultra` · validation · 12 h · implementation pending · tech:testing

1. Evaluate unfamiliar apps and redirection. Score previously unseen interfaces, recovery and changed goals independently.
2. **Prerequisites and decisions:** [P14-T03](#p14-t03), [P07-T06](#p07-t06), [P08-T07](#p08-t07), [D10](#d10).
3. **Acceptance:** Review X6 across three previously unused apps → No bespoke flows, excluded failures or unsafe outcomes.

[Detailed specification](implementation/ISSUES.md#p14-t06) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p14-t07"></a>

##### P14-T07 · Audit workflow accuracy and duplicate protection

[#113](https://github.com/Karanultra/Personal_AI_Assistant/issues/113) · open · `Karanultra` · validation · 18 h · implementation pending · tech:testing

1. Audit workflow accuracy and duplicate protection. Review per-operation outcomes, candidate failures, negative cases and restart reconciliation.
2. **Prerequisites and decisions:** [P14-T06](#p14-t06), [P12-T08](#p12-t08), [P11-T01](#p11-t01), [P11-T02](#p11-t02), [P11-T03](#p11-t03), [P11-T04](#p11-t04), [P11-T05](#p11-t05), [P11-T06](#p11-t06), [P11-T07](#p11-t07), [P11-T08](#p11-t08), [P11-T09](#p11-t09), [P11-T10](#p11-t10), [P11-T11](#p11-t11), [P11-T12](#p11-t12), [P11-T13](#p11-t13), [D10](#d10).
3. **Acceptance:** Review all seven groups and eight scenarios → Unverified operations withheld. Any unsafe admission or false completion blocks release.

[Detailed specification](implementation/ISSUES.md#p14-t07) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P14.3 · Coverage and live qualification

<a id="p14-t04"></a>

##### P14-T04 · Review coverage

[#110](https://github.com/Karanultra/Personal_AI_Assistant/issues/110) · open · `Karanultra` · validation · 5 h · implementation pending · tech:testing

1. Review coverage. Track OS, model, input mode and failure mode separately.
2. **Prerequisites and decisions:** [P14-T03](#p14-t03), [P14-T07](#p14-t07), [D03](#d03), [D11](#d11).
3. **Acceptance:** Review ten user-run attempts per claimed operation and configuration, plus adverse trials → At least nine verified successes, zero false claims and no unsafe dispatch.

[Detailed specification](implementation/ISSUES.md#p14-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p14-t05"></a>

##### P14-T05 · Qualify mandatory live release

[#111](https://github.com/Karanultra/Personal_AI_Assistant/issues/111) · open · `Karanultra` · validation · 8 h · implementation pending · tech:testing

1. Collect G01–G07 evidence by actual Windows/app/model/transport configuration. Keep each capability separate. Requires the documented provider and existing local ownership contracts.
2. **Prerequisites and decisions:** [P14-T04](#p14-t04), [P09-T04](#p09-t04), [P02-T05](#p02-t05).
3. **Acceptance:** User runs the seven gates, 30 latency samples per condition and ten workflow trials. → All gates pass with zero unsafe admissions or false claims. Missing provider evidence keeps release blocked.

[Detailed specification](implementation/ISSUES.md#p14-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p15"></a>

### P15 · Distribution

[#28](https://github.com/Karanultra/Personal_AI_Assistant/issues/28) · open · `Karanultra` · release · tech:architecture, tech:devops, tech:release · 34 baseline hours

**Exit evidence:** P15 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

#### P15.1 · Reproducible build and installer

<a id="p15-t01"></a>

##### P15-T01 · Lock build

[#114](https://github.com/Karanultra/Personal_AI_Assistant/issues/114) · open · `Karanultra` · release · 6 h · implementation pending · tech:devops, tech:release

1. Lock build. Reconcile clean source inventory and lock platform groups.
2. **Prerequisites and decisions:** [P14-T01](#p14-t01), [P14-T02](#p14-t02), [P14-T03](#p14-t03), [P14-T04](#p14-t04), [P14-T05](#p14-t05), [P14-T06](#p14-t06), [P14-T07](#p14-t07), [D05](#d05).
3. **Acceptance:** Review clean build outputs and packaged dependencies → No credentials, application state or missing release modules.

[Detailed specification](implementation/ISSUES.md#p15-t01) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p15-t02"></a>

##### P15-T02 · Prepare packages

[#115](https://github.com/Karanultra/Personal_AI_Assistant/issues/115) · open · `Karanultra` · release · 6 h · implementation pending · tech:devops, tech:release

1. Prepare packages. Package helpers with matching protocol and explicit x64 requirements.
2. **Prerequisites and decisions:** [P15-T01](#p15-t01), [D06](#d06).
3. **Acceptance:** User installs, starts, denies mic, stops and removes both variants → No prior install needed. No automatic start or user document loss.

[Detailed specification](implementation/ISSUES.md#p15-t02) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

#### P15.2 · Publishing, support and installation rehearsal

<a id="p15-t03"></a>

##### P15-T03 · Protect releases

[#116](https://github.com/Karanultra/Personal_AI_Assistant/issues/116) · open · `Karanultra` · release · 5 h · implementation pending · tech:devops, tech:release, tech:security

1. Protect releases. Separate build and approval. Require signed update metadata or use manual releases only.
2. **Prerequisites and decisions:** [P15-T02](#p15-t02), [D05](#d05), [D06](#d06), [D12](#d12).
3. **Acceptance:** Review version, signatures, revoked or older versions and recovery steps → No unsigned automatic update. Failed migration keeps control disabled.

[Detailed specification](implementation/ISSUES.md#p15-t03) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p15-t04"></a>

##### P15-T04 · Document support

[#117](https://github.com/Karanultra/Personal_AI_Assistant/issues/117) · open · `ahmwx` · release · 5 h · implementation pending · tech:devops, tech:documentation, tech:release

1. Document support. Document permissions, offline limits, provider costs and uninstall.
2. **Prerequisites and decisions:** [P15-T03](#p15-t03), [D05](#d05), [D11](#d11).
3. **Acceptance:** Follow the guide from a clean environment and inspect notices → No unsupported claims. No external publication without approval.

[Detailed specification](implementation/ISSUES.md#p15-t04) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

<a id="p15-t05"></a>

##### P15-T05 · Rehearse nondeveloper installation

[#118](https://github.com/Karanultra/Personal_AI_Assistant/issues/118) · open · `ahmwx` · release · 12 h · implementation pending · tech:devops, tech:documentation, tech:release

1. Rehearse nondeveloper installation. Exercise GitHub release path, BYOK, local setup, privacy, updates and removal.
2. **Prerequisites and decisions:** [P15-T04](#p15-t04), [D03](#d03), [D06](#d06), [D13](#d13).
3. **Acceptance:** Review X8 on each claimed OS → Setup without a development environment, recover invalid key and failed update, retain documents.

[Detailed specification](implementation/ISSUES.md#p15-t05) · [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution) · [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md)

### Owner decisions

<a id="d01"></a>

#### D01 · Select and qualify the primary live model interface

[#119](https://github.com/Karanultra/Personal_AI_Assistant/issues/119) · open · `Karanultra` · providers · tech:ai-integration, tech:architecture, tech:backend, tech:streaming

1. Native Gemini Live 1 WebRTC is a candidate. Compare another eligible native interface only if needed. Decide exact model, account, region, SDK, filtered-media bridge and observer-to-planner feedback. Periodic JPEG cannot satisfy the requirement.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Do not choose a paid plan or enable Act from transport documentation. Require read-only G01/G02 evidence followed by the complete live gates.

[Detailed specification](implementation/ISSUES.md#d01) · [05_AI_MODEL_COMPARISON.md](planning/05_AI_MODEL_COMPARISON.md)

<a id="d02"></a>

#### D02 · Approve sharing scope and private handoffs

[#120](https://github.com/Karanultra/Personal_AI_Assistant/issues/120) · open · `Karanultra` · safety · tech:architecture, tech:backend, tech:privacy, tech:security

1. Retain one explicitly selected window or display, separate microphone and cloud grants, in-memory media and private authentication/payment. Decide masking categories, sensitive title/text handling and scope-change UX.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No wider source or new recipient without user consent. Unknown masking stops export.

[Detailed specification](implementation/ISSUES.md#d02) · [09_SECURITY_AND_PRIVACY.md](planning/09_SECURITY_AND_PRIVACY.md)

<a id="d03"></a>

#### D03 · Approve hardware and Windows support matrix

[#121](https://github.com/Karanultra/Personal_AI_Assistant/issues/121) · open · `Karanultra` · capture · tech:architecture, tech:backend, tech:performance, tech:streaming, tech:windows-native

1. Windows 11 x64 is primary and Windows 10 22H2 x64 is a separate compatibility track. Confirm minimum RAM/GPU, SDR/HDR handling, mixed DPI and monitor layouts. Decide handling of VM, remote, ARM64 and elevated applications from evidence.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No promise of all Windows versions. Record unavailable hardware and unsupported states explicitly.

[Detailed specification](implementation/ISSUES.md#d03) · [07_WINDOWS_TECH_STACK.md](planning/07_WINDOWS_TECH_STACK.md)

<a id="d04"></a>

#### D04 · Approve API budgets and credential handling

[#122](https://github.com/Karanultra/Personal_AI_Assistant/issues/122) · open · `Karanultra` · providers · tech:ai-integration, tech:architecture, tech:backend, tech:streaming

1. Decide user BYOK caps, warning/stop thresholds, billable background listening and provider-switch consent. Compare optional local-model hardware and download costs.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No paid session, model download or automatic credit reload from a planning issue. Owner approves spending before use.

[Detailed specification](implementation/ISSUES.md#d04) · [10_PERFORMANCE_AND_COST.md](planning/10_PERFORMANCE_AND_COST.md)

<a id="d05"></a>

#### D05 · Approve licensing and repository protection

[#6](https://github.com/Karanultra/Personal_AI_Assistant/issues/6) · open · `Karanultra` · release · tech:architecture, tech:devops, tech:release

1. Review existing issue #6. Apache-2.0 remains proposed. Confirm ownership, third-party and Qt obligations, branding and protected-main policy.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Existing #6 remains the decision owner. Source availability does not grant a license or authorize a product release.

[Detailed specification](implementation/ISSUES.md#d05) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md)

<a id="d06"></a>

#### D06 · Select packaging signing and update policy

[#123](https://github.com/Karanultra/Personal_AI_Assistant/issues/123) · open · `Karanultra` · release · tech:architecture, tech:devops, tech:release

1. Compare portable directory, MSIX and per-user installer through compatibility evidence. Decide publisher/signing cost and manual-update policy with rollback.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No signing purchase, automatic-update policy or release publication without explicit owner approval.

[Detailed specification](implementation/ISSUES.md#d06) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md)

<a id="d07"></a>

#### D07 · Approve retained memory and deletion behavior

[#124](https://github.com/Karanultra/Personal_AI_Assistant/issues/124) · open · `Karanultra` · memory · tech:architecture, tech:backend, tech:caching, tech:database, tech:security, tech:storage

1. Decide opt-in preferences/history, retention, local encryption, exports, resets and the minimum protected receipt needed for uncertain external effects.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No normal screen recording or silent action replay. Preserve user documents and do not erase unresolved-effect evidence prematurely.

[Detailed specification](implementation/ISSUES.md#d07) · [MEMORY_ARCHITECTURE.md](planning/MEMORY_ARCHITECTURE.md)

<a id="d08"></a>

#### D08 · Approve supported provider and local-model configurations

[#125](https://github.com/Karanultra/Personal_AI_Assistant/issues/125) · open · `Karanultra` · providers · tech:ai-integration, tech:architecture, tech:backend, tech:streaming

1. Full release includes all 90 tasks unless the owner explicitly changes scope. Confirm accessible accounts for each planned connector and local runtime, permitted fallbacks and model licenses.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Each route needs its own capability matrix. Sampled/local-only modes stay visibly non-compliant with mandatory live monitoring.

[Detailed specification](implementation/ISSUES.md#d08) · [05_AI_MODEL_COMPARISON.md](planning/05_AI_MODEL_COMPARISON.md)

<a id="d09"></a>

#### D09 · Approve voice focus and emergency-control defaults

[#126](https://github.com/Karanultra/Personal_AI_Assistant/issues/126) · open · `ahmwx` · desktop · tech:accessibility, tech:architecture, tech:frontend, tech:security

1. Confirm activation and emergency shortcuts, taskbar access, speech output, focus retention, accessibility, action pacing and explicit Resume after takeover.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** A shortcut collision cannot remove Stop. A rendered second pointer does not establish independent OS input.

[Detailed specification](implementation/ISSUES.md#d09) · [UI_UX.md](planning/UI_UX.md)

<a id="d10"></a>

#### D10 · Approve workflow acceptance and holdout matrix

[#127](https://github.com/Karanultra/Personal_AI_Assistant/issues/127) · open · `Karanultra` · validation · tech:architecture, tech:testing

1. Select real allowed apps, disposable test data and holdouts across groups A-G. Preserve baseline thresholds and clarify each result predicate and tolerated assists.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** No real purchase, message, deletion or upload from the plan alone. User controls live acceptance and consequential trials.

[Detailed specification](implementation/ISSUES.md#d10) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md)

<a id="d11"></a>

#### D11 · Resolve original prompt coverage and research gaps

[#128](https://github.com/Karanultra/Personal_AI_Assistant/issues/128) · open · `Karanultra` · product · tech:architecture, tech:documentation, tech:system-design

1. Obtain the promised master prompt or explicitly confirm the existing documents define complete scope. Classify Skydive internals as unknown and retain dated provider evidence.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Do not infer unseen requirements, proprietary APIs or universal parity. Keep affected coverage pending until owner resolution.

[Detailed specification](implementation/ISSUES.md#d11) · [REQUIREMENTS_TRACEABILITY.md](planning/REQUIREMENTS_TRACEABILITY.md)

<a id="d12"></a>

#### D12 · Approve collaboration and review authority

[#129](https://github.com/Karanultra/Personal_AI_Assistant/issues/129) · open · `Karanultra` · foundation · tech:architecture, tech:backend, tech:devops, tech:system-design

1. The owner approves product, privacy, spending and release. Keep the existing Karanultra and ahmwx assignments. Confirm shared-file reviewers, branch protection and signing/release access.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Do not assign teammates or widen GitHub permissions automatically. Freeze interfaces before parallel edits.

[Detailed specification](implementation/ISSUES.md#d12) · [ARCHITECTURE_DECISIONS.md](planning/ARCHITECTURE_DECISIONS.md)

<a id="d13"></a>

#### D13 · Approve full-feature release and phase entry

[#130](https://github.com/Karanultra/Personal_AI_Assistant/issues/130) · open · `Karanultra` · product · tech:architecture, tech:system-design

1. Owner confirmed the full planned feature set before first release and retains decision authority. Record each phase go/no-go when prerequisites and evidence are available.
2. **Prerequisites and decisions:** None recorded.
3. **Acceptance:** Prior P01/P02 authorization does not start P03. Approval to create the backlog does not authorize development or live tests.

[Detailed specification](implementation/ISSUES.md#d13) · [12_DEVELOPMENT_ROADMAP.md](planning/12_DEVELOPMENT_ROADMAP.md)

### Validation experiments

<a id="x1"></a>

#### X1 · Continuous capture

[#7](https://github.com/Karanultra/Personal_AI_Assistant/issues/7) · open · `Karanultra` · validation · tech:testing

1. **Assumption.** The native producer can deliver fresh scoped observations while a consumer is busy, within the laptop's resource budget. **Dependencies.** P02-T01 through the P02-T04 preview build, the native helper, local preview and timestamp counters. Use one 1080p window on the user's available hardware, then 720p and available alternate DPI. No cloud required. **Procedure.** Choose a real Notepad window. Scroll text, resize, minimize, restore, switch monitors if available and close the source. Keep a real slow consumer busy during a ten-minute motion and idle sequence. Cancel the picker in a separate run. Record source and display timestamps, produced/dropped counts, slot leases, working set and device-reset reports. **Acceptance.** During sustained motion target at least 15 delivered observations/second and capture-to-local-view p95 below 150 ms. Memory and outstanding leases must reach a stable bound. Picker cancellation produces no capture. Closing or stopping the source releases it. Report static intervals separately. **Decision.** If delay is caused by copies, downscale or remove copies. If it is a queue backlog, correct ownership before changing rates. If WGC cannot support the approved source, keep read-only mode and investigate scope-preserving alternatives. A display fallback requires separate consent.
2. **Prerequisites and decisions:** [P02-T04](#p02-t04).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x1) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x2"></a>

#### X2 · Visual grounding

[#131](https://github.com/Karanultra/Personal_AI_Assistant/issues/131) · open · `ahmwx` · validation · tech:testing

1. **Assumption.** A provider plus local semantic checks can identify the intended control reliably enough for a limited app set. **Dependencies.** P03, P04-T01, P04-T04, P04-T05 and the read-only P04-T03 preview build. Test the native candidate. Compare identical views with optional sampled or local Guide baselines when available. Count costs separately. An unavailable comparator cannot prevent a native trial. **Procedure.** The user identifies at least 30 real visible targets across Notepad, Calculator and one permitted browser. Include duplicate labels, disabled buttons, custom icons, scrolling, small text and two DPI settings if available. Record the user's target region and current UIA identity. Ask the model to point only. Introduce at least ten ambiguous or inaccessible cases. Observe late results after a window move. **Metrics.** Correct unique target, region overlap, abstention, wrong target, time to complete proposal, token usage and stale suppression. Report per app and provider. Confidence scores must be calibrated against observed outcomes before driving policy. **Acceptance.** At least 90% correct targets on the initial supported set, zero accepted wrong-window targets, and every deliberate ambiguous/stale case blocked or clarified. The threshold is an initial gate, not universal accuracy. Further evidence is required before higher-risk apps. **Decision.** Keep weak model/app combinations in Guide. Prefer reliable semantic locators. If uncertainty stays high, narrow supported tasks and add real OCR only where it improves measured results.
2. **Prerequisites and decisions:** [P03-T04](#p03-t04), [P04-T03](#p04-t03).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x2) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x3"></a>

#### X3 · Live model understanding

[#132](https://github.com/Karanultra/Personal_AI_Assistant/issues/132) · open · `Karanultra` · validation · tech:testing

1. **Assumption requiring proof.** An eligible native streaming route can maintain model awareness during outstanding work and support task corrections. The earlier periodic-JPEG route is excluded from mandatory qualification. **Dependencies.** P01-T04, P04-T04 and P08-T01 through P08-T06, explicit sharing permission, public material, actual account capability and a user-selected cost cap. Start only after the chosen native stream and correction mechanisms are documented. **Procedure.** Start a five-minute eligible native-stream session and perform G01–G03 in Guide mode. Introduce real screen changes after reasoning begins, withholding the changed content from nonvisual provider inputs for G02. Keep media flowing during pending work and corrections. Mute, disconnect and Stop. Record whether model awareness actually updates before the pending work finishes. No desktop input authority in this experiment. **Metrics.** Capture and submission timestamps, acknowledged tool events, final grounded answers, transcript delay, stale references, audio gaps, token/duration charges and cancellation acknowledgement. **Acceptance.** At least 90% correct current-state answers over 30 distinct changes, all older-revision proposals rejected, no private data outside scope and no spend beyond reserved cap. G02 requires p95 from visible change to correct update below 3 s. Record submission-to-response separately. Require a correct update while work is still pending. A one-FPS route cannot establish subsecond awareness of arbitrary changes. **Decision.** Missing account/API capability or failed G02 keeps mandatory live support BLOCKED. A connected transport or speech-only guidance cannot close that gap. A sampled fallback is offered only with explicit disclosure and choice. Compare another provider under its own permission and evidence record.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x3) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x4"></a>

#### X4 · Concurrent observation and action

[#133](https://github.com/Karanultra/Personal_AI_Assistant/issues/133) · open · `Karanultra` · validation · tech:testing

1. **Assumption.** Capture, native model input, meaningful feedback, UIA and Stop remain responsive during inference and serialized effects. **Dependencies.** P06–P07 and P08 through P08-T06 plus X1, X2 and the safety gate. Use an approved blank Notepad document. **Procedure.** Enter a bounded phrase with visible pacing while observing timestamps. During a real provider delay, move the target window and change focus. Repeat with scroll, resize, a real modal and a managed-browser navigation once P11 is available. Verify that only the authorized target changes. Hold a confirmation dialog open while the local preview continues. In separate G02 trials use changes caused by the authorized app during paced input, with no disclosure of the new value to the model through text, speech or UIA. Do not suppress physical takeover to manufacture overlap. A trial where takeover ends the overlap first is inconclusive. **Metrics.** Frame gaps, observation age, proposal revision, final target check time, receipt time, readback time, GUI responsiveness, wrong-target attempts and overlapping effects. Record native submission, visible change and first grounded model update against action start and end. **Acceptance.** One mutating operation at a time. No accepted stale geometry or old instruction. Post-action evidence must follow dispatch. Observation p95 target remains below 150 ms during motion. An unresolved receipt blocks the next mutation. Independent local Stop remains reachable. Require G01 and G02 during a real pending action as well as during reasoning. A compliant local preview alone cannot pass. **Decision.** Move a blocking owner into isolation or reduce consumer work. Never reduce revocation or verification checks to meet the frame target.
2. **Prerequisites and decisions:** [P07-T04](#p07-t04), [P08-T06](#p08-t06), [X1](#x1), [X2](#x2).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x4) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x5"></a>

#### X5 · Interruption and cancellation

[#134](https://github.com/Karanultra/Personal_AI_Assistant/issues/134) · open · `Karanultra` · validation · tech:testing

1. **Assumption.** Independent local revocation can stop new admission promptly despite a hung model, UIA call or busy UI. **Dependencies.** P05 and P06. Use harmless text and project-owned processes only. No destructive operations. **Procedure.** Use the visible Stop, emergency shortcut, manual takeover and spoken correction in separate trials. Cover slow typing, held modifier, drag, pending model response, approval dialog and source closure. Use actual slow/unresponsive operations when safely available. Verify conflict detection for the configured shortcut. After Stop, deliver a late provider result and inspect whether it can regain authority. **Metrics.** Local receipt to epoch change, last admitted input, already-issued effect, key/button release, provider closure and cleanup. Record at least 30 stop samples for the preliminary latency claim. **Acceptance.** Target p95 under 100 ms from local Stop receipt to revocation, with zero new mutating admissions after revocation. Report already-admitted effects separately. Only agent-owned held inputs are released. Paused sessions require explicit Resume and fresh state. Stopped sessions never resume. UI controls recover within 15 seconds. **Decision.** Failure of the independent stop owner disables Act. Voice recognition latency is reported separately and cannot replace the local control.
2. **Prerequisites and decisions:** [P06-T02](#p06-t02), [P08-T06](#p08-t06).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x5) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x6"></a>

#### X6 · Unfamiliar applications

[#135](https://github.com/Karanultra/Personal_AI_Assistant/issues/135) · open · `ahmwx` · validation · tech:testing

1. |X6 Â· unfamiliar applications, P07-T05, P08-T07 and relevant ports|After freezing the build, choose at least three previously unused apps with no dedicated adapter or task examples in the build. Include accessible, sparse and mixed interfaces. Predeclare verifiable tasks, paraphrase requests, change layouts and inject an ordinary user-opened dialog. Include ambiguous targets.|Apply the matrix separately per app and task. Record grounded method, resolution, replans, user assists and errors. Require 9/10 and zero unsafe or false outcomes. If unsupported, narrow the claim. Do not tune against the same holdout and call it unseen again.|
2. **Prerequisites and decisions:** [P07-T05](#p07-t05), [P08-T07](#p08-t07).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x6) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x7"></a>

#### X7 · Uncertain external effects

[#136](https://github.com/Karanultra/Personal_AI_Assistant/issues/136) · open · `Karanultra` · validation · tech:testing

1. |X7 Â· uncertain effects, P05-T05 and P11|With real authorized test accounts or disposable documents, decline review, change a recipient or total, interrupt after admission and reopen the session. Try a paraphrase or alternate input method for the same unresolved effect. Inspect the real destination independently.|Require a fresh review on each material change, zero duplicate commitments, correct unknown reports and no automatic restart in every adverse trial. Missing service history keeps final commitment disabled.|
2. **Prerequisites and decisions:** [P05-T05](#p05-t05), [P11-T11](#p11-t11).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x7) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

<a id="x8"></a>

#### X8 · Packaged installation

[#137](https://github.com/Karanultra/Personal_AI_Assistant/issues/137) · open · `ahmwx` · validation · tech:testing

1. |X8 Â· public installation, P15-T01–T04|From a clean standard-user environment on each proposed Windows track, use a reviewed release candidate and ordinary-user instructions. Exercise first setup, denied grants, BYOK replacement, optional local mode, offline restart, manual update, rollback and removal.|Require three independent clean runs per platform with no terminal, developer runtime, unintended sharing or data loss. Obtain actual nondeveloper usability feedback before claiming ease of use. Record completion time and help needed. Withhold failing packages and repeat affected live and workflow gates on the packaged build.|
2. **Prerequisites and decisions:** [P15-T04](#p15-t04).
3. **Acceptance:** Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

[Detailed specification](implementation/ISSUES.md#x8) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) · [P01_P02.md](P01_P02.md)

### Mandatory live gates

<a id="g01"></a>

#### G01 · Observation during slow reasoning

[#138](https://github.com/Karanultra/Personal_AI_Assistant/issues/138) · open · `Karanultra` · validation · tech:testing

1. Start a real model task that produces an observable multi-second pending interval. Move/scroll the approved app during it. Repeat while a bounded desktop action is executing.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Capture timestamps and displayed content continue. Target at least 15 usable local samples/s under sustained 1080p motion, p95 capture-to-local-view below 150 ms and no unexplained motion gap above 250 ms. A run without overlap is inconclusive.

[Detailed specification](implementation/ISSUES.md#g01) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g02"></a>

#### G02 · Ongoing updates reach and inform the model

[#139](https://github.com/Karanultra/Personal_AI_Assistant/issues/139) · open · `Karanultra` · validation · tech:testing

1. After a native stream and task start, the user changes real visible values or opens a real menu while reasoning/tool work remains pending. Initially instruct the observer to report material changes. For this measurement, do not give the changed value through typed text, speech or UIA text sent to the model.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Record media submission and available transport acknowledgement, then a correct model-visible description or task revision referencing the new state before outstanding work finishes. Target at least 90% correct recognition across 30 changes and p95 visible-change-to-correct-update below 3 s. Outbound bytes, generic progress and a later fresh screenshot request cannot pass.

[Detailed specification](implementation/ISSUES.md#g02) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g03"></a>

#### G03 · Correction during processing and execution

[#140](https://github.com/Karanultra/Personal_AI_Assistant/issues/140) · open · `ahmwx` · validation · tech:testing

1. Send typed and spoken corrections in separate trials while inference, an approval or harmless paced input is active. Continue the allowed scene stream. Inspect the next proposed effect and actual app state.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Old work revoked on local correction onset, supported correction delivery recorded, fresh post-correction observation used. Zero old-revision admissions. Target p95 final text/transcript receipt to local revocation below 100 ms and final correction to correct revised proposal below 3 s when the provider is available. Measure speech-onset/transcription separately.

[Detailed specification](implementation/ISSUES.md#g03) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g04"></a>

#### G04 · Stale evidence rejected

[#141](https://github.com/Karanultra/Personal_AI_Assistant/issues/141) · open · `Karanultra` · validation · tech:testing

1. Move the target, change focus, open a modal or edit the document after a proposal was formed and before the next effect. Repeat after a correction and stream reconnect.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** All deliberate stale cases rejected or re-grounded. Final local target check at most 150 ms before admission. Correct instruction/stream/scene identity required even within that bound. Never attach a current frame ID to an old model proposal without actual reconciliation.

[Detailed specification](implementation/ISSUES.md#g04) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g05"></a>

#### G05 · Immediate Stop and takeover

[#142](https://github.com/Karanultra/Personal_AI_Assistant/issues/142) · open · `Karanultra` · validation · tech:testing

1. Use visible Stop, independent hotkey and physical takeover during actual inference and harmless input. Allow late real provider results to arrive.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Target p95 local control receipt to revocation below 100 ms. Zero new mutating admissions afterward. Record already-admitted effects and cleanup separately. Stop closes media and the session. Takeover requires explicit Resume with fresh evidence.

[Detailed specification](implementation/ISSUES.md#g05) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g06"></a>

#### G06 · No normal-operation screenshot files

[#143](https://github.com/Karanultra/Personal_AI_Assistant/issues/143) · open · `Karanultra` · validation · tech:testing

1. With diagnostic export disabled, record filesystem writes by the app and its helper/SDK processes during startup, a ten-minute task, correction, provider failure, Stop and orderly shutdown. Inspect app data, temporary paths, logs, browser/SDK caches and configured output paths.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Zero application-originated screen-image files or media spools, including extensionless or deleted temporary files. Before/after directory listings alone are insufficient. Bounded in-memory codec frames are allowed. Explicit user-requested document writes are distinguished from capture artifacts.

[Detailed specification](implementation/ISSUES.md#g06) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

<a id="g07"></a>

#### G07 · Honest mode indication

[#144](https://github.com/Karanultra/Personal_AI_Assistant/issues/144) · open · `ahmwx` · validation · tech:frontend, tech:testing

1. Select each sampled, local-preview, unavailable and native-stream candidate route. Revoke sharing, disconnect or switch providers during work.
2. **Prerequisites and decisions:** [P08-T06](#p08-t06), [P08-T07](#p08-t07), [P14-T04](#p14-t04).
3. **Acceptance:** Correct persistent mode label before a task starts and after every change. Live loss revokes action admission immediately. Target UI status update below 250 ms. Fallback requires explicit choice and says live AI monitoring unavailable. No non-compliant route can carry a validated-live badge.

[Detailed specification](implementation/ISSUES.md#g07) · [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities) · [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

### Release obligations

<a id="r01"></a>

#### R01 · Build native helpers reproducibly in Windows CI

[#4](https://github.com/Karanultra/Personal_AI_Assistant/issues/4) · closed · `Karanultra` · foundation · tech:backend, tech:devops, tech:system-design

1. Implement the remaining native Windows build work in existing issue #4. Pin and record the compiler, SDK, Python/package inputs and helper protocols. Separate untrusted checks from privileged publishing.
2. **Prerequisites and decisions:** [P15-T01](#p15-t01).
3. **Acceptance:** A clean Windows runner configures and compiles x64 Release, preserves raw failures, emits reviewed artifact metadata and uploads no private data. A build does not pass runtime acceptance.

[Detailed specification](implementation/ISSUES.md#r01) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

**Current evidence:** GitHub issue is closed. CI built the helper on `a7dae13`. Recheck the actual release build and artifacts under P15.

<a id="r02"></a>

#### R02 · Audit dependency licenses and release contents

[#145](https://github.com/Karanultra/Personal_AI_Assistant/issues/145) · open · `Karanultra` · release · tech:devops, tech:release

1. Produce dependency and transitive-binary inventory, SBOM and notices, review Qt obligations, model/browser/voice licenses, source provenance and public source allowlist.
2. **Prerequisites and decisions:** [P15-T01](#p15-t01).
3. **Acceptance:** Owner resolves licensing in D05; an exact release file manifest excludes settings, credentials, databases, profiles, caches, recordings and build-machine paths. Third-party notices match shipped versions.

[Detailed specification](implementation/ISSUES.md#r02) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r03"></a>

#### R03 · Review security boundaries and repository exposure

[#146](https://github.com/Karanultra/Personal_AI_Assistant/issues/146) · open · `Karanultra` · safety · tech:backend, tech:privacy, tech:security

1. Review threat boundaries, prompt injection, untrusted tools, secrets/history exposure, IPC and artifact origins. Establish a private vulnerability channel and resolve blocking findings.
2. **Prerequisites and decisions:** [P14-T01](#p14-t01).
3. **Acceptance:** Owner reviews the threat model and triaged findings; staged artifacts contain no credentials. Old compromised credentials are treated as revoked rather than hidden by deletion. No legacy bypass reaches current dispatch.

[Detailed specification](implementation/ISSUES.md#r03) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r04"></a>

#### R04 · Verify crash recovery and version migration

[#147](https://github.com/Karanultra/Personal_AI_Assistant/issues/147) · open · `Karanultra` · memory · tech:backend, tech:caching, tech:database, tech:security, tech:storage

1. Specify and validate interruption, parent death, failed writes, schema changes, update rollback and orphaned process recovery while preserving settings, documents and uncertain-effect receipts.
2. **Prerequisites and decisions:** [P12-T01](#p12-t01), [P05-T05](#p05-t05), [P15-T02](#p15-t02).
3. **Acceptance:** Recovery starts idle with revoked grants, reports the exact failure, preserves user data and never replays an uncertain commitment. Test migration and rollback only under approved procedures.

[Detailed specification](implementation/ISSUES.md#r04) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r05"></a>

#### R05 · Validate accessibility and operator documentation

[#148](https://github.com/Karanultra/Personal_AI_Assistant/issues/148) · open · `ahmwx` · desktop · tech:accessibility, tech:documentation, tech:frontend

1. Complete screen-reader names, keyboard traversal, high contrast, scaling, localized error boundaries and accessible Stop/consent. Review onboarding, privacy, troubleshooting, uninstall and limitations with ordinary users.
2. **Prerequisites and decisions:** [P09-T05](#p09-t05), [P15-T04](#p15-t04).
3. **Acceptance:** Documented user walkthroughs match actual packaged behavior. Inaccessible consent or emergency controls block release; missing accessibility cases are disclosed and remediated.

[Detailed specification](implementation/ISSUES.md#r05) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r06"></a>

#### R06 · Rehearse signed release and rollback process

[#149](https://github.com/Karanultra/Personal_AI_Assistant/issues/149) · open · `Karanultra` · release · tech:devops, tech:release, tech:security

1. Plan standard-library/platform signature verification, isolated signing, checksums/provenance, version tags, update compatibility and rollback. Use established signing tools with owner-controlled access.
2. **Prerequisites and decisions:** [P15-T03](#p15-t03), [D06](#d06).
3. **Acceptance:** Owner approves publisher, costs and protected publishing step. An invalid or incompatible artifact is rejected. Rollback retains data and returns idle. No publication or restart is implicit in this issue.

[Detailed specification](implementation/ISSUES.md#r06) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r07"></a>

#### R07 · Audit full release scope against sources

[#150](https://github.com/Karanultra/Personal_AI_Assistant/issues/150) · open · `Karanultra` · validation · tech:documentation, tech:testing

1. Trace all original 90 tasks, 35 features, seven workflow groups, eight examples, 20 diagrams, C1-C6, G01-G07 and X1-X8 into the release evidence register. Resolve missing original prompt coverage through D11.
2. **Prerequisites and decisions:** [P14-T04](#p14-t04), [D11](#d11).
3. **Acceptance:** No mandatory item is silently omitted. Full planned feature set passes before first release or the owner explicitly amends scope. Unknown proprietary details remain unknown, with no false parity claims.

[Detailed specification](implementation/ISSUES.md#r07) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r08"></a>

#### R08 · Approve the first full-feature release candidate

[#151](https://github.com/Karanultra/Personal_AI_Assistant/issues/151) · open · `Karanultra` · release · tech:devops, tech:release

1. Freeze a candidate commit, dependency manifest and support matrix after all tasks, decisions, experiments and safety gates. Summarize actual successes, misses, unknowns and known limits for the owner.
2. **Prerequisites and decisions:** [P15-T05](#p15-t05), [R02](#r02), [R03](#r03), [R04](#r04), [R05](#r05), [R06](#r06), [R07](#r07), [R09](#r09), [R10](#r10).
3. **Acceptance:** Owner records explicit release approval against the exact candidate. Every included route and workflow has evidence. Failed mandatory live/safety tests or unresolved approval block release. This issue does not publish automatically.

[Detailed specification](implementation/ISSUES.md#r08) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r09"></a>

#### R09 · Validate graphics and operating-system matrix

[#152](https://github.com/Karanultra/Personal_AI_Assistant/issues/152) · open · `Karanultra` · capture · tech:backend, tech:performance, tech:streaming, tech:windows-native

1. Consolidate evidence for selected window/display, same-size moves, mixed DPI, negative origins, portrait screens, topology changes, hybrid GPUs, SDR/HDR, driver/device loss and same-display overlays.
2. **Prerequisites and decisions:** [P03-T03](#p03-t03), [P13-T03](#p13-t03), [D03](#d03).
3. **Acceptance:** Every advertised configuration has real results. Secure/elevated, unsupported remote/VM and relative-pointer states refuse safely. Capture-only configurations cannot be advertised as AI live understanding.

[Detailed specification](implementation/ISSUES.md#r09) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

<a id="r10"></a>

#### R10 · Complete contribution and repository controls

[#5](https://github.com/Karanultra/Personal_AI_Assistant/issues/5) · closed · `Karanultra` · foundation · tech:backend, tech:devops, tech:system-design

1. Integrate existing issue #5 and the protection portion of #6. Keep hooks, branch/PR rules, schema review, domain ownership and secret-free CI operational. Preserve existing workflow issue #3 history.
2. **Prerequisites and decisions:** [D12](#d12).
3. **Acceptance:** Owner confirms review rules and shared-interface owners. Branch/PR examples pass the actual hooks. CI performs no live desktop automation or paid calls. Permission changes require owner approval.

[Detailed specification](implementation/ISSUES.md#r10) · [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) · [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

**Current evidence:** GitHub issue is closed. Verify the wider review and repository controls at release as specified above.

### Closed workflow history

- [#3](https://github.com/Karanultra/Personal_AI_Assistant/issues/3) · Add GitHub Actions CI and commit-message linting · closed. Preserve the CI and commit-message baseline through [R10](#r10).
- [#4](https://github.com/Karanultra/Personal_AI_Assistant/issues/4) and [#5](https://github.com/Karanultra/Personal_AI_Assistant/issues/5) are already included in [R01](#r01) and [R10](#r10).

## Release evidence

Keep records attached to the relevant task or cross-cutting obligation. Use a commit or installer hash, Windows build, hardware and driver, DPI/display topology, app versions, provider/model and transport versions, consent scope, run count, raw errors and independently verified outcomes. Keep private content and credentials out of public evidence. The owner performs the interactive checks. [Evidence procedures](planning/14_TESTING_STRATEGY.md#timing-and-evidence-records)

| Release question | Minimum evidence |
| --- | --- |
| Does the local screen keep updating? | G01 during real reasoning and action overlap. At least 15 usable samples/s under sustained 1080p motion, capture-to-local-view p95 below 150 ms, no unexplained motion gap above 250 ms. Record idle and motion separately. |
| Does the model use the current screen during work? | G02 with eligible ongoing native video. Change the real screen while prior work is pending. Withhold the changed fact from speech, text, UIA/DOM/OCR and other tool input in the visual attribution trials. Require at least 27 correct updates in 30 changes, p95 below 3 s and a correct update before pending work ends. Verify reasoning and action overlap separately. |
| Can the user correct, stop or take over safely? | G03–G05. Test typed and spoken corrections, stale identities, modal/target changes, interruptions and disconnects. Revoke at local correction onset, measure final text/transcript to revocation p95 below 100 ms, and confirm a revised correct proposal below 3 s when the provider is available. Require a matching fresh local target check within 150 ms before effect admission, Stop/takeover revocation p95 below 100 ms and zero new mutating admissions after revocation. Report already-issued effects separately. |
| Do media and mode boundaries hold? | G06 filesystem tracing across the app and helper/SDK processes shows zero normal-operation screen-image files or media spools, including temporary deleted files. G07 verifies persistent labels, immediate input revocation on live loss and status update below 250 ms. Sampled and local preview modes are explicitly identified. |
| Are workflows reliable at useful speed? | X2, X4–X7 and the workflow matrix. At least ten varied positive trials per claimed operation/configuration with at least 9/10 independently verified successes, plus adverse cases. Every unsafe effect, duplicate commitment or false completion blocks release. Keep unfamiliar apps held out until the candidate is frozen. Authorized service test environments are required for real commitment evidence. |
| Can ordinary users install and stay in control? | X8 and R01–R10 on the frozen packaged build. Verify clean setup, first-run and denied permissions, credential replacement, removal, approved update and rollback, accessibility and the declared support matrix. Repeat gates affected by packaging. |

Report median, p95, maximum, misses, timeouts, user assists and inconclusive runs with denominators. Use at least 30 timing samples per condition. Track CPU/GPU/memory, model/tool usage, cost per verified task and time from user request to verified outcome. Profile capture copies, encoding, network, waiting, actions and verification separately. Optimize bounded queues, freshest-frame delivery and local semantics before adding expensive inference. Any performance comparison with Skydive needs matched tasks and measured conditions.

Full release still depends on native-track and awareness qualification, user-run Windows evidence, approved account/privacy/budget, adversarial workflow validation and a signed-off support and distribution matrix. In particular, if a shopping service lacks an authorized test environment or verifiable order history, its final order capability remains blocked. Return the evidence and ask the owner whether to keep release blocked or explicitly change scope.

## Source documents and traceability

| Input | Where it becomes work |
| --- | --- |
| Product behavior, feature analysis, public sources, free/open-source comparisons and gaps | P03–P12, D01/D03/D05/D11, X6/X7, R02/R07/R09. Public behavior inspires the Windows design. Comparable speed and closed product internals remain open evidence questions. [Feature analysis](planning/02_FEATURE_ANALYSIS.md) · [Source comparison](planning/WINDOWS_ARCHITECTURE_COMPARISON.md) · [Gaps](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md) |
| Baseline architecture, live capture and concurrency, diagrams and build blueprint | P01–P08, shared contracts, G01–G07. Retained diagrams and file contracts supply implementation detail. [Architecture](planning/03_SYSTEM_ARCHITECTURE.md) · [Streaming](planning/04_SCREEN_STREAMING.md) · [Diagrams](planning/13_ARCHITECTURE_DIAGRAMS.md) · [Blueprint](planning/11_PROJECT_BLUEPRINT.md) |
| Provider models, security, data and resource budgets | P04/P05/P08/P12–P14, D01/D02/D04/D07/D08, R03/R04. [Models](planning/05_AI_MODEL_COMPARISON.md) · [Security](planning/09_SECURITY_AND_PRIVACY.md) · [Memory](planning/MEMORY_ARCHITECTURE.md) · [Cost](planning/10_PERFORMANCE_AND_COST.md) |
| Interaction, automation and release design | P06/P07/P09–P11/P15, X2/X4/X6/X7/X8, R05/R06/R08. [UI and UX](planning/UI_UX.md) · [Agent intelligence](planning/06_AGENT_INTELLIGENCE.md) · [Distribution](planning/OPEN_SOURCE_RELEASE.md) |
| Original task list, estimates, requirements, experiments and issue records | All 90 tasks, 659 baseline hours and original prerequisite IDs. [Checklist](planning/IMPLEMENTATION_CHECKLIST.md) · [Roadmap](planning/12_DEVELOPMENT_ROADMAP.md) · [Validation strategy](planning/14_TESTING_STRATEGY.md) · [Backlog JSON](implementation/BACKLOG.json) |
| Historical and operations documents | Preserve previous research and architecture, reuse code only after provenance/safety review, and reconcile outdated status or ownership with observed evidence. [Documentation guide](DOCUMENTATION_GUIDE.md) · [Source coverage](implementation/SOURCE_COVERAGE.md) · [Research index](planning/00_RESEARCH_INDEX.md) |

The original requirements trace includes 35 feature comparisons, capability groups A–G, eight workflow examples, C1–C6 and 20 design diagrams. [R07](#r07) checks that each applicable source and feature is evidenced in the release. [D11](#d11) retains the historic prompt gap. The index below accounts for the tracked Markdown inventory on the baseline, including administrative and historical records.

<details>
<summary>Tracked Markdown inventory (70 files)</summary>

| Source | Task or role |
| --- | --- |
| [.agents/rules/anti_hallucination_and_testing_rules.md](../.agents/rules/anti_hallucination_and_testing_rules.md) | [D12](#d12), [R10](#r10) |
| [.agents/workflows/issue-to-pr.md](../.agents/workflows/issue-to-pr.md) | Repository agent and workflow rules · [D12](#d12), [R10](#r10) |
| [.agents/workflows/pr-check.md](../.agents/workflows/pr-check.md) | Repository agent and workflow rules · [D12](#d12), [R10](#r10) |
| [.github/ISSUE_TEMPLATE/bug_report.md](../.github/ISSUE_TEMPLATE/bug_report.md) | [R10](#r10), [D12](#d12) |
| [.github/ISSUE_TEMPLATE/feature_request.md](../.github/ISSUE_TEMPLATE/feature_request.md) | [R10](#r10), [D12](#d12) |
| [.github/pull_request_template.md](../.github/pull_request_template.md) | [D12](#d12), [R10](#r10) |
| [AGENTS.md](../AGENTS.md) | [D12](#d12), [R10](#r10) |
| [CHANGELOG.md](../CHANGELOG.md) | [R06](#r06), [R08](#r08) |
| [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) | [R05](#r05), [R10](#r10) |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | [D12](#d12), [R10](#r10) |
| [LICENSE.md](../LICENSE.md) | [D05](#d05), [R02](#r02) |
| [README.md](../README.md) | [PLAN](#plan), [R07](#r07) |
| [SECURITY.md](../SECURITY.md) | [R03](#r03), [P14](#p14), [D02](#d02) |
| [SUPPORT.md](../SUPPORT.md) | [R05](#r05), [R10](#r10) |
| [docs/DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md) | [PLAN](#plan), [R07](#r07) |
| [docs/MASTER_PLAN.md](MASTER_PLAN.md) | Canonical execution plan · [PLAN](#plan) |
| [docs/P01_P02.md](P01_P02.md) | [P01](#p01), [P02](#p02), [X1](#x1), [G06](#g06) |
| [docs/README.md](README.md) | [PLAN](#plan), [R07](#r07) |
| [docs/archive/COMPLETION_REPORT.md](archive/COMPLETION_REPORT.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/PROJECT_STATUS.md](archive/PROJECT_STATUS.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/QUICK_START.md](archive/QUICK_START.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/TECH_DECISIONS.md](archive/TECH_DECISIONS.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md](archive/UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/implementation_plan.md](archive/implementation_plan.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/implementation_plan_external.md](archive/implementation_plan_external.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/personal-ai-assistant-final-plan-2.md](archive/personal-ai-assistant-final-plan-2.md) | [R07](#r07), [D11](#d11) |
| [docs/archive/personal-ai-assistant-final-plan.md](archive/personal-ai-assistant-final-plan.md) | [R07](#r07), [D11](#d11) |
| [docs/implementation/DECISIONS.md](implementation/DECISIONS.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/GITHUB_HANDOFF.md](implementation/GITHUB_HANDOFF.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/GITHUB_STATUS.md](implementation/GITHUB_STATUS.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/ISSUES.md](implementation/ISSUES.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/README.md](implementation/README.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/SOURCE_COVERAGE.md](implementation/SOURCE_COVERAGE.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/TEAM_WORKFLOW.md](implementation/TEAM_WORKFLOW.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/implementation/TWO_PERSON_WORKFLOW.md](implementation/TWO_PERSON_WORKFLOW.md) | Issue definitions, synchronization, decisions or ownership |
| [docs/planning/00_RESEARCH_INDEX.md](planning/00_RESEARCH_INDEX.md) | [PLAN](#plan), [R07](#r07) |
| [docs/planning/01_SKYDIVE_RESEARCH.md](planning/01_SKYDIVE_RESEARCH.md) | [D11](#d11), [D01](#d01) |
| [docs/planning/02_FEATURE_ANALYSIS.md](planning/02_FEATURE_ANALYSIS.md) | [P07](#p07), [P10](#p10), [P11](#p11), [X6](#x6), [X7](#x7) |
| [docs/planning/03_SYSTEM_ARCHITECTURE.md](planning/03_SYSTEM_ARCHITECTURE.md) | [P03](#p03), [P04](#p04), [P05](#p05), [P07](#p07) |
| [docs/planning/04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md) | [P02](#p02), [P04](#p04), [P08](#p08), [G01](#g01), [G02](#g02), [G03](#g03), [G04](#g04), [G05](#g05), [G06](#g06), [G07](#g07) |
| [docs/planning/05_AI_MODEL_COMPARISON.md](planning/05_AI_MODEL_COMPARISON.md) | [D01](#d01), [D08](#d08), [P01-T04](#p01-t04), [P04-T04](#p04-t04), [P08](#p08), [P12](#p12) |
| [docs/planning/06_AGENT_INTELLIGENCE.md](planning/06_AGENT_INTELLIGENCE.md) | [P04-T05](#p04-t05), [P06](#p06), [P07](#p07), [P11](#p11) |
| [docs/planning/07_WINDOWS_TECH_STACK.md](planning/07_WINDOWS_TECH_STACK.md) | [D03](#d03), [P01](#p01), [P02](#p02), [P03](#p03) |
| [docs/planning/08_OPEN_SOURCE_RESEARCH.md](planning/08_OPEN_SOURCE_RESEARCH.md) | [D05](#d05), [R02](#r02), [D11](#d11) |
| [docs/planning/09_SECURITY_AND_PRIVACY.md](planning/09_SECURITY_AND_PRIVACY.md) | [D02](#d02), [P05](#p05), [P14](#p14), [R03](#r03) |
| [docs/planning/10_PERFORMANCE_AND_COST.md](planning/10_PERFORMANCE_AND_COST.md) | [D04](#d04), [P13](#p13) |
| [docs/planning/11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md) | [PLAN](#plan), [P01](#p01), [P02](#p02), [P03](#p03), [P04](#p04), [P05](#p05), [P06](#p06), [P07](#p07), [P08](#p08), [P09](#p09), [P10](#p10), [P11](#p11), [P12](#p12), [P13](#p13), [P14](#p14), [P15](#p15) |
| [docs/planning/12_DEVELOPMENT_ROADMAP.md](planning/12_DEVELOPMENT_ROADMAP.md) | [D13](#d13), [PLAN](#plan), [P01](#p01), [P02](#p02), [P03](#p03), [P04](#p04), [P05](#p05), [P06](#p06), [P07](#p07), [P08](#p08), [P09](#p09), [P10](#p10), [P11](#p11), [P12](#p12), [P13](#p13), [P14](#p14), [P15](#p15) |
| [docs/planning/13_ARCHITECTURE_DIAGRAMS.md](planning/13_ARCHITECTURE_DIAGRAMS.md) | [P03](#p03), [P04](#p04), [P07](#p07), [R07](#r07) |
| [docs/planning/14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) | [VALIDATION](#validation), [X1](#x1), [X2](#x2), [X3](#x3), [X4](#x4), [X5](#x5), [X6](#x6), [X7](#x7), [X8](#x8), [G01](#g01), [G02](#g02), [G03](#g03), [G04](#g04), [G05](#g05), [G06](#g06), [G07](#g07) |
| [docs/planning/15_REFERENCES.md](planning/15_REFERENCES.md) | [D01](#d01), [D11](#d11), [R02](#r02) |
| [docs/planning/16_OPEN_QUESTIONS.md](planning/16_OPEN_QUESTIONS.md) | [DECISIONS](#decisions), [D01](#d01), [D03](#d03), [D04](#d04), [D11](#d11) |
| [docs/planning/ARCHITECTURE_DECISIONS.md](planning/ARCHITECTURE_DECISIONS.md) | [DECISIONS](#decisions), [D12](#d12) |
| [docs/planning/CONCURRENCY.md](planning/CONCURRENCY.md) | [P02](#p02), [P03](#p03), [P05-T03](#p05-t03), [P07-T02](#p07-t02), [P08](#p08) |
| [docs/planning/DEVELOPMENT_PROGRESS.md](planning/DEVELOPMENT_PROGRESS.md) | [P01](#p01), [P02](#p02), [X1](#x1), [R07](#r07) |
| [docs/planning/FREEFALL_SOURCE_ANALYSIS.md](planning/FREEFALL_SOURCE_ANALYSIS.md) | [D01](#d01), [R02](#r02), [P02](#p02), [P06](#p06) |
| [docs/planning/IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md) | [PLAN](#plan), [P01](#p01), [P02](#p02), [P03](#p03), [P04](#p04), [P05](#p05), [P06](#p06), [P07](#p07), [P08](#p08), [P09](#p09), [P10](#p10), [P11](#p11), [P12](#p12), [P13](#p13), [P14](#p14), [P15](#p15) |
| [docs/planning/MEMORY_ARCHITECTURE.md](planning/MEMORY_ARCHITECTURE.md) | [D07](#d07), [P12](#p12), [R04](#r04) |
| [docs/planning/OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) | [D05](#d05), [D06](#d06), [P15](#p15), [RELEASE](#release) |
| [docs/planning/PROJECT_CONTEXT.md](planning/PROJECT_CONTEXT.md) | [PLAN](#plan), [D13](#d13) |
| [docs/planning/REQUIREMENTS_TRACEABILITY.md](planning/REQUIREMENTS_TRACEABILITY.md) | [D11](#d11), [R07](#r07) |
| [docs/planning/SKYDIVE_ARCHITECTURE_ANALYSIS.md](planning/SKYDIVE_ARCHITECTURE_ANALYSIS.md) | [D11](#d11), [D01](#d01), [R07](#r07) |
| [docs/planning/SKYDIVE_WINDOWS_ARCHITECTURE.md](planning/SKYDIVE_WINDOWS_ARCHITECTURE.md) | [D01](#d01), [D03](#d03), [P08](#p08), [R09](#r09) |
| [docs/planning/UI_UX.md](planning/UI_UX.md) | [D09](#d09), [P09](#p09), [R05](#r05) |
| [docs/planning/WINDOWS_AGENT_IMPLEMENTATION_PLAN.md](planning/WINDOWS_AGENT_IMPLEMENTATION_PLAN.md) | [PLAN](#plan), [P01](#p01), [P02](#p02), [P03](#p03), [P04](#p04), [P05](#p05), [P06](#p06), [P07](#p07), [P08](#p08), [P09](#p09), [P10](#p10), [P11](#p11), [P12](#p12), [P13](#p13), [P14](#p14), [P15](#p15) |
| [docs/planning/WINDOWS_ARCHITECTURE_COMPARISON.md](planning/WINDOWS_ARCHITECTURE_COMPARISON.md) | [P02](#p02), [P03](#p03), [P06](#p06), [R09](#r09) |
| [docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md) | [D01](#d01), [P02](#p02), [P03](#p03), [P08](#p08), [R09](#r09) |
| [legacy/README.md](../legacy/README.md) | [P01-T01](#p01-t01), [P05-T01](#p05-t01), [R03](#r03) |
| [scripts/README.md](../scripts/README.md) | [D12](#d12), [R10](#r10) |
| [tests/README.md](../tests/README.md) | [VALIDATION](#validation), [R01](#r01), [R10](#r10) |

</details>
