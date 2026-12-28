# Architecture decisions

ADR-20 through ADR-23 record the initial source implementation. Earlier decisions remain subject to their stated gates. The [weighted evaluation](07_WINDOWS_TECH_STACK.md#evaluation-method) provides the selection criteria. The preserved baseline remains valid except for explicitly recorded extensions and effort estimates.


## P01 and P02 source decisions

21 December 2026 · [Engineering evidence and limits](../P01_P02.md). These records describe the source and have no runtime sign-off.

- **ADR-20** · Scope extension to ADR-03. The user explicitly requested display capture. Permit exactly one selected window or display through the Windows picker per session. Never expand automatically. Revoke the previous session before a new picker.
- **ADR-21** · Separate the old shell in legacy_desktop.py. The default Qt entry point has no legacy engine import. A worker starts only on user action and owns an asyncio loop. A nonblocking latest-view mailbox keeps raw frames out of an unbounded GUI signal queue.
- **ADR-22** · Keep WGC callbacks event-only. A single native owner drains the GPU frame pool and publishes BGRA into three zero-wait leased slots. A restricted local pipe carries status with peer PID, cookie and protocol checks. Anonymous inherited objects carry pixels and Stop. UI working set, ring capacity, first paint and compositor time are separate measurements. Validate by X1 and capture-path G06.
- **ADR-23** · The offline provider registry records public evidence only. No network, microphone or paid probe in P01/P02. Known transport support is insufficient for an eligible label. Keep LIVE-ALL blocked until the documented account, implementation and user-run gates pass.

## Windows evidence refinements

21 December 2026 · **PROPOSED · High confidence in design rationale.** These extend ADR-13 and ADR-20–23. Implementation and user acceptance remain separate.

|ID|Decision|Evidence and reconsideration trigger|
|---|---|---|
|ADR-24|Track capture generation, layout revision and target ownership separately. Validate the grant and owner around acquisition and export. Invalidate input on an unverified same-size move, hosted-window change, focus loss or uncertain topology.|[Display and capture evidence](WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md#display-capture-and-privacy). Revisit the mapping only after X2 and G04 on each supported layout.|
|ADR-25|Record capture, filtered submission, observer update, planner reconciliation and local admission separately. A live front end cannot independently qualify a stale delegated plan. Isolate previous media context on scope change.|[Transport and delegation evidence](SKYDIVE_WINDOWS_ARCHITECTURE.md#where-apparent-continuity-can-fail). Qualify each client, provider and planner pairing under G01–G04.|
|ADR-26|Distinguish activation, task acknowledgement, user takeover, emergency revocation and helper exit. Provide taskbar access if activation conflicts. Missing independent control disables Act. Distinguish local graphics, media and network errors.|[Windows reports](SKYDIVE_WINDOWS_ARCHITECTURE.md#what-the-windows-field-reports-actually-show). Review G05–G07, X5 and packaged restart evidence under X8.|

## D03 development baseline for ADR-24

[Owner decision on #121](https://github.com/Karanultra/Personal_AI_Assistant/issues/121#issuecomment-8119021392)
sets Windows 11 x64 and SDR as the primary target. The reference configuration
has 16 GB RAM, Intel UHD graphics and one 1920 × 1080 display. Defer RAM and
GPU minimums until lower configurations have been measured. Windows 10 22H2
x64 remains a separate compatibility track.

HDR, physical mixed-DPI movement, rotated displays, VMs, remote sessions and
ARM64 remain unverified. Elevated targets are outside the supported scope.
Process-local DPI trials and rotation arithmetic cannot qualify those layouts.
Withdraw marks when ownership, physical geometry or freshness is uncertain.
Revisit support with evidence for each configuration before release.

## D02 disclosure boundary for ADR-20 and ADR-24

The owner [approved D02](https://github.com/Karanultra/Personal_AI_Assistant/issues/120#issuecomment-8139696058)
for one explicitly selected window or display. Keep media in memory. Local preview,
microphone access and sharing with a named cloud recipient require separate consent.
Cancel pending disclosure before a source or recipient change. Show the new scope
and recipient and obtain fresh consent. Pause for private authentication and
payment and require explicit consent to resume.

Exclude unrelated windows, secrets, passwords, private titles and text,
notifications and overlays from pixels and text. If the mask or ownership is
uncertain, disclose nothing. This decision grants no live access. The #43
check inspects a local result only. Provider transport remains disabled.

## Planning decisions retained

|ID|Decision and reason|Alternatives considered|Revisit condition|
|---|---|---|---|
|ADR-01|Continue existing Python/PySide6 shell to retain useful UI/adapters.|Full WPF, WinUI, Electron or Tauri rewrite.|Measured UI/platform blocker that cannot be isolated.|
|ADR-02|Separate native capture, UIA ownership and local input revocation from model work.|Single Python loop, one blocking GUI worker.|X1/X5 show the proposed boundaries are insufficient.|
|ADR-03|WGC/D3D11 for selected-window continuous observation.|Desktop Duplication, MSS, DXcam, D3D12.|Source compatibility or measured performance gap. Never widen scope silently.|
|ADR-04|C++/WinRT native helpers with strict resource ownership.|Rust/windows-rs or managed C# helper.|Rust materially lowers verified build/maintenance effort. Freefall provides source evidence.|
|ADR-05|One async state owner and one serialized mutation gate.|Independent competing agents or legacy fallback executor.|Read-only parallelism may expand, authority remains singular.|
|ADR-06|UIA/managed browser semantics before physical coordinates.|Pixel-only automation.|Actual app semantics unavailable, then visual grounding must pass X2.|
|ADR-07|Retain sampled Gemini and optional local Ollama only for labeled guidance or a planner with an independently qualified observer. ADR-13 governs live mode.|OpenAI, Claude, OpenRouter, custom/local VLM.|Equal-workload outcome, cost and privacy evidence favors another provider.|
|ADR-08|Strict proposals and locally stamped authority, independent verification.|Free-form tool execution and success from API receipt.|No relaxation for unsupported apps. Add explicit contracts instead.|
|ADR-09|Independent Stop, explicit Resume, scope and consequential review.|Model-controlled cancellation or permission.|Only improve usability while preserving required control semantics.|
|ADR-10|RAM task state, opt-in protected preferences and short redacted history.|Persistent full media/context or vector database.|A demonstrated retrieval need with explicit retention design.|
|ADR-11|Portable Windows 11 x64 first, separate Windows 10 compatibility.|Installer first or simultaneous architectures.|Packaging trial and user demand support additional targets.|
|ADR-12|Extend documentation with 20 Windows diagrams and task-level plans.|Rewrite the original research and roadmap.|Reconcile diagram naming when the promised master prompt arrives.|

The earlier planning extension adds alternate-provider tasks, conceptual action schemas, queue capacities, retention policy, release design and experiment protocols. It records the 305-hour expanded estimate. It does not implement any decision.


## ADR-13 Mandatory ongoing live understanding

Updated 20 December 2026 in response to the user's explicit planning amendment. Qualify C1–C6 separately and require G01–G07 before claiming a live product. The earlier image-request and periodic-JPEG paths are non-compliant fallbacks. Keep them available only with explicit mode disclosure and user choice.

Investigate native Gemini Live 1 streaming first, subject to provider/account evidence and observed in-flight visual awareness. GPT-Live-1.2 and local duplex inference are alternatives with their own unresolved integration limits. No complete route is currently qualified. Keep release blocked instead of weakening the requirement.

Pull capability and read-only streaming work forward. The live amendment brought the previous baseline to 64 tasks and 350 hours. The current totals and refinements follow.

## General computer use decisions

Decisions dated 21 December 2026. Preserve ADR-01 through ADR-13, with ADR-13 taking precedence over any sampled primary path. These are design choices for future user review.

|ID|Decision and rationale|Alternative considered|Evidence or reconsideration trigger|
|---|---|---|---|
|ADR-14|Resolve outcomes against current controls and live evidence. A single changing goal graph covers applications, browser, communications, commerce, files, productivity and Windows controls.|Keyword routing, fixed click sequences and app-specific workflows as prerequisites.|X6 on fresh apps with no dedicated adapter. Add only narrowly scoped optional ports.|
|ADR-15|Version the 29-kind [proposal and result contract](06_AGENT_INTELLIGENCE.md#schema). Keep scope, authorization, verification and Resume local.|Provider tools directly driving Windows.|Reject unmatched records, unverified shortcuts and unsupported real-world effects across every route.|
|ADR-16|Retain bounded, same-session identities for related tasks. At operation time revalidate profile, instance, generation and relevant content.|Remember titles, tab indexes or prior grants.|E01/E02 after tab reordering and replacement. Ask on uncertain attribution.|
|ADR-17|For nonrepeatable external commitments use explicit approval, protected reservation, independent evidence and a private authentication/payment handoff. Offer preparation only without the required controls.|Retry an uncertain action or infer delivery from dispatch.|X7 must show no repeated commitments across interruption and restart. No guarantee of remote exactly-once delivery.|
|ADR-18|P04-T04 investigates a native route. P08-T02 integrates that same eligible track during work. Preserve independent live feedback, C1–C6 and G01–G07.|Periodic image ingestion and response streaming as a live release route.|Unsupported filtered video or in-flight awareness keeps the product blocked.|
|ADR-19|Publish a GitHub source project and reviewed packages, with BYOK, local options, manual updates and user evidence per Windows track.|One broad claim for every Windows build, model and app.|Separate X8, workflow and live evidence for each supported configuration.|

The [revised estimate](12_DEVELOPMENT_ROADMAP.md#milestone-details) is 90 pending tasks and 659 engineering hours before contingency. See the [readiness audit](REQUIREMENTS_TRACEABILITY.md#final-planning-readiness) for limitations.
