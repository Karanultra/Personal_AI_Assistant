# Documentation guide

This catalog summarizes every project Markdown file and links directly to it. Start here when you need to find a requirement, design decision, implementation task or validation procedure.

The catalog covers 59 project Markdown files, including this guide and 32 documents under `docs/planning/`. It excludes installed dependencies, local settings, databases, logs, caches and generated build files. Inventory reviewed on 23 December 2026.

## Start with these documents

| Your question | Read |
|---|---|
| What is this project and what runs today? | [Project overview](../README.md) and [project context](planning/PROJECT_CONTEXT.md) |
| What has source, build or acceptance evidence? | [Development progress](planning/DEVELOPMENT_PROGRESS.md#current-implementation-status) and [P01/P02 operator guide](P01_P02.md) |
| How do I build and check the capture preview? | [Build on Windows](P01_P02.md#build-on-windows) and [manual acceptance](P01_P02.md#manual-x1-and-privacy-checks) |
| What did we plan to build next? | [Task checklist](planning/IMPLEMENTATION_CHECKLIST.md), [roadmap](planning/12_DEVELOPMENT_ROADMAP.md) and [blueprint](planning/11_PROJECT_BLUEPRINT.md) |
| Where is the mandatory live-understanding requirement? | [C1–C6](planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities), [provider evidence](planning/05_AI_MODEL_COMPARISON.md#official-provider-evidence) and [G01–G07](planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates) |
| What do we actually know about Skydive for Windows? | [Windows investigation](planning/SKYDIVE_WINDOWS_ARCHITECTURE.md), [comparison](planning/WINDOWS_ARCHITECTURE_COMPARISON.md) and [gaps](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md) |
| How are privacy, user control and approvals designed? | [Security and privacy](planning/09_SECURITY_AND_PRIVACY.md), [concurrency](planning/CONCURRENCY.md) and [interface](planning/UI_UX.md) |
| Where are original requests and unresolved gaps tracked? | [Requirements traceability](planning/REQUIREMENTS_TRACEABILITY.md) and [open questions](planning/16_OPEN_QUESTIONS.md) |
| How do I contribute or prepare a release? | [Contributing](../CONTRIBUTING.md), [license status](../LICENSE.md) and [release plan](planning/OPEN_SOURCE_RELEASE.md) |

## How the documents fit together

The project context sets the product objective. Requirements traceability connects requests to the plan. The implementation plan, architecture decisions and numbered planning documents explain the design. The checklist and roadmap organize the work. The operator guide and testing strategy define acceptance evidence. Development progress records what has actually been established.

A planned capability is a design commitment. Source presence, successful compilation and runtime acceptance are separate states. The current documentation records P01/P02 source and pending acceptance. Continuous AI screen understanding still requires its own qualified model interface and user evidence. A local preview does not close that requirement.

Existing status paragraphs describe their recorded evidence dates. This catalog adds navigation and does not independently certify installations, builds or tests. Follow later explicit user instructions together with [AGENTS.md](../AGENTS.md) when determining the authorized scope.

## Contents

- [Project overview and contributor rules](#project-overview-and-contributor-rules)
- [Build and document navigation](#build-and-document-navigation)
- [Active planning and architecture](#active-planning-and-architecture)
- [Historical archive](#historical-archive)
- [Folder guides](#folder-guides)
- [Agent rules and GitHub templates](#agent-rules-and-github-templates)
- [Keeping the catalog current](#keeping-the-catalog-current)

## Project overview and contributor rules

| Document | What it contains |
|---|---|
| [AGENTS.md](../AGENTS.md) | Instructions for coding agents, evidence requirements, manual testing, Windows engineering constraints and Git workflow. |
| [CHANGELOG.md](../CHANGELOG.md) | Repository changes and historical commits. Use development progress for current acceptance evidence. |
| [CODE_OF_CONDUCT.md](../CODE_OF_CONDUCT.md) | Expected community behavior, unacceptable conduct and reporting guidance. |
| [CONTRIBUTING.md](../CONTRIBUTING.md) | Contributor setup, required hooks, branch and pull request workflow, commit format and files excluded from commits. |
| [LICENSE.md](../LICENSE.md) | Current licensing status, proposed Apache 2.0 adoption and third-party notice obligations. It does not establish a finalized license. |
| [README.md](../README.md) | Project overview, active preview scope, build commands, folder map and contributor entry points. |
| [SECURITY.md](../SECURITY.md) | Vulnerability reporting, privacy defaults, sensitive data handling and known security limits. |
| [SUPPORT.md](../SUPPORT.md) | How to request help and report issues with the current preview. |

## Build and document navigation

| Document | What it contains |
|---|---|
| [DOCUMENTATION_GUIDE.md](DOCUMENTATION_GUIDE.md) | This complete catalog, recommended reading routes and a summary of every project Markdown file. |
| [P01_P02.md](P01_P02.md) | P01/P02 source inventory, Windows build instructions, capture and IPC design, troubleshooting and user-run X1/G06 checks. |
| [README.md](README.md) | Short directory index for the operator guide, planning documents and historical archive. |

## Active planning and architecture

The numbered documents form the detailed design series. The other files preserve baseline research, maintain project state or refine specific areas. Their proposals remain subject to implementation and validation.

| Document | What it contains |
|---|---|
| [00_RESEARCH_INDEX.md](planning/00_RESEARCH_INDEX.md) | Planning entry point, reading order, document relationships and interpretation of research versus implementation. |
| [01_SKYDIVE_RESEARCH.md](planning/01_SKYDIVE_RESEARCH.md) | Navigation to preserved research and the Windows availability addendum. Distinguishes published behavior from private implementation. |
| [02_FEATURE_ANALYSIS.md](planning/02_FEATURE_ANALYSIS.md) | 35 feature comparisons, seven general task categories and eight detailed workflow examples with proposed acceptance checks. |
| [03_SYSTEM_ARCHITECTURE.md](planning/03_SYSTEM_ARCHITECTURE.md) | Runtime owners, concurrent observation and action flows, message lifecycle and boundaries for grants and evidence. |
| [04_SCREEN_STREAMING.md](planning/04_SCREEN_STREAMING.md) | C1–C6, selected-source capture, temporary frame memory, geometry, export, transport, failures and private handoffs. |
| [05_AI_MODEL_COMPARISON.md](planning/05_AI_MODEL_COMPARISON.md) | Provider/model/interface evidence, native video candidates, excluded sampled routes and the still-open live qualification decision. |
| [06_AGENT_INTELLIGENCE.md](planning/06_AGENT_INTELLIGENCE.md) | Outcome-driven planning, unfamiliar-interface handling, action/result schemas, per-action checks, recovery and completion. |
| [07_WINDOWS_TECH_STACK.md](planning/07_WINDOWS_TECH_STACK.md) | Technology comparisons and selected Python, PySide6, C++/WinRT, WGC, D3D11 and Windows grounding stack. |
| [08_OPEN_SOURCE_RESEARCH.md](planning/08_OPEN_SOURCE_RESEARCH.md) | Public project comparisons, openSkydive archive provenance, retrieval limits and reuse boundaries. |
| [09_SECURITY_AND_PRIVACY.md](planning/09_SECURITY_AND_PRIVACY.md) | Local authority, scoped permission, consequential-action review, interruption, credentials, media privacy and MCP rules. |
| [10_PERFORMANCE_AND_COST.md](planning/10_PERFORMANCE_AND_COST.md) | Hardware assumptions, latency targets, model/transport budgets and operating-cost estimates with their evidence limits. |
| [11_PROJECT_BLUEPRINT.md](planning/11_PROJECT_BLUEPRINT.md) | Proposed folder structure, files, symbols, message contracts, configuration and boundaries around legacy code. |
| [12_DEVELOPMENT_ROADMAP.md](planning/12_DEVELOPMENT_ROADMAP.md) | Milestone order, prerequisites, scope and the 659-hour planning estimate before contingency. |
| [13_ARCHITECTURE_DIAGRAMS.md](planning/13_ARCHITECTURE_DIAGRAMS.md) | Twenty Mermaid diagrams covering components, data, execution, streaming, voice, safety and related lifecycle flows. |
| [14_TESTING_STRATEGY.md](planning/14_TESTING_STRATEGY.md) | X1–X8, mandatory G01–G07, timing definitions, workflow acceptance and Windows-specific adverse cases. |
| [15_REFERENCES.md](planning/15_REFERENCES.md) | Dated source register, provider documentation links and limits on what those references establish. |
| [16_OPEN_QUESTIONS.md](planning/16_OPEN_QUESTIONS.md) | Feasibility answers, unresolved provider and engineering questions and conditions that block stronger product claims. |
| [ARCHITECTURE_DECISIONS.md](planning/ARCHITECTURE_DECISIONS.md) | ADR register explaining selected technologies, ownership, live requirements, source decisions and reasons to reconsider. |
| [CONCURRENCY.md](planning/CONCURRENCY.md) | Process/thread ownership, bounded queues, corrections, revocation races, audio scheduling and orderly shutdown. |
| [DEVELOPMENT_PROGRESS.md](planning/DEVELOPMENT_PROGRESS.md) | Recorded source, build and user-validation status, historical planning checks and next authorized work. |
| [FREEFALL_SOURCE_ANALYSIS.md](planning/FREEFALL_SOURCE_ANALYSIS.md) | Earlier pinned Freefall source audit covering capture, model paths, input, verification, safety and reuse. |
| [IMPLEMENTATION_CHECKLIST.md](planning/IMPLEMENTATION_CHECKLIST.md) | 90 task IDs across P01–P15 with dependencies, file contracts, estimates and required acceptance evidence. |
| [MEMORY_ARCHITECTURE.md](planning/MEMORY_ARCHITECTURE.md) | Live evidence provenance, working context, opt-in persistence, compression, deletion and unresolved-effect recovery. |
| [OPEN_SOURCE_RELEASE.md](planning/OPEN_SOURCE_RELEASE.md) | Proposed licensing, repository organization, CI/CD, packaging, updates, GitHub distribution and release evidence. |
| [PROJECT_CONTEXT.md](planning/PROJECT_CONTEXT.md) | Product objective, supported Windows targets, active runtime boundary and mandatory live-monitoring status. |
| [REQUIREMENTS_TRACEABILITY.md](planning/REQUIREMENTS_TRACEABILITY.md) | Maps supplied requests to planning artifacts, audits coverage and records unresolved requirements and readiness blockers. |
| [SKYDIVE_ARCHITECTURE_ANALYSIS.md](planning/SKYDIVE_ARCHITECTURE_ANALYSIS.md) | Preserved original macOS-focused Skydive research with source qualifications, conceptual architecture, diagrams and unknown internals. |
| [SKYDIVE_WINDOWS_ARCHITECTURE.md](planning/SKYDIVE_WINDOWS_ARCHITECTURE.md) | Windows-specific public facts, field reports, streaming evidence, platform possibilities, proprietary unknowns and source confidence. |
| [UI_UX.md](planning/UI_UX.md) | Onboarding, panel and settings, capture/listening indicators, overlays, focus, accessibility and user-visible decisions. |
| [WINDOWS_AGENT_IMPLEMENTATION_PLAN.md](planning/WINDOWS_AGENT_IMPLEMENTATION_PLAN.md) | Baseline Windows implementation plan, mandatory live amendment, runtime contracts, phased sequence and proposed demonstrations. |
| [WINDOWS_ARCHITECTURE_COMPARISON.md](planning/WINDOWS_ARCHITECTURE_COMPARISON.md) | Commit-pinned Freefall Windows execution paths compared with Skydive behavior and this repository's local preview and proposed design. |
| [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md) | Windows gaps, corrections to earlier assumptions, performance concerns and added acceptance cases mapped to existing tasks. |

## Historical archive

These files preserve earlier work. Their completion and production-readiness statements are historical claims. Use the current progress record, task acceptance evidence and active source for current behavior.

| Document | What it contains |
|---|---|
| [COMPLETION_REPORT.md](archive/COMPLETION_REPORT.md) | Historical completion report for an earlier implementation. Its success claims do not validate the active runtime. |
| [implementation_plan_external.md](archive/implementation_plan_external.md) | Earlier assistant plan covering orchestration, input, execution, memory, tools and fallback approaches. |
| [implementation_plan.md](archive/implementation_plan.md) | Early universal-assistant architecture, proposed modules and verification approach. |
| [personal-ai-assistant-final-plan-2.md](archive/personal-ai-assistant-final-plan-2.md) | Expanded earlier product vision and architecture with broad capability ambitions and budget assumptions. |
| [personal-ai-assistant-final-plan.md](archive/personal-ai-assistant-final-plan.md) | Earlier product plan covering technology choices, generalized tools, security and budget. |
| [PROJECT_STATUS.md](archive/PROJECT_STATUS.md) | Historical production-readiness and test claims. Consult current evidence records before relying on any capability. |
| [QUICK_START.md](archive/QUICK_START.md) | Legacy setup, voice commands and operating instructions for the earlier assistant. |
| [TECH_DECISIONS.md](archive/TECH_DECISIONS.md) | Compatibility note pointing to the active architecture-decision and technology-selection documents. |
| [UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md](archive/UNIVERSAL_AUTONOMY_IMPLEMENTATION_SUMMARY.md) | Earlier enhancement report for search, browser sessions, adapters and autonomy. Reported results remain historical. |

## Folder guides

| Document | What it contains |
|---|---|
| [README.md](../legacy/README.md) | Quarantine boundary and inventory for older assistant modules and their separate dependency set. |
| [README.md](../scripts/README.md) | Hook installer, commit-message and link validators, plus manual runner scripts and usage examples. |
| [README.md](../tests/README.md) | Test directory structure, non-GUI check commands, historical reports and the manual desktop-testing boundary. |

## Agent rules and GitHub templates

| Document | What it contains |
|---|---|
| [anti_hallucination_and_testing_rules.md](../.agents/rules/anti_hallucination_and_testing_rules.md) | Additional agent rules for evidence, user-run testing, real Windows behavior and thread/UI safety. |
| [bug_report.md](../.github/ISSUE_TEMPLATE/bug_report.md) | Bug-report form for environment details, reproduction, expected behavior and exact errors. |
| [feature_request.md](../.github/ISSUE_TEMPLATE/feature_request.md) | Feature-request form for goals, scope, authority impact and verification. |
| [pull_request_template.md](../.github/pull_request_template.md) | Pull request summary, change category and contributor checks for hooks, privacy and verification. |

## Keeping the catalog current

When adding a project Markdown file, place it in the appropriate existing folder, add its summary here and link it from the nearest directory index. Preserve original research and task IDs. Mark superseded material clearly and update relative links if a move is authorized.

Before publishing, check Git for untracked documents and inspect the staged file list. Track reviewed project documentation. Keep private settings, credentials, databases, installed third-party packages and generated outputs excluded under [contributor hygiene](../CONTRIBUTING.md#6-hygiene-rules).

The [planning index](planning/00_RESEARCH_INDEX.md) remains the detailed planning reading order. This guide is the repository-wide entry point.
