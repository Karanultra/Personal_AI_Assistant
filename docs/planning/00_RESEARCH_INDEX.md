# Windows agent planning index

For summaries of every planning file and the rest of the repository documentation, see the [complete documentation guide](../DOCUMENTATION_GUIDE.md). This index retains the detailed planning reading order.

## Windows evidence and current decision

21 December 2026 · Start with the [Windows product investigation](SKYDIVE_WINDOWS_ARCHITECTURE.md), [Freefall and local source comparison](WINDOWS_ARCHITECTURE_COMPARISON.md) and [remaining gaps](WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md). [ADR-24 through ADR-26](ARCHITECTURE_DECISIONS.md#windows-evidence-refinements) refine existing tasks. No task or live gate has been accepted. The current [P01/P02 source and validation status](DEVELOPMENT_PROGRESS.md#current-implementation-status) supersedes earlier planning-only snapshots. P03 remains on hold.

## Final planning enhancement

Updated 21 December 2026. Read the [readiness report and ten engineering questions](REQUIREMENTS_TRACEABILITY.md#final-planning-readiness), [seven workflow groups](02_FEATURE_ANALYSIS.md#general-computer-use-requirements), [eight dynamic examples](02_FEATURE_ANALYSIS.md#dynamic-task-examples), [acceptance matrix](14_TESTING_STRATEGY.md#workflow-acceptance-matrix) and [revised totals](12_DEVELOPMENT_ROADMAP.md#milestone-details). The primary live route and all user-run acceptance checks remain pending.

## Mandatory live amendment

Updated 20 December 2026. The [provider audit](05_AI_MODEL_COMPARISON.md#mandatory-live-monitoring-capability-audit) and [LIVE-ALL status](REQUIREMENTS_TRACEABILITY.md#mandatory-live-monitoring-status) govern the central requirement. Local capture alone is insufficient. Sampled routes are non-compliant fallbacks. Native streaming candidates remain unqualified and the live-product release is blocked pending capability, implementation and user evidence. The [seven gates](14_TESTING_STRATEGY.md#mandatory-live-release-gates) are designed and unexecuted.

## Status

Planning extension dated 19 December 2026. The [original research](SKYDIVE_ARCHITECTURE_ANALYSIS.md) is preserved. The [baseline implementation plan](WINDOWS_AGENT_IMPLEMENTATION_PLAN.md) retains useful content with the requested mandatory live amendment. New documents refine implementation choices and coverage. No application code, dependencies, live automation or experiments were created or run.

The available original request contains thirteen phases, seventeen numbered planning files and eleven named Windows diagrams. The earlier review asks for twenty diagrams and sixteen detailed deliverable groups. Twenty diagrams are supplied, including nine additional proposed views. The separate promised master prompt is pending. Its exact unseen requirements cannot yet be audited.

## Reading order

Start with [project context](PROJECT_CONTEXT.md), [requirements traceability](REQUIREMENTS_TRACEABILITY.md), [architecture](03_SYSTEM_ARCHITECTURE.md) and [the task checklist](IMPLEMENTATION_CHECKLIST.md). Use the source reports to distinguish implemented public code from proposed work.

|Document|Purpose|
|---|---|
|[01 Skydive research](01_SKYDIVE_RESEARCH.md)|Preserved research navigation and current Windows scope|
|[02 Feature analysis](02_FEATURE_ANALYSIS.md)|35 feature comparisons, seven workflow groups and eight dynamic examples|
|[03 System architecture](03_SYSTEM_ARCHITECTURE.md)|Twelve owners, messages and architecture selection|
|[04 Screen streaming](04_SCREEN_STREAMING.md)|Native streaming, scene changes, private handoff and memory limits|
|[05 AI model comparison](05_AI_MODEL_COMPARISON.md)|Current model evidence and eight provider integration routes|
|[06 Agent intelligence](06_AGENT_INTELLIGENCE.md)|Decision cycle, 29 action kinds and per-action enforcement|
|[07 Windows tech stack](07_WINDOWS_TECH_STACK.md)|Weighted selection and technology catalog|
|[08 Open-source research](08_OPEN_SOURCE_RESEARCH.md)|Public repositories, actual source samples and reuse boundaries|
|[09 Security and privacy](09_SECURITY_AND_PRIVACY.md)|Local authority, consent, cancellation, disclosure and MCP|
|[10 Performance and cost](10_PERFORMANCE_AND_COST.md)|Hardware estimates, USD/INR budgets and free-mode limits|
|[11 Project blueprint](11_PROJECT_BLUEPRINT.md)|Proposed files, symbols, contracts, configuration and dependencies|
|[12 Development roadmap](12_DEVELOPMENT_ROADMAP.md)|Milestones, ordering, scope and revised effort|
|[13 Architecture diagrams](13_ARCHITECTURE_DIAGRAMS.md)|Twenty Mermaid diagrams|
|[14 Testing strategy](14_TESTING_STRATEGY.md)|Eight pending experiments, workflow criteria and seven mandatory live gates|
|[15 References](15_REFERENCES.md)|Primary-source register and evidence limits|
|[16 Open questions](16_OPEN_QUESTIONS.md)|Twelve feasibility answers and critical review|
|[Freefall source analysis](FREEFALL_SOURCE_ANALYSIS.md)|Pinned commit, source symbols and comparison|
|[Concurrency](CONCURRENCY.md)|Process/thread ownership, queue capacities, races and shutdown|
|[Memory architecture](MEMORY_ARCHITECTURE.md)|Context budgets, retention, persistence and deletion|
|[UI and UX](UI_UX.md)|Onboarding, panel, overlays, settings and control states|
|[Open-source release](OPEN_SOURCE_RELEASE.md)|License, repository, CI/CD, packaging and updates|
|[Requirements audit](REQUIREMENTS_TRACEABILITY.md)|Baseline gaps, corrective documents and remaining blockers|

## Project-level records

[PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) is the future-session entry point. [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md) owns the decision register, and [TECH_DECISIONS.md](../archive/TECH_DECISIONS.md) preserves the original requested filename. [DEVELOPMENT_PROGRESS.md](DEVELOPMENT_PROGRESS.md) separates research from implementation. [IMPLEMENTATION_CHECKLIST.md](IMPLEMENTATION_CHECKLIST.md) contains 90 unchecked tasks and a 659-hour estimate. [AGENTS.md](../../AGENTS.md) retains the user's manual-testing and correctness rules.

## Interpretation

COMPLETE in the traceability matrix means the requested planning artifact is present and linked. It does not mean the proposed feature exists or works. Runtime claims requiring real data are separately marked REQUIRES EXPERIMENTAL VALIDATION. Blocked master-prompt correspondence is explicitly retained. Static document checks cannot establish graphical rendering, app behavior or model accuracy.
