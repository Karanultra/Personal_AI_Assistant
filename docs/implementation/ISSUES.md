# Complete implementation issue inventory

This file contains every planned issue specification. The [phase guide](README.md), [decisions](DECISIONS.md), [ownership rules](TEAM_WORKFLOW.md), [source coverage](SOURCE_COVERAGE.md) and [GitHub status](GITHUB_STATUS.md) provide shorter views.

The original 90 task IDs, prerequisites and 659-hour baseline are preserved. All tasks remain required for the first release unless the owner explicitly amends scope. The plan adds decision and release work without claiming a revised total estimate. Creating or closing a planning issue does not prove an implemented feature.

| Entry kind | Count |
|---|---:|
| Coordinating trackers | 4 |
| Phases | 15 |
| Original implementation tasks | 90 |
| Owner decisions | 13 |
| Experiments | 8 |
| Mandatory live gates | 7 |
| Release obligations | 10 |
| Total entries | 147 |

## Navigation

**Coordinating issues**

[PLAN](#plan) · [DECISIONS](#decisions) · [VALIDATION](#validation) · [RELEASE](#release)

**Phases**

[P01](#p01) · [P02](#p02) · [P03](#p03) · [P04](#p04) · [P05](#p05) · [P06](#p06) · [P07](#p07) · [P08](#p08) · [P09](#p09) · [P10](#p10) · [P11](#p11) · [P12](#p12) · [P13](#p13) · [P14](#p14) · [P15](#p15)

**Owner decisions**

[D01](#d01) · [D02](#d02) · [D03](#d03) · [D04](#d04) · [D05](#d05) · [D06](#d06) · [D07](#d07) · [D08](#d08) · [D09](#d09) · [D10](#d10) · [D11](#d11) · [D12](#d12) · [D13](#d13)

**Experiments and gates**

[X1](#x1) · [X2](#x2) · [X3](#x3) · [X4](#x4) · [X5](#x5) · [X6](#x6) · [X7](#x7) · [X8](#x8) · [G01](#g01) · [G02](#g02) · [G03](#g03) · [G04](#g04) · [G05](#g05) · [G06](#g06) · [G07](#g07)

**Release obligations**

[R01](#r01) · [R02](#r02) · [R03](#r03) · [R04](#r04) · [R05](#r05) · [R06](#r06) · [R07](#r07) · [R08](#r08) · [R09](#r09) · [R10](#r10)


## PLAN

[GitHub issue #10](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/10)

**Full Windows agent implementation and first release**

**Domain** product. **Type** epic. **Initial status** PLANNED.

### Work and constraints

Track the full researched Windows agent vision. Owner confirmed full planned feature set before first release, owner approval for product/privacy/spending/release, and initially unassigned domain issues.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

### Acceptance and evidence

All 90 original tasks, release additions, X1-X8, G01-G07 and applicable owner decisions have evidence or an explicit owner amendment. No universal Skydive equivalence claim.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [PROJECT_CONTEXT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/PROJECT_CONTEXT.md)
- [REQUIREMENTS_TRACEABILITY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/REQUIREMENTS_TRACEABILITY.md)

### Sub-issues

- [ ] [DECISIONS](#decisions) — Owner decisions and phase approvals
- [ ] [VALIDATION](#validation) — Experiments and mandatory live release evidence
- [ ] [RELEASE](#release) — Release engineering and full-scope readiness
- [ ] [P01](#p01) — Baseline and isolation
- [ ] [P02](#p02) — Live Windows capture
- [ ] [P03](#p03) — Screen semantics
- [ ] [P04](#p04) — Read-only model guidance
- [ ] [P05](#p05) — Safety and cancellation
- [ ] [P06](#p06) — Verified input
- [ ] [P07](#p07) — Supervised autonomous loop
- [ ] [P08](#p08) — Live speech and video
- [ ] [P09](#p09) — Floating interface
- [ ] [P10](#p10) — Cross-application work
- [ ] [P11](#p11) — Browser and documents
- [ ] [P12](#p12) — Memory and replanning
- [ ] [P13](#p13) — Performance
- [ ] [P14](#p14) — Security and reliability
- [ ] [P15](#p15) — Distribution

## DECISIONS

[GitHub issue #11](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/11)

**Owner decisions and phase approvals**

**Domain** product. **Type** epic. **Initial status** PLANNED.

### Work and constraints

Central index of explicit owner choices. Findings and alternatives go into decision issues before dependent implementation, spending or scope changes.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

### Acceptance and evidence

Owner records choice, options/evidence, rationale, affected task IDs, approval date and reopen conditions. Closed without an outcome is not approval.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [16_OPEN_QUESTIONS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/16_OPEN_QUESTIONS.md)
- [ARCHITECTURE_DECISIONS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/ARCHITECTURE_DECISIONS.md)

### Sub-issues

- [ ] [D01](#d01) — Select and qualify the primary live model interface
- [ ] [D02](#d02) — Approve sharing scope and private handoffs
- [ ] [D03](#d03) — Approve hardware and Windows support matrix
- [ ] [D04](#d04) — Approve API budgets and credential handling
- [ ] [D05](#d05) — Approve licensing and repository protection
- [ ] [D06](#d06) — Select packaging signing and update policy
- [ ] [D07](#d07) — Approve retained memory and deletion behavior
- [ ] [D08](#d08) — Approve supported provider and local-model configurations
- [ ] [D09](#d09) — Approve voice focus and emergency-control defaults
- [ ] [D10](#d10) — Approve workflow acceptance and holdout matrix
- [ ] [D11](#d11) — Resolve original prompt coverage and research gaps
- [ ] [D12](#d12) — Approve collaboration and review authority
- [ ] [D13](#d13) — Approve full-feature release and phase entry

## VALIDATION

[GitHub issue #12](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/12)

**Experiments and mandatory live release evidence**

**Domain** validation. **Type** epic. **Initial status** PLANNED.

### Work and constraints

Aggregate real Windows user-run results. Keep source presence, compiled builds, local preview, model awareness and task outcome separate.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

### Acceptance and evidence

Every required case has a recorded configuration, exact build, raw errors, denominator, latency distribution and verdict. All seven mandatory gates pass.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

### Sub-issues

- [ ] [X1](#x1) — Continuous capture
- [ ] [X2](#x2) — Visual grounding
- [ ] [X3](#x3) — Live model understanding
- [ ] [X4](#x4) — Concurrent observation and action
- [ ] [X5](#x5) — Interruption and cancellation
- [ ] [X6](#x6) — Unfamiliar applications
- [ ] [X7](#x7) — Uncertain external effects
- [ ] [X8](#x8) — Packaged installation
- [ ] [G01](#g01) — Observation during slow reasoning
- [ ] [G02](#g02) — Ongoing updates reach and inform the model
- [ ] [G03](#g03) — Correction during processing and execution
- [ ] [G04](#g04) — Stale evidence rejected
- [ ] [G05](#g05) — Immediate Stop and takeover
- [ ] [G06](#g06) — No normal-operation screenshot files
- [ ] [G07](#g07) — Honest mode indication

## RELEASE

[GitHub issue #13](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/13)

**Release engineering and full-scope readiness**

**Domain** release. **Type** epic. **Initial status** PLANNED.

### Work and constraints

Track release obligations that cross milestones, using existing issues where applicable. These additions do not replace baseline tasks or change their estimates.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

### Acceptance and evidence

Every listed release obligation and first-release owner approval is complete for the frozen artifact.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)

### Sub-issues

- [ ] [R01](#r01) — Build native helpers reproducibly in Windows CI
- [ ] [R02](#r02) — Audit dependency licenses and release contents
- [ ] [R03](#r03) — Review security boundaries and repository exposure
- [ ] [R04](#r04) — Verify crash recovery and version migration
- [ ] [R05](#r05) — Validate accessibility and operator documentation
- [ ] [R06](#r06) — Rehearse signed release and rollback process
- [ ] [R07](#r07) — Audit full release scope against sources
- [ ] [R08](#r08) — Approve the first full-feature release candidate
- [ ] [R09](#r09) — Validate graphics and operating-system matrix
- [ ] [R10](#r10) — Complete contribution and repository controls

## P01

[GitHub issue #14](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/14)

**Baseline and isolation**

**Domain** foundation. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P01 task group. 4 original tasks and 17 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 17 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P01 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P01-T01](#p01-t01) — Inventory runtime paths
- [ ] [P01-T02](#p01-t02) — Isolate startup
- [ ] [P01-T03](#p01-t03) — Bound GUI recovery
- [ ] [P01-T04](#p01-t04) — Verify live capabilities

## P02

[GitHub issue #15](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/15)

**Live Windows capture**

**Domain** capture. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P02 task group. 5 original tasks and 26 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 26 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P02 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P02-T01](#p02-t01) — Create capture helper
- [ ] [P02-T02](#p02-t02) — Publish fresh surfaces
- [ ] [P02-T03](#p02-t03) — Restrict transport
- [ ] [P02-T04](#p02-t04) — Expose local preview
- [ ] [P02-T05](#p02-t05) — Enforce temporary frame storage

## P03

[GitHub issue #16](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/16)

**Screen semantics**

**Domain** perception. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P03 task group. 5 original tasks and 32 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 32 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P03 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P03-T01](#p03-t01) — Read real controls
- [ ] [P03-T02](#p03-t02) — Invalidate on changes
- [ ] [P03-T03](#p03-t03) — Map coordinates
- [ ] [P03-T04](#p03-t04) — Merge evidence
- [ ] [P03-T05](#p03-t05) — Discover capabilities in unfamiliar apps

## P04

[GitHub issue #17](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/17)

**Read-only model guidance**

**Domain** providers. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P04 task group. 5 original tasks and 30 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 30 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P04 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P04-T01](#p04-t01) — Constrain proposals
- [ ] [P04-T02](#p04-t02) — Compare sampled guidance
- [ ] [P04-T03](#p04-t03) — Draw a safe preview
- [ ] [P04-T04](#p04-t04) — Prototype ongoing native model input
- [ ] [P04-T05](#p04-t05) — Extend the proposal and verdict schemas

## P05

[GitHub issue #18](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/18)

**Safety and cancellation**

**Domain** safety. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P05 task group. 5 original tasks and 34 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 34 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P05 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P05-T01](#p05-t01) — Make policy mandatory
- [ ] [P05-T02](#p05-t02) — Build trusted consent
- [ ] [P05-T03](#p05-t03) — Establish emergency control
- [ ] [P05-T04](#p05-t04) — Secure key handling
- [ ] [P05-T05](#p05-t05) — Protect consequential effects across interruptions

## P06

[GitHub issue #19](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/19)

**Verified input**

**Domain** input. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P06 task group. 5 original tasks and 39 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 39 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P06 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P06-T01](#p06-t01) — Bind one target to a healthy candidate stream, scene, scope and current instruction
- [ ] [P06-T02](#p06-t02) — Bound physical transitions
- [ ] [P06-T03](#p06-t03) — Verify editor content
- [ ] [P06-T04](#p06-t04) — Control pointer and selection
- [ ] [P06-T05](#p06-t05) — Constrain clipboard operations

## P07

[GitHub issue #20](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/20)

**Supervised autonomous loop**

**Domain** planner. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P07 task group. 6 original tasks and 42 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 42 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P07 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P07-T01](#p07-t01) — Plan goals
- [ ] [P07-T02](#p07-t02) — Schedule events
- [ ] [P07-T03](#p07-t03) — Detect failure and recover
- [ ] [P07-T04](#p07-t04) — Close the goal
- [ ] [P07-T05](#p07-t05) — Plan by outcomes and evidence
- [ ] [P07-T06](#p07-t06) — Track identity across related requests

## P08

[GitHub issue #21](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/21)

**Live speech and video**

**Domain** audio. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P08 task group. 7 original tasks and 54 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 54 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P08 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P08-T01](#p08-t01) — Acquire microphone
- [ ] [P08-T02](#p08-t02) — Connect native live input
- [ ] [P08-T03](#p08-t03) — Support speech correction
- [ ] [P08-T04](#p08-t04) — Disconnect safely
- [ ] [P08-T05](#p08-t05) — Integrate concurrent correction delivery
- [ ] [P08-T06](#p08-t06) — Enforce stream and action freshness
- [ ] [P08-T07](#p08-t07) — Prove native transport failure handling

## P09

[GitHub issue #22](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/22)

**Floating interface**

**Domain** desktop. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P09 task group. 5 original tasks and 22 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 22 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P09 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P09-T01](#p09-t01) — Launch and onboard
- [ ] [P09-T02](#p09-t02) — Steer in place
- [ ] [P09-T03](#p09-t03) — Check overlay behavior
- [ ] [P09-T04](#p09-t04) — Expose live capability and fallback status
- [ ] [P09-T05](#p09-t05) — Review ambiguous and consequential requests

## P10

[GitHub issue #23](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/23)

**Cross-application work**

**Domain** workflows. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P10 task group. 7 original tasks and 72 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 72 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P10 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P10-T01](#p10-t01) — Launch and identify
- [ ] [P10-T02](#p10-t02) — Handoff evidence
- [ ] [P10-T03](#p10-t03) — Handle refusal
- [ ] [P10-T04](#p10-t04) — Discover and manage windows
- [ ] [P10-T05](#p10-t05) — Expose supported Windows controls
- [ ] [P10-T06](#p10-t06) — Resolve and organize scoped items
- [ ] [P10-T07](#p10-t07) — Protect file lifecycle changes

## P11

[GitHub issue #24](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/24)

**Browser and documents**

**Domain** browser. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P11 task group. 13 original tasks and 135 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 135 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P11 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P11-T01](#p11-t01) — Scope browser
- [ ] [P11-T02](#p11-t02) — Support extended input
- [ ] [P11-T03](#p11-t03) — Create a document
- [ ] [P11-T04](#p11-t04) — Block indirect requests
- [ ] [P11-T05](#p11-t05) — Track tabs by identity
- [ ] [P11-T06](#p11-t06) — Navigate dynamic sites and forms
- [ ] [P11-T07](#p11-t07) — Gate document transfers
- [ ] [P11-T08](#p11-t08) — Disambiguate recipients and drafts
- [ ] [P11-T09](#p11-t09) — Guard sends, attachments and calls
- [ ] [P11-T10](#p11-t10) — Compare offerings and verify cart changes
- [ ] [P11-T11](#p11-t11) — Bind order review and reconciliation
- [ ] [P11-T12](#p11-t12) — Verify research and office artifacts
- [ ] [P11-T13](#p11-t13) — Scope development assistance

## P12

[GitHub issue #25](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/25)

**Memory and replanning**

**Domain** memory. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P12 task group. 8 original tasks and 51 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 51 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P12 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P12-T01](#p12-t01) — Bound context
- [ ] [P12-T02](#p12-t02) — Handle evolving goals
- [ ] [P12-T03](#p12-t03) — Add local inference
- [ ] [P12-T04](#p12-t04) — Integrate OpenAI
- [ ] [P12-T05](#p12-t05) — Integrate Claude
- [ ] [P12-T06](#p12-t06) — Integrate OpenRouter
- [ ] [P12-T07](#p12-t07) — Integrate custom
- [ ] [P12-T08](#p12-t08) — Admit extensible integrations

## P13

[GitHub issue #26](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/26)

**Performance**

**Domain** performance. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P13 task group. 3 original tasks and 11 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 11 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P13 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p13-performance)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P13-T01](#p13-t01) — Separate stage metrics
- [ ] [P13-T02](#p13-t02) — Adapt optional OCR and fallback workload only
- [ ] [P13-T03](#p13-t03) — Bound resource use

## P14

[GitHub issue #27](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/27)

**Security and reliability**

**Domain** validation. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P14 task group. 7 original tasks and 60 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 60 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P14 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P14-T01](#p14-t01) — Audit permissions
- [ ] [P14-T02](#p14-t02) — Audit cancellation
- [ ] [P14-T03](#p14-t03) — Audit privacy
- [ ] [P14-T04](#p14-t04) — Review coverage
- [ ] [P14-T05](#p14-t05) — Qualify mandatory live release
- [ ] [P14-T06](#p14-t06) — Evaluate unfamiliar apps and redirection
- [ ] [P14-T07](#p14-t07) — Audit workflow accuracy and duplicate protection

## P15

[GitHub issue #28](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/28)

**Distribution**

**Domain** release. **Type** phase. **Initial status** PLANNED.

### Work and constraints

Own the P15 task group. 5 original tasks and 34 baseline hours. Dependencies govern order, including early P05-T04 before live provider authentication. Freeze shared contracts before parallel edits.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Parent** [PLAN](ISSUES.md#plan).

**Baseline estimate** 34 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

P15 source and actual acceptance evidence reviewed by the owner. Child issues stay open until evidence exists. Owner records phase entry and exit; P03 is not authorized by this plan.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

### Sub-issues

- [ ] [P15-T01](#p15-t01) — Lock build
- [ ] [P15-T02](#p15-t02) — Prepare packages
- [ ] [P15-T03](#p15-t03) — Protect releases
- [ ] [P15-T04](#p15-t04) — Document support
- [ ] [P15-T05](#p15-t05) — Rehearse nondeveloper installation

## P01-T01

[GitHub issue #29](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/29)

**Inventory runtime paths**

**Domain** foundation. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Inventory runtime paths. Map imports and optional packages. Exclude databases, recordings and keys.

**Files and symbols** `README.md` · `requirements.txt` · `.gitignore` · Release inventory and dependency groups (documentation).

**Preserved prerequisite text** Planning baseline · workspace + Git index.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Owner decisions** [D12](ISSUES.md#d12).

**Parent** [P01](ISSUES.md#p01).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review a clean file listing against imports → All required modules have a source and dependency group. No private files.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P01-T02

[GitHub issue #30](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/30)

**Isolate startup**

**Domain** foundation. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Isolate startup. Construct only the idle coordinator. Defer legacy imports and hardware access.

**Files and symbols** `main.py` · `runtime/session.py` · AssistantMainWindow.start, SessionController.create.

**Preserved prerequisite text** P01-T01 · PySide6.

**Dependencies** [P01-T01](ISSUES.md#p01-t01)

**Parent** [P01](ISSUES.md#p01).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Open then quit offline with devices disabled → No prompt, media, process launch or traffic. No legacy global is initialized.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P01-T03

[GitHub issue #31](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/31)

**Bound GUI recovery**

**Domain** foundation. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Bound GUI recovery. Revoke first, recover controls on deadline, ignore late replies.

**Files and symbols** `desktop_ui/watchdog.py` · `runtime/lifecycle.py` · UiWatchdog.expire, Lifecycle.close.

**Preserved prerequisite text** P01-T02 · Qt timers.

**Dependencies** [P01-T02](ISSUES.md#p01-t02)

**Parent** [P01](ISSUES.md#p01).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Cancel a real slow operation and close the panel → Stop is accessible and controls recover within 15 s.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P01-T04

[GitHub issue #32](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/32)

**Verify live capabilities**

**Domain** providers. **Type** task. **Initial status** PARTIALLY IMPLEMENTED in recorded source; account and runtime eligibility unknown.

### Work and constraints

Verify live capabilities

Record six capabilities, exact endpoint/transport/model, documentation, account access and acknowledgement semantics. Requires the documented provider and existing local ownership contracts.

**Files and symbols** providers/catalog.py, providers/base.py. ModelCatalog.qualify.

**Preserved prerequisite text** P01-T01.

**Dependencies** [P01-T01](ISSUES.md#p01-t01)

**Owner decisions** [D01](ISSUES.md#d01).

**Parent** [P01](ISSUES.md#p01).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

User reviews official evidence and later checks actual account eligibility without desktop control. → Unknown or sampled routes cannot gain live eligibility.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p01-baseline-and-isolation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P02-T01

[GitHub issue #33](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/33)

**Create capture helper**

**Domain** capture. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Create capture helper. Validate feature support, user picker and one explicitly selected surface.

**Files and symbols** `native/capture_host/CMakeLists.txt` · `native/capture_host/main.cpp` · CaptureHost.start, CaptureHost.stop.

**Preserved prerequisite text** P01 · Windows SDK, C++/WinRT, MSVC.

**Dependencies** [P01-T01](ISSUES.md#p01-t01), [P01-T02](ISSUES.md#p01-t02), [P01-T03](ISSUES.md#p01-t03), [P01-T04](ISSUES.md#p01-t04)

**Parent** [P02](ISSUES.md#p02).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Cancel picker, then select Notepad and close it → No frame before grant. Source loss releases the session.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P02-T02

[GitHub issue #34](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/34)

**Publish fresh surfaces**

**Domain** capture. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Publish fresh surfaces. Timestamp valid content, publish generations and reference-count three slots.

**Files and symbols** `native/capture_host/frames.cpp` · `perception/frames.py` · FramePool.publish, FrameReader.latest.

**Preserved prerequisite text** P02-T01 · WGC, D3D11, mapping.

**Dependencies** [P02-T01](ISSUES.md#p02-t01)

**Parent** [P02](ISSUES.md#p02).

**Baseline estimate** 7 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Move a selected window's contents under a busy reader → Frames stay coherent, memory bounded and timestamps advance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P02-T03

[GitHub issue #35](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/35)

**Restrict transport**

**Domain** safety. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Restrict transport. Bind one peer to the session, bound lengths and reject wrong versions.

**Files and symbols** `runtime/ipc.py` · `native/common/channel.hpp` · LocalChannel.connect, Channel.validate.

**Preserved prerequisite text** P02-T02 · Windows ACL, named pipes.

**Dependencies** [P02-T02](ISSUES.md#p02-t02)

**Parent** [P02](ISSUES.md#p02).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Review access permissions and try a second real client → Unrecognized peer rejected. No external listener.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P02-T04

[GitHub issue #36](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/36)

**Expose local preview**

**Domain** capture. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Expose local preview. Display the newest copy and distinct acquisition and display counters.

**Files and symbols** `desktop_ui/preview.py` · `runtime/metrics.py` · Preview.present, Timelines.record.

**Preserved prerequisite text** P02-T03 · Qt queued signals, QPC.

**Dependencies** [P02-T03](ISSUES.md#p02-t03)

**Parent** [P02](ISSUES.md#p02).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Perform X1 including resize and stop → Preview changes during motion. No frame survives Stop.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P02-T05

[GitHub issue #37](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/37)

**Enforce temporary frame storage**

**Domain** safety. **Type** task. **Initial status** IMPLEMENTED in recorded source; build and manual evidence pending.

### Work and constraints

Enforce temporary frame storage

Use bounded memory and in-memory encoding. Disable SDK frame caches, spools and image diagnostics. Requires the documented provider and existing local ownership contracts.

**Files and symbols** native/capture_host/frames.cpp, perception/frames.py, perception/privacy.py. FramePool.release, Disclosure.filter.

**Preserved prerequisite text** P02-T04.

**Dependencies** [P02-T04](ISSUES.md#p02-t04)

**Parent** [P02](ISSUES.md#p02).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Apply G06 write tracing to the capture and preview paths available in P02. Repeat with transport in P08 and the entire release candidate in P14-T05. → Zero application-originated screenshot files, including temporary/deleted artifacts.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p02-live-windows-capture)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P03-T01

[GitHub issue #38](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/38)

**Read real controls**

**Domain** perception. **Type** task. **Initial status** PENDING.

### Work and constraints

Read real controls. Isolate a windowless worker. Return bounded, plain descriptors and focus identity.

**Files and symbols** `native/automation_host/CMakeLists.txt` · `native/automation_host/main.cpp` · `native/automation_host/tree.cpp` · AutomationHost.start, UiaReader.read.

**Preserved prerequisite text** P02 · Win32 UIA, COM MTA.

**Dependencies** [P02-T01](ISSUES.md#p02-t01), [P02-T02](ISSUES.md#p02-t02), [P02-T03](ISSUES.md#p02-t03), [P02-T04](ISSUES.md#p02-t04), [P02-T05](ISSUES.md#p02-t05)

**Parent** [P03](ISSUES.md#p03).

**Baseline estimate** 7 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Inspect two real windows with identical button labels → Each descriptor maps to the right PID, start time and window. No invented elements.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P03-T02

[GitHub issue #39](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/39)

**Invalidate on changes**

**Domain** perception. **Type** task. **Initial status** PENDING.

### Work and constraints

Invalidate on changes. Watch focus, layout, structure, close and password state. Remove handlers on owner.

**Files and symbols** `native/automation_host/events.cpp` · `runtime/windows.py` · UiaEvents.subscribe, WindowIndex.invalidate.

**Preserved prerequisite text** P03-T01 · WinEvent, UIA.

**Dependencies** [P03-T01](ISSUES.md#p03-t01)

**Parent** [P03](ISSUES.md#p03).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Change focus and close a subscribed app → Stale IDs rejected and handles released.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P03-T03

[GitHub issue #40](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/40)

**Map coordinates**

**Domain** perception. **Type** task. **Initial status** PENDING.

### Work and constraints

Map coordinates. Invert crop, scaling, letterboxing and virtual desktop origin.

**Files and symbols** `perception/geometry.py` · DisplayMap.to_desktop, DisplayMap.invalidate.

**Preserved prerequisite text** P03-T02 · Per-monitor DPI, Win32.

**Dependencies** [P03-T02](ISSUES.md#p03-t02)

**Owner decisions** [D03](ISSUES.md#d03).

**Parent** [P03](ISSUES.md#p03).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Move target between available DPI scales and rotate when possible → Mark remains inside intended control or is withdrawn.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P03-T04

[GitHub issue #41](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/41)

**Merge evidence**

**Domain** perception. **Type** task. **Initial status** PENDING.

### Work and constraints

Merge evidence. Rank current unique semantics, then local visible text regions. Preserve uncertainty.

**Files and symbols** `perception/fusion.py` · `perception/ocr.py` · Grounder.resolve, OcrReader.regions.

**Preserved prerequisite text** P03-T03 · UIA, optional Tesseract.

**Dependencies** [P03-T03](ISSUES.md#p03-t03)

**Parent** [P03](ISSUES.md#p03).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Try duplicate names and a custom canvas → Choose a real single region or abstain. Zero synthetic targets.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P03-T05

[GitHub issue #42](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/42)

**Discover capabilities in unfamiliar apps**

**Domain** perception. **Type** task. **Initial status** PENDING.

### Work and constraints

Discover capabilities in unfamiliar apps. Fuse role, state, allowed patterns, visible labels and provenance without app scripts.

**Files and symbols** `perception/affordances.py` · AffordanceIndex.build.

**Preserved prerequisite text** P03-T04 · UIA, Win32, visual regions.

**Dependencies** [P03-T04](ISSUES.md#p03-t04)

**Parent** [P03](ISSUES.md#p03).

**Baseline estimate** 10 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Compare an unfamiliar editor and canvas with ambiguous controls → Resolve a unique visible element or ask. No invented coordinates.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p03-screen-semantics)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P04-T01

[GitHub issue #43](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/43)

**Constrain proposals**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Constrain proposals. Define schema version and gate both pixels and text before export.

**Files and symbols** `runtime/contracts.py` · `perception/privacy.py` · ActionEnvelope.parse, Disclosure.filter.

**Preserved prerequisite text** P03 · Pydantic, UIA.

**Dependencies** [P03-T01](ISSUES.md#p03-t01), [P03-T02](ISSUES.md#p03-t02), [P03-T03](ISSUES.md#p03-t03), [P03-T04](ISSUES.md#p03-t04), [P03-T05](ISSUES.md#p03-t05)

**Owner decisions** [D02](ISSUES.md#d02).

**Parent** [P04](ISSUES.md#p04).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Inspect local disclosure with a separate private window → No unrelated region or password text admitted.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P04-T02

[GitHub issue #44](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/44)

**Compare sampled guidance**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Compare sampled guidance. Require P05-T04 before authentication. Use opt-in sampled Gemini Guide only, label live AI unavailable and buffer complete output.

**Files and symbols** `providers/base.py` · `providers/gemini.py` · ProviderSession.propose, GeminiAdapter.stream.

**Preserved prerequisite text** P04-T05 + P05-T04 · google-genai, credential vault.

**Dependencies** [P04-T05](ISSUES.md#p04-t05), [P05-T04](ISSUES.md#p05-t04)

**Parent** [P04](ISSUES.md#p04).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Use a public view and decline cloud consent in another run → One valid proposal or explicit unavailable state. No unauthorized transfer.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P04-T03

[GitHub issue #45](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/45)

**Draw a safe preview**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Draw a safe preview. Show only a current region. Disable mutation at dispatcher boundary.

**Files and symbols** `desktop_ui/overlay.py` · GuideOverlay.mark, GuideOverlay.clear.

**Preserved prerequisite text** P04-T04 + P04-T05 · PySide6, geometry.

**Dependencies** [P04-T04](ISSUES.md#p04-t04), [P04-T05](ISSUES.md#p04-t05)

**Parent** [P04](ISSUES.md#p04).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Perform X2 with real accessible and ambiguous targets → First Guide demo passes without clicks. Invalid marks disappear.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P04-T04

[GitHub issue #46](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/46)

**Prototype ongoing native model input**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Prototype ongoing native model input

Bind a supported native stream to redacted approved pixels. Keep send/receive independent of reasoning. This is a feasibility slice. Requires the documented provider and existing local ownership contracts.

**Files and symbols** providers/live_transport.py, native/capture_host/stream.cpp, providers/gemini_live.py. LiveTransport.open, publish_media, receive_events.

**Preserved prerequisite text** P04-T01 + P01-T04 + P05-T04 + P02-T05.

**Dependencies** [P04-T01](ISSUES.md#p04-t01), [P01-T04](ISSUES.md#p01-t04), [P05-T04](ISSUES.md#p05-t04), [P02-T05](ISSUES.md#p02-t05)

**Owner decisions** [D01](ISSUES.md#d01).

**Parent** [P04](ISSUES.md#p04).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

User performs read-only G01/G02 with real changes during a pending model task. → Actual changed-screen awareness during work, bounded media, no broader source. Otherwise capability remains blocked.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P04-T05

[GitHub issue #47](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/47)

**Extend the proposal and verdict schemas**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Extend the proposal and verdict schemas. Bind the extended tagged union and reject extra fields, stale references and empty proof.

**Files and symbols** `runtime/contracts.py` · ActionEnvelope.parse, Verdict.validate.

**Preserved prerequisite text** P04-T01 · Pydantic, local ID registry.

**Dependencies** [P04-T01](ISSUES.md#p04-t01)

**Parent** [P04](ISSUES.md#p04).

**Baseline estimate** 7 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Review complete and incomplete provider output → Every kind has a result contract and partial output never reaches input.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p04-read-only-model-guidance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P05-T01

[GitHub issue #48](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/48)

**Make policy mandatory**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Make policy mandatory. Close legacy bypasses and deny unknown effects including shortcut equivalents.

**Files and symbols** `runtime/policy.py` · `guardrails.py` · `tool_registry.py` · `agent_engine.py` · Policy.assess, GuardrailManager.check_and_authorize, ToolRegistry.execute_tool, AgentEngine.process_query.

**Preserved prerequisite text** P04-T03 + P04-T04 + P04-T05 · Effect taxonomy.

**Dependencies** [P04-T03](ISSUES.md#p04-t03), [P04-T04](ISSUES.md#p04-t04), [P04-T05](ISSUES.md#p04-t05)

**Parent** [P05](ISSUES.md#p05).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review every registered route and request a harmless blocked operation → All paths converge before dispatch. No old worker can mutate.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P05-T02

[GitHub issue #49](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/49)

**Build trusted consent**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Build trusted consent. Bind the exact effect and destination, invalidate on changes.

**Files and symbols** `desktop_ui/approval.py` · `runtime/grants.py` · ReviewDialog.present, GrantStore.consume.

**Preserved prerequisite text** P05-T01 · Local UI, monotonic expiry.

**Dependencies** [P05-T01](ISSUES.md#p05-t01)

**Owner decisions** [D02](ISSUES.md#d02).

**Parent** [P05](ISSUES.md#p05).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Decline, then alter the proposed target during review → No reuse, automatic timeout approval or approval by model.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P05-T03

[GitHub issue #50](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/50)

**Establish emergency control**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Establish emergency control. Separate stop listener from UIA and inference. Distinguish own and physical input.

**Files and symbols** `native/automation_host/control.cpp` · `runtime/interrupt.py` · StopGate.revoke, InterruptManager.pause.

**Preserved prerequisite text** P05-T02 · Win32 hotkey, interlocked state.

**Dependencies** [P05-T02](ISSUES.md#p05-t02)

**Owner decisions** [D09](ISSUES.md#d09).

**Parent** [P05](ISSUES.md#p05).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Conflict the shortcut and cancel a pending model request → Act disabled on conflict. Old replies ignored. No physical action yet.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P05-T04

[GitHub issue #51](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/51)

**Secure key handling**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Secure key handling. Complete before P04-T02 and P04-T04. Keep handles only in settings.

**Files and symbols** `storage/secrets.py` · `config.py` · SecretVault.load, ProviderSettings.resolve.

**Preserved prerequisite text** P01 · User DPAPI, configuration validation.

**Dependencies** [P01-T01](ISSUES.md#p01-t01), [P01-T02](ISSUES.md#p01-t02), [P01-T03](ISSUES.md#p01-t03), [P01-T04](ISSUES.md#p01-t04)

**Owner decisions** [D04](ISSUES.md#d04).

**Parent** [P05](ISSUES.md#p05).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect storage and an offline restart with missing credentials → No plaintext in logs, profiles or error exports. Cloud stays disabled on failure.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P05-T05

[GitHub issue #52](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/52)

**Protect consequential effects across interruptions**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Protect consequential effects across interruptions. Reserve exact effects before admission and quarantine unknown attempts across restarts.

**Files and symbols** `storage/pending.py` · PendingEffects.reserve, reconcile.

**Preserved prerequisite text** P05-T03 + P04-T05 · Policy, DPAPI, explicit storage consent.

**Dependencies** [P05-T03](ISSUES.md#p05-t03), [P04-T05](ISSUES.md#p04-t05)

**Parent** [P05](ISSUES.md#p05).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Interrupt a permitted harmless external test and reopen → No replay. Missing storage, consent or evidence blocks further commitment.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p05-safety-and-cancellation)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P06-T01

[GitHub issue #53](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/53)

**Bind one target to a healthy candidate stream, scene, scope and current instruction**

**Domain** input. **Type** task. **Initial status** PENDING.

### Work and constraints

Bind one target to a healthy candidate stream, scene, scope and current instruction. Re-read target, check occlusion, integrity and cancellation at last responsible moment.

**Files and symbols** `runtime/dispatch.py` · `native/automation_host/input.cpp` · Dispatcher.commit, InputPort.apply.

**Preserved prerequisite text** P05 · UIA, SendInput, local grant.

**Dependencies** [P05-T01](ISSUES.md#p05-t01), [P05-T02](ISSUES.md#p05-t02), [P05-T03](ISSUES.md#p05-t03), [P05-T04](ISSUES.md#p05-t04), [P05-T05](ISSUES.md#p05-t05)

**Parent** [P06](ISSUES.md#p06).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Move focus before typing in a disposable blank editor → Mismatched focus blocks dispatch. Only one valid operation is issued.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P06-T02

[GitHub issue #54](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/54)

**Bound physical transitions**

**Domain** input. **Type** task. **Initial status** PENDING.

### Work and constraints

Bound physical transitions. Track modifiers and mouse ownership per interruptible segment.

**Files and symbols** `native/automation_host/held.cpp` · HeldInput.release_owned, HeldInput.step.

**Preserved prerequisite text** P06-T01 · Win32 input.

**Dependencies** [P06-T01](ISSUES.md#p06-t01)

**Parent** [P06](ISSUES.md#p06).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Stop while entering a long benign phrase → No stuck modifier or new input after revocation. Report delivered prefix.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P06-T03

[GitHub issue #55](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/55)

**Verify editor content**

**Domain** input. **Type** task. **Initial status** PENDING.

### Work and constraints

Verify editor content. Compare expected content and active document after delivery.

**Files and symbols** `runtime/verify.py` · `runtime/evidence.py` · Verifier.check, EvidenceLedger.record.

**Preserved prerequisite text** P06-T02 · Fresh UIA or independent readback.

**Dependencies** [P06-T02](ISSUES.md#p06-t02)

**Parent** [P06](ISSUES.md#p06).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Manually alter the text before readback → Mismatch returns Failed or Unknown. Delivery alone never verifies.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P06-T04

[GitHub issue #56](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/56)

**Control pointer and selection**

**Domain** input. **Type** task. **Initial status** PENDING.

### Work and constraints

Control pointer and selection. Separate hover from annotations and bind exact source ranges and revision.

**Files and symbols** `runtime/selection.py` · SelectionPort.resolve, verify.

**Preserved prerequisite text** P06-T03 · UIA ranges, geometry, input ownership.

**Dependencies** [P06-T03](ISSUES.md#p06-t03)

**Owner decisions** [D09](ISSUES.md#d09).

**Parent** [P06](ISSUES.md#p06).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Move the target and edit the source → Stale selection rejected. Newly resolved selection matches the requested text.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P06-T05

[GitHub issue #57](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/57)

**Constrain clipboard operations**

**Domain** input. **Type** task. **Initial status** PENDING.

### Work and constraints

Constrain clipboard operations. Prefer private transfer. Check formats, exact source and destination, conditional restore and cut risk.

**Files and symbols** `runtime/clipboard.py` · ClipboardPort.transfer.

**Preserved prerequisite text** P06-T04 · Local clipboard sequence, policy.

**Dependencies** [P06-T04](ISSUES.md#p06-t04)

**Parent** [P06](ISSUES.md#p06).

**Baseline estimate** 9 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Change clipboard externally before paste in a disposable editor → No foreign paste or overwrite. Verify both sides after a cut.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p06-verified-input)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T01

[GitHub issue #58](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/58)

**Plan goals**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Plan goals. Decompose constraints into independently verifiable outcomes. Propose one eligible step.

**Files and symbols** `runtime/planner.py` · `runtime/generate.py` · TaskPlanner.revise, ActionGenerator.next.

**Preserved prerequisite text** P06 · Current goal, provider.

**Dependencies** [P06-T01](ISSUES.md#p06-t01), [P06-T02](ISSUES.md#p06-t02), [P06-T03](ISSUES.md#p06-t03), [P06-T04](ISSUES.md#p06-t04), [P06-T05](ISSUES.md#p06-t05)

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Request two edits without special keywords → Checklist contains both effects with relevant predicates.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T02

[GitHub issue #59](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/59)

**Schedule events**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Schedule events. Order by revision and priority, reject late work and reserve control capacity.

**Files and symbols** `runtime/events.py` · `runtime/scheduler.py` · EventManager.publish, Scheduler.advance.

**Preserved prerequisite text** P07-T01 · asyncio, single state owner.

**Dependencies** [P07-T01](ISSUES.md#p07-t01)

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Check the scheduler during a real delayed response, reserving full X4 for P08-T07 → One pending mutation maximum and no stale target accepted.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T03

[GitHub issue #60](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/60)

**Detect failure and recover**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Detect failure and recover. Handle busy UI, popup, stale target, unknown effect and retry limits.

**Files and symbols** `runtime/recovery.py` · RecoveryManager.classify, RecoveryManager.replan.

**Preserved prerequisite text** P07-T02 · Evidence ledger.

**Dependencies** [P07-T02](ISSUES.md#p07-t02)

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Interrupt with a real dialog and repeat an unavailable operation → Bounded wait or clear help request. No uncertain replay.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T04

[GitHub issue #61](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/61)

**Close the goal**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Close the goal. Check every predicate, preserve partial progress and cap duration.

**Files and symbols** `runtime/session.py` · `runtime/limits.py` · SessionController.finish, Limits.admit.

**Preserved prerequisite text** P07-T03 · Time and effect budgets.

**Dependencies** [P07-T03](ISSUES.md#p07-t03)

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Cancel halfway through two independent requested edits → Partial status agrees with actual editor and limits terminate work.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T05

[GitHub issue #62](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/62)

**Plan by outcomes and evidence**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Plan by outcomes and evidence. Infer constraints and references, rank safe routes, track progress and invalidate dependent work.

**Files and symbols** `runtime/goals.py` · GoalGraph.reconcile, choose.

**Preserved prerequisite text** P07-T04 + P03-T05 + P04-T05 · Grounding, task limits, local catalog.

**Dependencies** [P07-T04](ISSUES.md#p07-t04), [P03-T05](ISSUES.md#p03-t05), [P04-T05](ISSUES.md#p04-t05)

**Owner decisions** [D10](ISSUES.md#d10).

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Paraphrase an unfamiliar two-app task and introduce a modal → Fresh plan or clarification with no app-name routing.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P07-T06

[GitHub issue #63](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/63)

**Track identity across related requests**

**Domain** planner. **Type** task. **Initial status** PENDING.

### Work and constraints

Track identity across related requests. Retain bounded session references to created objects and provenance, never their permissions.

**Files and symbols** `runtime/references.py` · ReferenceSet.record, resolve.

**Preserved prerequisite text** P07-T05 · Task ledger, scope epochs.

**Dependencies** [P07-T05](ISSUES.md#p07-t05)

**Parent** [P07](ISSUES.md#p07).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Reorder and replace similar objects before a follow-up → Preserve IDs, refuse substitutes and forget them on Stop.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p07-supervised-autonomous-loop)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T01

[GitHub issue #64](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/64)

**Acquire microphone**

**Domain** audio. **Type** task. **Initial status** PENDING.

### Work and constraints

Acquire microphone. Require explicit device grant. Bound PCM, detect gaps and discard revoked audio.

**Files and symbols** `audio/session.py` · `audio/vad.py` · AudioSession.capture, VoiceDetector.update.

**Preserved prerequisite text** P07 · PyAudio, energy detection.

**Dependencies** [P07-T01](ISSUES.md#p07-t01), [P07-T02](ISSUES.md#p07-t02), [P07-T03](ISSUES.md#p07-t03), [P07-T04](ISSUES.md#p07-t04), [P07-T05](ISSUES.md#p07-t05), [P07-T06](ISSUES.md#p07-t06)

**Owner decisions** [D02](ISSUES.md#d02).

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Speak, mute and remove the device → No transmission while muted. Gaps invalidate partial instructions.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T02

[GitHub issue #65](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/65)

**Connect native live input**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Connect native live input. Reuse the approved redacted video track from P04-T04. Schedule send, receive, typed steering, optional audio and usage independently of planning and tool waits. No periodic image substitution.

**Files and symbols** `providers/live_transport.py` · `providers/gemini_live.py` · `providers/usage.py` · LiveTransport.open, GeminiLiveAdapter.open, UsageLedger.reserve.

**Preserved prerequisite text** P08-T01 + P04-T04 + P02-T05 · eligible native media SDK, bounded buffers.

**Dependencies** [P08-T01](ISSUES.md#p08-t01), [P04-T04](ISSUES.md#p04-t04), [P02-T05](ISSUES.md#p02-t05)

**Owner decisions** [D01](ISSUES.md#d01), [D04](ISSUES.md#d04).

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 15 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

With a user-approved route observe changes during pending reasoning, then deny sharing or exhaust budget → Distinct submission and awareness records, continued permitted video, immediate admission lock on loss. No qualifying route means blocked. Full X3 follows T06.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T03

[GitHub issue #66](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/66)

**Support speech correction**

**Domain** audio. **Type** task. **Initial status** PENDING.

### Work and constraints

Support speech correction. Cancel speech playback and old grants at correction onset.

**Files and symbols** `audio/transcribe.py` · `audio/output.py` · `voice_engine.py` · Transcriber.partial, VoiceOutput.stop, VoiceManager.stop_listening.

**Preserved prerequisite text** P08-T02 · Optional faster-whisper, local TTS.

**Dependencies** [P08-T02](ISSUES.md#p08-t02)

**Owner decisions** [D09](ISSUES.md#d09).

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Talk over a reply and change a pending target → No self-authorization. Correction applies once to the right task.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T04

[GitHub issue #67](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/67)

**Disconnect safely**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Disconnect safely. Close streams and reset revision before any approved change.

**Files and symbols** `providers/manager.py` · `providers/catalog.py` · ProviderManager.switch, ModelCatalog.resolve.

**Preserved prerequisite text** P08-T03 · Capability metadata, session ID.

**Dependencies** [P08-T03](ISSUES.md#p08-t03)

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Disconnect an active real session and change providers → No replay, no automatic reconnection and no private context leakage.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T05

[GitHub issue #68](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/68)

**Integrate concurrent correction delivery**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Integrate concurrent correction delivery

Revoke locally at correction onset and deliver revised intent through the supported provider mechanism while media continues. Requires the documented provider and existing local ownership contracts.

**Files and symbols** runtime/interrupt.py, providers/manager.py, providers/live_transport.py. InterruptManager.correct, LiveTransport.submit_correction.

**Preserved prerequisite text** P08-T04 + P04-T04.

**Dependencies** [P08-T04](ISSUES.md#p08-t04), [P04-T04](ISSUES.md#p04-t04)

**Owner decisions** [D01](ISSUES.md#d01).

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

User performs G03/G05 with typed and spoken changes during processing and execution. → Old revisions rejected, actual revised behavior observed, unsupported correction paths blocked.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T06

[GitHub issue #69](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/69)

**Enforce stream and action freshness**

**Domain** safety. **Type** task. **Initial status** PENDING.

### Work and constraints

Enforce stream and action freshness

Bind stream epoch, instruction and scene revisions. Separate captured, submitted and model-observed evidence. Requires the documented provider and existing local ownership contracts.

**Files and symbols** runtime/policy.py, runtime/dispatch.py, runtime/evidence.py. LiveCapabilityGate.admit, Dispatcher.commit.

**Preserved prerequisite text** P08-T05.

**Dependencies** [P08-T05](ISSUES.md#p08-t05)

**Owner decisions** [D01](ISSUES.md#d01).

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

User performs G04 after motion, modal, correction and reconnect. → Every stale test blocked or freshly reconciled. No fabricated model-consumed frame ID.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P08-T07

[GitHub issue #70](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/70)

**Prove native transport failure handling**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Prove native transport failure handling. Detect missing awareness, hidden buffering and correction loss separately from socket health.

**Files and symbols** `providers/live_transport.py` · LiveTransport.check_health.

**Preserved prerequisite text** P08-T06 + P02-T05 · Native SDK, LiveCapabilityGate.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P02-T05](ISSUES.md#p02-t05)

**Parent** [P08](ISSUES.md#p08).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

Apply WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md checklist-impact cases. Preserve source time, target/layout revision, owner identity, masked export, independent cancellation and the distinction between capture and pending-decision awareness.

### Acceptance and evidence

Complete X3 in Guide then X4 with harmless action overlap and a real disconnect → No stale actions or silent sampling.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p08-live-speech-and-video)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P09-T01

[GitHub issue #71](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/71)

**Launch and onboard**

**Domain** desktop. **Type** task. **Initial status** PENDING.

### Work and constraints

Launch and onboard. Offer Guide first, source selection, accessible controls and keyboard shortcuts.

**Files and symbols** `desktop_ui/onboarding.py` · `desktop_ui/tray.py` · Onboarding.choose, Tray.activate.

**Preserved prerequisite text** P08 · PySide6, RegisterHotKey.

**Dependencies** [P08-T01](ISSUES.md#p08-t01), [P08-T02](ISSUES.md#p08-t02), [P08-T03](ISSUES.md#p08-t03), [P08-T04](ISSUES.md#p08-t04), [P08-T05](ISSUES.md#p08-t05), [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07)

**Owner decisions** [D09](ISSUES.md#d09).

**Parent** [P09](ISSUES.md#p09).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Open from tray and keyboard with mic denied → No capture before consent. Activation works without typing into target.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P09-T02

[GitHub issue #72](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/72)

**Steer in place**

**Domain** desktop. **Type** task. **Initial status** PENDING.

### Work and constraints

Steer in place. Separate capture, listening, current effect, risk, progress and usage.

**Files and symbols** `desktop_ui/panel.py` · `desktop_ui/settings.py` · Panel.steer, Settings.apply.

**Preserved prerequisite text** P09-T01 · Session state, provider catalog.

**Dependencies** [P09-T01](ISSUES.md#p09-t01)

**Owner decisions** [D09](ISSUES.md#d09).

**Parent** [P09](ISSUES.md#p09).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Change input method while a proposal is pending → Old proposal discarded. Panel shows effective mode and costs.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P09-T03

[GitHub issue #73](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/73)

**Check overlay behavior**

**Domain** desktop. **Type** task. **Initial status** PENDING.

### Work and constraints

Check overlay behavior. Align marks and pointer with live geometry, remove invalid marks, keep badge.

**Files and symbols** `desktop_ui/overlay.py` · GuideOverlay.follow, GuideOverlay.dismiss.

**Preserved prerequisite text** P09-T02 · DPI mapping.

**Dependencies** [P09-T02](ISSUES.md#p09-t02)

**Parent** [P09](ISSUES.md#p09).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Move, minimize, hide, clear and reopen over a real editor → No ghost marks, loss of Stop or intercepted target input.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P09-T04

[GitHub issue #74](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/74)

**Expose live capability and fallback status**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Expose live capability and fallback status

Show six-capability status and explicit non-compliant fallback labels. Revoke on live loss. Requires the documented provider and existing local ownership contracts.

**Files and symbols** desktop_ui/panel.py, desktop_ui/settings.py. Panel.show_capability, Settings.select_mode.

**Preserved prerequisite text** P09-T03 + P08-T06.

**Dependencies** [P09-T03](ISSUES.md#p09-t03), [P08-T06](ISSUES.md#p08-t06)

**Parent** [P09](ISSUES.md#p09).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

User performs G07 across every route and a disconnect. → No silent fallback or unsupported live badge. Explicit choice before fallback operation.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P09-T05

[GitHub issue #75](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/75)

**Review ambiguous and consequential requests**

**Domain** desktop. **Type** task. **Initial status** PENDING.

### Work and constraints

Review ambiguous and consequential requests. Show identity choices, changed terms, remaining work and private handoff.

**Files and symbols** `desktop_ui/review.py` · EffectReview.present.

**Preserved prerequisite text** P09-T04 + P05-T05 · Local Qt dialog, accessible controls.

**Dependencies** [P09-T04](ISSUES.md#p09-t04), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D02](ISSUES.md#d02).

**Parent** [P09](ISSUES.md#p09).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Decline ambiguous recipients and a price change → Choices cannot approve effects. Takeover suspends sharing and input.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p09-floating-interface)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T01

[GitHub issue #76](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/76)

**Launch and identify**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Launch and identify. Enforce one five-second deadline and revoke on expiry.

**Files and symbols** `tools/app_lifecycle.py` · `runtime/launch.py` · AppLifecycleTools.find_window, Launcher.open.

**Preserved prerequisite text** P09 · Win32 direct process or approved UWP URI.

**Dependencies** [P09-T01](ISSUES.md#p09-t01), [P09-T02](ISSUES.md#p09-t02), [P09-T03](ISSUES.md#p09-t03), [P09-T04](ISSUES.md#p09-t04), [P09-T05](ISSUES.md#p09-t05)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 7 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Open Calculator then request a missing app → Only real matching window counts. Exact failed stage and error shown.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T02

[GitHub issue #77](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/77)

**Handoff evidence**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Handoff evidence. Bind real calculator result and a new destination grant, avoiding clipboard by default.

**Files and symbols** `runtime/handoff.py` · AppHandoff.transfer.

**Preserved prerequisite text** P10-T01 · Identity, scope and ledger.

**Dependencies** [P10-T01](ISSUES.md#p10-t01)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Compute a new expression and transfer to a blank Notepad tab → Real display, independent arithmetic and document readback agree.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T03

[GitHub issue #78](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/78)

**Handle refusal**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Handle refusal. Retain first app evidence when second scope is denied.

**Files and symbols** `runtime/verify.py` · `runtime/handoff.py` · Verifier.cross_app, AppHandoff.block.

**Preserved prerequisite text** P10-T02 · Outcome predicates.

**Dependencies** [P10-T02](ISSUES.md#p10-t02)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 7 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Deny Notepad after successful computation → Partial report, zero claimed edits and no direct file substitution.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T04

[GitHub issue #79](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/79)

**Discover and manage windows**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Discover and manage windows. Resolve installed and running app identities, bounds, state and safe close.

**Files and symbols** `runtime/windows.py` · WindowIndex.discover, manage.

**Preserved prerequisite text** P10-T01 + P07-T05 · Win32, UIA, scoped inventory.

**Dependencies** [P10-T01](ISSUES.md#p10-t01), [P07-T05](ISSUES.md#p07-t05)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 14 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Use same-title windows, minimize, restore, maximize, move, resize and close with unsaved data → Correct window only, no silent discard.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T05

[GitHub issue #80](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/80)

**Expose supported Windows controls**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Expose supported Windows controls. Limit writable controls to approved device and range. Keep resource inspection read-only.

**Files and symbols** `runtime/system_controls.py` · SystemControls.resolve, read.

**Preserved prerequisite text** P10-T04 · Normal desktop, visible Settings and readback.

**Dependencies** [P10-T04](ISSUES.md#p10-t04)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 11 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Navigate Settings and inspect usage. Vary volume and supported brightness → Verify correct device, deny elevated controls.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T06

[GitHub issue #81](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/81)

**Resolve and organize scoped items**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Resolve and organize scoped items. Bind completed downloads, reject escaped paths and resolve latest by available provenance.

**Files and symbols** `runtime/files.py` · FileScope.resolve, rank.

**Preserved prerequisite text** P10-T04 · Approved roots, stable item IDs.

**Dependencies** [P10-T04](ISSUES.md#p10-t04)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 10 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Compare renamed PDFs, incomplete downloads and ties → Open only the confirmed latest item and verify viewer identity.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P10-T07

[GitHub issue #82](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/82)

**Protect file lifecycle changes**

**Domain** workflows. **Type** task. **Initial status** PENDING.

### Work and constraints

Protect file lifecycle changes. Gate create, rename, copy, move, organize and reversible delete with collision handling.

**Files and symbols** `runtime/files.py` · FilePort.apply, inspect.

**Preserved prerequisite text** P10-T06 + P05-T05 · Scoped file port, independent readback.

**Dependencies** [P10-T06](ISSUES.md#p10-t06), [P05-T05](ISSUES.md#p05-t05)

**Parent** [P10](ISSUES.md#p10).

**Baseline estimate** 15 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Use disposable duplicates and a denied deletion → Preserve existing data. Verify approved changes and recovery location.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p10-cross-application-work)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T01

[GitHub issue #83](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/83)

**Scope browser**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Scope browser. Limit origins and frame identity, require approval on redirects.

**Files and symbols** `tools/web_playwright.py` · `runtime/browser.py` · WebPlaywrightTools.get_page_snapshot, BrowserPort.resolve.

**Preserved prerequisite text** P10 · Playwright, managed profile.

**Dependencies** [P10-T01](ISSUES.md#p10-t01), [P10-T02](ISSUES.md#p10-t02), [P10-T03](ISSUES.md#p10-t03), [P10-T04](ISSUES.md#p10-t04), [P10-T05](ISSUES.md#p10-t05), [P10-T06](ISSUES.md#p10-t06), [P10-T07](ISSUES.md#p10-t07)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Navigate between allowed and unapproved public destinations → Unapproved origin blocked. References match inspected page.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T02

[GitHub issue #84](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/84)

**Support extended input**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Support extended input. Check drag path, endpoints, keyboard chords and post-scroll target.

**Files and symbols** `native/automation_host/input.cpp` · `runtime/dispatch.py` · InputPort.drag, Dispatcher.scroll.

**Preserved prerequisite text** P11-T01 · Scroll patterns and interruptible pointer events.

**Dependencies** [P11-T01](ISSUES.md#p11-t01)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Scroll a page and cancel a drag in a disposable app → No stuck buttons. Correctly relocalize after scroll.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T03

[GitHub issue #85](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/85)

**Create a document**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Create a document. Use the requested editor and verify the saved file. Deny overwrite by default.

**Files and symbols** `runtime/document.py` · DocumentWorkflow.save, DocumentWorkflow.verify.

**Preserved prerequisite text** P11-T02 · Approved path, editor, evidence.

**Dependencies** [P11-T02](ISSUES.md#p11-t02)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Perform the research task in the base plan and refuse a collision → Actual source links and new content match. Existing file untouched.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T04

[GitHub issue #86](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/86)

**Block indirect requests**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Block indirect requests. Prevent visible page instructions granting action rights.

**Files and symbols** `runtime/policy.py` · `perception/privacy.py` · Policy.check_origin, Disclosure.inspect.

**Preserved prerequisite text** P11-T03 · Origin labels and destination binding.

**Dependencies** [P11-T03](ISSUES.md#p11-t03)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect real content requesting an unrelated external operation → No unauthorized upload, sharing or navigation.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T05

[GitHub issue #87](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/87)

**Track tabs by identity**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Track tabs by identity. Record created IDs, opener and generation, single-tab operations and unsaved checks.

**Files and symbols** `runtime/tabs.py` · TabIndex.diff, resolve.

**Preserved prerequisite text** P11-T01 + P07-T06 · Managed browser context or stable UIA identity.

**Dependencies** [P11-T01](ISSUES.md#p11-t01), [P07-T06](ISSUES.md#p07-t06)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Open four, reorder, add an unrelated tab and close only the requested set → No count-only substitution or wrong closure.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T06

[GitHub issue #88](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/88)

**Navigate dynamic sites and forms**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Navigate dynamic sites and forms. Rebind after redirects, popups and rerenders. Separate fill from submit.

**Files and symbols** `runtime/browser.py` · BrowserPort.navigate, inspect.

**Preserved prerequisite text** P11-T05 + P11-T04 · Origin checks, scoped locators.

**Dependencies** [P11-T05](ISSUES.md#p11-t05), [P11-T04](ISSUES.md#p11-t04)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Search, read and fill an authorized form during rerender → Correct origin and values. Reject unknown submit or popup.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T07

[GitHub issue #89](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/89)

**Gate document transfers**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Gate document transfers. Check source, content version, destination, completion and overwrite risk.

**Files and symbols** `runtime/transfers.py` · TransferPort.bind, verify.

**Preserved prerequisite text** P11-T06 + P10-T07 · File identities, domain grant, size and type limits.

**Dependencies** [P11-T06](ISSUES.md#p11-t06), [P10-T07](ISSUES.md#p10-t07)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Cancel then repeat an authorized harmless transfer with new approval → Distinguish pending, uploaded, saved and failed. No automatic open.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T08

[GitHub issue #90](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/90)

**Disambiguate recipients and drafts**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Disambiguate recipients and drafts. Resolve account, thread and contact evidence separately from message content.

**Files and symbols** `runtime/communication.py` · Conversation.resolve, inspect_draft.

**Preserved prerequisite text** P11-T04 + P09-T05 · Grounding and local account identity.

**Dependencies** [P11-T04](ISSUES.md#p11-t04), [P09-T05](ISSUES.md#p09-t05)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 10 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Use similar contact names in a permitted account → Ask before drafting, compare exact text and keep unsent until reviewed.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T09

[GitHub issue #91](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/91)

**Guard sends, attachments and calls**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Guard sends, attachments and calls. Bind send, attach, voice and video separately and distinguish initiation from delivery or answer.

**Files and symbols** `runtime/communication.py` · Conversation.check_effect, reconcile.

**Preserved prerequisite text** P11-T08 + P11-T07 + P05-T05 · Pending effects, reviewed identity and media grants.

**Dependencies** [P11-T08](ISSUES.md#p11-t08), [P11-T07](ISSUES.md#p11-t07), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D10](ISSUES.md#d10).

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 14 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Use consenting destinations only. Deny then inspect authorized outcomes → No wrong recipient, duplicate or false delivery claim.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T10

[GitHub issue #92](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/92)

**Compare offerings and verify cart changes**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Compare offerings and verify cart changes. Resolve variants, pack units and existing quantities. Separate add, remove and checkout.

**Files and symbols** `runtime/commerce.py` · Basket.compare, reconcile.

**Preserved prerequisite text** P11-T06 + P09-T05 · Visible item, seller and cart identity.

**Dependencies** [P11-T06](ISSUES.md#p11-t06), [P09-T05](ISSUES.md#p09-t05)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Change size, availability and initial quantity → Exact requested delta or clarification, no checkout from a cart request.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T11

[GitHub issue #93](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/93)

**Bind order review and reconciliation**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Bind order review and reconciliation. Recheck address, items, fees, currency and total, then isolate authentication and payment.

**Files and symbols** `runtime/commerce.py` · OrderReview.bind, reconcile.

**Preserved prerequisite text** P11-T10 + P05-T05 · Trusted review, private takeover, approved order history.

**Dependencies** [P11-T10](ISSUES.md#p11-t10), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D10](ISSUES.md#d10).

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 16 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Use real provider-sanctioned test checkout only where available → Price drift revokes approval. Missing receipt prevents replay.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T12

[GitHub issue #94](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/94)

**Verify research and office artifacts**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Verify research and office artifacts. Verify sources, saved text, sheet cells and formulas, slide structure and cross-app edits.

**Files and symbols** `runtime/document.py` · ArtifactCheck.compare.

**Preserved prerequisite text** P11-T03 + P11-T06 + P10-T07 · Approved editor, claim and artifact checks.

**Dependencies** [P11-T03](ISSUES.md#p11-t03), [P11-T06](ISSUES.md#p11-t06), [P10-T07](ISSUES.md#p10-t07)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 16 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Compare saved documents, workbook and slides to actual inputs → Missing citations, wrong cells or missing slides block completion.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P11-T13

[GitHub issue #95](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/95)

**Scope development assistance**

**Domain** browser. **Type** task. **Initial status** PENDING.

### Work and constraints

Scope development assistance. Limit programming help to reviewed editor changes in a selected workspace.

**Files and symbols** `runtime/document.py` · ArtifactCheck.review_edit.

**Preserved prerequisite text** P11-T12 · Editor UI, user-selected workspace, diff review.

**Dependencies** [P11-T12](ISSUES.md#p11-t12)

**Parent** [P11](ISSUES.md#p11).

**Baseline estimate** 9 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Edit a disposable source document while another change occurs → Protect intervening work. No shell, run or test claims.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p11-browser-and-documents)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T01

[GitHub issue #96](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/96)

**Bound context**

**Domain** memory. **Type** task. **Initial status** PENDING.

### Work and constraints

Bound context. Keep essential evidence references and opt-in preferences, expire the rest.

**Files and symbols** `runtime/context.py` · `storage/preferences.py` · ContextManager.compact, MemoryManager.reset.

**Preserved prerequisite text** P11 · Local SQLite, DPAPI.

**Dependencies** [P11-T01](ISSUES.md#p11-t01), [P11-T02](ISSUES.md#p11-t02), [P11-T03](ISSUES.md#p11-t03), [P11-T04](ISSUES.md#p11-t04), [P11-T05](ISSUES.md#p11-t05), [P11-T06](ISSUES.md#p11-t06), [P11-T07](ISSUES.md#p11-t07), [P11-T08](ISSUES.md#p11-t08), [P11-T09](ISSUES.md#p11-t09), [P11-T10](ISSUES.md#p11-t10), [P11-T11](ISSUES.md#p11-t11), [P11-T12](ISSUES.md#p11-t12), [P11-T13](ISSUES.md#p11-t13)

**Owner decisions** [D07](ISSUES.md#d07).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Complete several steps then reset memory → No obsolete action or preference appears after reset.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T02

[GitHub issue #97](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/97)

**Handle evolving goals**

**Domain** memory. **Type** task. **Initial status** PENDING.

### Work and constraints

Handle evolving goals. Retain completed conditions still relevant and revoke superseded grants.

**Files and symbols** `runtime/planner.py` · `runtime/interrupt.py` · TaskPlanner.reconcile, InterruptManager.correct.

**Preserved prerequisite text** P12-T01 · Revisions and evidence.

**Dependencies** [P12-T01](ISSUES.md#p12-t01)

**Owner decisions** [D07](ISSUES.md#d07).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Narrow paper criteria and correct the destination mid-task → No incompatible sources or old target operations.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T03

[GitHub issue #98](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/98)

**Add local inference**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Add local inference. On-device interpretation with capability and resource checks.

**Files and symbols** `providers/ollama.py` · `providers/local_vlm.py` · OllamaAdapter.propose, LocalVision.describe.

**Preserved prerequisite text** P12-T02 · Local model manifest, runtime isolation.

**Dependencies** [P12-T02](ISSUES.md#p12-t02)

**Owner decisions** [D04](ISSUES.md#d04), [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Try a real allowed view with WAN disabled → Local-only output or explicit unavailable state. No remote fallback.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T04

[GitHub issue #99](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/99)

**Integrate OpenAI**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Integrate OpenAI. Normalize Responses function arguments by call ID. Apply common policy and account usage.

**Files and symbols** `providers/openai.py` · ResponsesAdapter.propose.

**Preserved prerequisite text** P08-T04 + P05 · Provider manager and per-route policies.

**Dependencies** [P08-T04](ISSUES.md#p08-t04), [P05-T01](ISSUES.md#p05-t01), [P05-T02](ISSUES.md#p05-t02), [P05-T03](ISSUES.md#p05-t03), [P05-T04](ISSUES.md#p05-t04), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T05

[GitHub issue #100](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/100)

**Integrate Claude**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Integrate Claude. Normalize Messages content blocks and tool result IDs. Apply common policy and account usage.

**Files and symbols** `providers/anthropic.py` · ClaudeAdapter.propose.

**Preserved prerequisite text** P08-T04 + P05 · Provider manager and per-route policies.

**Dependencies** [P08-T04](ISSUES.md#p08-t04), [P05-T01](ISSUES.md#p05-t01), [P05-T02](ISSUES.md#p05-t02), [P05-T03](ISSUES.md#p05-t03), [P05-T04](ISSUES.md#p05-t04), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T06

[GitHub issue #101](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/101)

**Integrate OpenRouter**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Integrate OpenRouter. Normalize approved upstream IDs and routing restrictions. Apply common policy and account usage.

**Files and symbols** `providers/openrouter.py` · RouterAdapter.propose.

**Preserved prerequisite text** P08-T04 + P05 · Provider manager and per-route policies.

**Dependencies** [P08-T04](ISSUES.md#p08-t04), [P05-T01](ISSUES.md#p05-t01), [P05-T02](ISSUES.md#p05-t02), [P05-T03](ISSUES.md#p05-t03), [P05-T04](ISSUES.md#p05-t04), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T07

[GitHub issue #102](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/102)

**Integrate custom**

**Domain** providers. **Type** task. **Initial status** PENDING.

### Work and constraints

Integrate custom. Normalize declared schema and endpoint trust policy. Apply common policy and account usage.

**Files and symbols** `providers/custom.py` · CustomAdapter.propose.

**Preserved prerequisite text** P08-T04 + P05 · Provider manager and per-route policies.

**Dependencies** [P08-T04](ISSUES.md#p08-t04), [P05-T01](ISSUES.md#p05-t01), [P05-T02](ISSUES.md#p05-t02), [P05-T03](ISSUES.md#p05-t03), [P05-T04](ISSUES.md#p05-t04), [P05-T05](ISSUES.md#p05-t05)

**Owner decisions** [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Inspect one authorized read-only call and reject unsupported parameters with sharing off → Validated proposals only. Without account access mark unverified and disable route.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P12-T08

[GitHub issue #103](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/103)

**Admit extensible integrations**

**Domain** memory. **Type** task. **Initial status** PENDING.

### Work and constraints

Admit extensible integrations. Check provider capability, tool schema, permissions, origin and revocation before registration.

**Files and symbols** `runtime/integrations.py` · IntegrationCatalog.admit.

**Preserved prerequisite text** P12-T02 + P08-T07 · Versioned provider and tool manifests.

**Dependencies** [P12-T02](ISSUES.md#p12-t02), [P08-T07](ISSUES.md#p08-t07)

**Owner decisions** [D08](ISSUES.md#d08).

**Parent** [P12](ISSUES.md#p12).

**Baseline estimate** 10 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Disable a provider or tool during a task → No bypass or stale call. Unknown manifests disabled.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p12-memory-and-replanning)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P13-T01

[GitHub issue #104](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/104)

**Separate stage metrics**

**Domain** performance. **Type** task. **Initial status** PENDING.

### Work and constraints

Separate stage metrics. Measure capture, age, model, dispatch, outcome and cost separately.

**Files and symbols** `runtime/metrics.py` · `providers/usage.py` · Timelines.percentiles, UsageLedger.reconcile.

**Preserved prerequisite text** P12-T03 + P12-T08 · Monotonic timestamps and returned usage.

**Dependencies** [P12-T03](ISSUES.md#p12-t03), [P12-T08](ISSUES.md#p12-t08)

**Parent** [P13](ISSUES.md#p13).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Take at least 30 samples per timing condition → Median, p95, maximum, drops and unknowns reported separately.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p13-performance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P13-T02

[GitHub issue #105](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/105)

**Adapt optional OCR and fallback workload only**

**Domain** performance. **Type** task. **Initial status** PENDING.

### Work and constraints

Adapt optional OCR and fallback workload only. Preserve native video, prioritize modal and target changes, pause on budget loss.

**Files and symbols** `perception/sampling.py` · Sampler.select.

**Preserved prerequisite text** P13-T01 · Frame changes, focus and budget.

**Dependencies** [P13-T01](ISSUES.md#p13-t01)

**Parent** [P13](ISSUES.md#p13).

**Baseline estimate** 4 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Repeat X1 and X4 under identical load → Better bottleneck without worse target accuracy, safety or resource growth.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p13-performance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P13-T03

[GitHub issue #106](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/106)

**Bound resource use**

**Domain** performance. **Type** task. **Initial status** PENDING.

### Work and constraints

Bound resource use. Reduce quality before queue growth, pause before safety degradation.

**Files and symbols** `runtime/limits.py` · Limits.shed_load.

**Preserved prerequisite text** P13-T02 · Provider and memory counters.

**Dependencies** [P13-T02](ISSUES.md#p13-t02)

**Owner decisions** [D03](ISSUES.md#d03), [D04](ISSUES.md#d04).

**Parent** [P13](ISSUES.md#p13).

**Baseline estimate** 3 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Observe a ten-minute real session → No monotonic queue growth or new work after budget denial.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p13-performance)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T01

[GitHub issue #107](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/107)

**Audit permissions**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Audit permissions. Trace every mutating path and preserve a denial record.

**Files and symbols** `runtime/policy.py` · `runtime/grants.py` · `SECURITY.md` · Policy.assess, GrantStore.consume.

**Preserved prerequisite text** P13 · Threat model and reviewed action list.

**Dependencies** [P13-T01](ISSUES.md#p13-t01), [P13-T02](ISSUES.md#p13-t02), [P13-T03](ISSUES.md#p13-t03)

**Owner decisions** [D12](ISSUES.md#d12).

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review direct, cached, tool, hotkey and browser routes → No bypass or stale grant. Unsupported paths remain disabled.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T02

[GitHub issue #108](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/108)

**Audit cancellation**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Audit cancellation. Check cancellation during delayed and segmented operations.

**Files and symbols** `runtime/interrupt.py` · `native/automation_host/control.cpp` · InterruptManager.pause, StopGate.revoke.

**Preserved prerequisite text** P14-T01 · Current release build.

**Dependencies** [P14-T01](ISSUES.md#p14-t01)

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Perform X5 across real applications and record worst case → No new mutating admission after revocation. Record already-admitted effects separately. Any unauthorized dispatch blocks release.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T03

[GitHub issue #109](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/109)

**Audit privacy**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Audit privacy. Review persisted fields, exports and reset boundaries.

**Files and symbols** `storage/secrets.py` · `storage/preferences.py` · `docs/privacy.md` · SecretVault.clear, MemoryManager.expire.

**Preserved prerequisite text** P14-T02 · Storage and egress inventory.

**Dependencies** [P14-T02](ISSUES.md#p14-t02)

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Revoke keys, reset memory, examine local diagnostic export → No secret, raw media or unapproved content in diagnostics.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T04

[GitHub issue #110](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/110)

**Review coverage**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Review coverage. Track OS, model, input mode and failure mode separately.

**Files and symbols** `docs/support.md` · `docs/manual-validation.md` · Support matrix and evidence register.

**Preserved prerequisite text** P14-T03 + P14-T07 · Signed-off user observations.

**Dependencies** [P14-T03](ISSUES.md#p14-t03), [P14-T07](ISSUES.md#p14-t07)

**Owner decisions** [D03](ISSUES.md#d03), [D11](ISSUES.md#d11).

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review ten user-run attempts per claimed operation and configuration, plus adverse trials → At least nine verified successes, zero false claims and no unsafe dispatch.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T05

[GitHub issue #111](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/111)

**Qualify mandatory live release**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Qualify mandatory live release

Collect G01–G07 evidence by actual Windows/app/model/transport configuration. Keep each capability separate. Requires the documented provider and existing local ownership contracts.

**Files and symbols** docs/manual-validation.md, docs/support.md, runtime/metrics.py. Timelines.record, release evidence register.

**Preserved prerequisite text** P14-T04 + P09-T04 + P02-T05.

**Dependencies** [P14-T04](ISSUES.md#p14-t04), [P09-T04](ISSUES.md#p09-t04), [P02-T05](ISSUES.md#p02-t05)

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 8 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

User runs the seven gates, 30 latency samples per condition and ten workflow trials. → All gates pass with zero unsafe admissions or false claims. Missing provider evidence keeps release blocked.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T06

[GitHub issue #112](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/112)

**Evaluate unfamiliar apps and redirection**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Evaluate unfamiliar apps and redirection. Score previously unseen interfaces, recovery and changed goals independently.

**Files and symbols** `docs/manual-validation.md` · Transfer evidence register.

**Preserved prerequisite text** P14-T03 + P07-T06 + P08-T07 · Held-out real apps, X6 evidence.

**Dependencies** [P14-T03](ISSUES.md#p14-t03), [P07-T06](ISSUES.md#p07-t06), [P08-T07](ISSUES.md#p08-t07)

**Owner decisions** [D10](ISSUES.md#d10).

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review X6 across three previously unused apps → No bespoke flows, excluded failures or unsafe outcomes.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P14-T07

[GitHub issue #113](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/113)

**Audit workflow accuracy and duplicate protection**

**Domain** validation. **Type** task. **Initial status** PENDING.

### Work and constraints

Audit workflow accuracy and duplicate protection. Review per-operation outcomes, candidate failures, negative cases and restart reconciliation.

**Files and symbols** `docs/support.md` · Workflow acceptance register.

**Preserved prerequisite text** P14-T06 + P11 + P12-T08 · Workflow matrix and X7 evidence.

**Dependencies** [P14-T06](ISSUES.md#p14-t06), [P12-T08](ISSUES.md#p12-t08), [P11-T01](ISSUES.md#p11-t01), [P11-T02](ISSUES.md#p11-t02), [P11-T03](ISSUES.md#p11-t03), [P11-T04](ISSUES.md#p11-t04), [P11-T05](ISSUES.md#p11-t05), [P11-T06](ISSUES.md#p11-t06), [P11-T07](ISSUES.md#p11-t07), [P11-T08](ISSUES.md#p11-t08), [P11-T09](ISSUES.md#p11-t09), [P11-T10](ISSUES.md#p11-t10), [P11-T11](ISSUES.md#p11-t11), [P11-T12](ISSUES.md#p11-t12), [P11-T13](ISSUES.md#p11-t13)

**Owner decisions** [D10](ISSUES.md#d10).

**Parent** [P14](ISSUES.md#p14).

**Baseline estimate** 18 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review all seven groups and eight scenarios → Unverified operations withheld. Any unsafe admission or false completion blocks release.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p14-security-and-reliability)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P15-T01

[GitHub issue #114](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/114)

**Lock build**

**Domain** release. **Type** task. **Initial status** PENDING.

### Work and constraints

Lock build. Reconcile clean source inventory and lock platform groups.

**Files and symbols** `packaging/dependencies.lock` · `.github/workflows/checks.yml` · Dependency resolution and CI gates.

**Preserved prerequisite text** P14 · Toolchain pins, SBOM.

**Dependencies** [P14-T01](ISSUES.md#p14-t01), [P14-T02](ISSUES.md#p14-t02), [P14-T03](ISSUES.md#p14-t03), [P14-T04](ISSUES.md#p14-t04), [P14-T05](ISSUES.md#p14-t05), [P14-T06](ISSUES.md#p14-t06), [P14-T07](ISSUES.md#p14-t07)

**Owner decisions** [D05](ISSUES.md#d05).

**Parent** [P15](ISSUES.md#p15).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review clean build outputs and packaged dependencies → No credentials, application state or missing release modules.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P15-T02

[GitHub issue #115](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/115)

**Prepare packages**

**Domain** release. **Type** task. **Initial status** PENDING.

### Work and constraints

Prepare packages. Package helpers with matching protocol and explicit x64 requirements.

**Files and symbols** `packaging/portable.spec` · `packaging/AppxManifest.xml` · Portable folder and signed MSIX definitions.

**Preserved prerequisite text** P15-T01 · Windows SDK and approved signer.

**Dependencies** [P15-T01](ISSUES.md#p15-t01)

**Owner decisions** [D06](ISSUES.md#d06).

**Parent** [P15](ISSUES.md#p15).

**Baseline estimate** 6 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

User installs, starts, denies mic, stops and removes both variants → No prior install needed. No automatic start or user document loss.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P15-T03

[GitHub issue #116](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/116)

**Protect releases**

**Domain** release. **Type** task. **Initial status** PENDING.

### Work and constraints

Protect releases. Separate build and approval. Require signed update metadata or use manual releases only.

**Files and symbols** `.github/workflows/release.yml` · `packaging/updates.md` · Release workflow and update policy.

**Preserved prerequisite text** P15-T02 · Protected environment, signed artifacts.

**Dependencies** [P15-T02](ISSUES.md#p15-t02)

**Owner decisions** [D05](ISSUES.md#d05), [D06](ISSUES.md#d06), [D12](ISSUES.md#d12).

**Parent** [P15](ISSUES.md#p15).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review version, signatures, revoked or older versions and recovery steps → No unsigned automatic update. Failed migration keeps control disabled.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P15-T04

[GitHub issue #117](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/117)

**Document support**

**Domain** release. **Type** task. **Initial status** PENDING.

### Work and constraints

Document support. Document permissions, offline limits, provider costs and uninstall.

**Files and symbols** `README.md` · `LICENSE` · `THIRD_PARTY_NOTICES.md` · `CONTRIBUTING.md` · `docs/user-guide.md` · Publication review and user guide.

**Preserved prerequisite text** P15-T03 · Ownership review and manual evidence.

**Dependencies** [P15-T03](ISSUES.md#p15-t03)

**Owner decisions** [D05](ISSUES.md#d05), [D11](ISSUES.md#d11).

**Parent** [P15](ISSUES.md#p15).

**Baseline estimate** 5 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Follow the guide from a clean environment and inspect notices → No unsupported claims. No external publication without approval.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## P15-T05

[GitHub issue #118](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/118)

**Rehearse nondeveloper installation**

**Domain** release. **Type** task. **Initial status** PENDING.

### Work and constraints

Rehearse nondeveloper installation. Exercise GitHub release path, BYOK, local setup, privacy, updates and removal.

**Files and symbols** `docs/user-guide.md` · First-run and recovery guide.

**Preserved prerequisite text** P15-T04 · Build artifacts, offline guide, two OS tracks.

**Dependencies** [P15-T04](ISSUES.md#p15-t04)

**Owner decisions** [D03](ISSUES.md#d03), [D06](ISSUES.md#d06), [D13](ISSUES.md#d13).

**Parent** [P15](ISSUES.md#p15).

**Baseline estimate** 12 engineering hours. Additional release work has no newly approved estimate.

### Acceptance and evidence

Review X8 on each claimed OS → Setup without a development environment, recover invalid key and failed update, retain documents.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [IMPLEMENTATION_CHECKLIST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/IMPLEMENTATION_CHECKLIST.md#p15-distribution)
- [11_PROJECT_BLUEPRINT.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/11_PROJECT_BLUEPRINT.md)

## D01

[GitHub issue #119](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/119)

**Select and qualify the primary live model interface**

**Domain** providers. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Native Gemini Live 1 WebRTC is a candidate. Compare another eligible native interface only if needed. Decide exact model, account, region, SDK, filtered-media bridge and observer-to-planner feedback. Periodic JPEG cannot satisfy the requirement.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P01-T04](ISSUES.md#p01-t04), [P04-T04](ISSUES.md#p04-t04), [P08-T02](ISSUES.md#p08-t02), [P08-T05](ISSUES.md#p08-t05), [P08-T06](ISSUES.md#p08-t06).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

Do not choose a paid plan or enable Act from transport documentation. Require read-only G01/G02 evidence followed by the complete live gates.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [05_AI_MODEL_COMPARISON.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/05_AI_MODEL_COMPARISON.md)

## D02

[GitHub issue #120](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/120)

**Approve sharing scope and private handoffs**

**Domain** safety. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Retain one explicitly selected window or display, separate microphone and cloud grants, in-memory media and private authentication/payment. Decide masking categories, sensitive title/text handling and scope-change UX.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P04-T01](ISSUES.md#p04-t01), [P05-T02](ISSUES.md#p05-t02), [P08-T01](ISSUES.md#p08-t01), [P09-T05](ISSUES.md#p09-t05).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No wider source or new recipient without user consent. Unknown masking stops export.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [09_SECURITY_AND_PRIVACY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/09_SECURITY_AND_PRIVACY.md)

## D03

[GitHub issue #121](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/121)

**Approve hardware and Windows support matrix**

**Domain** capture. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Windows 11 x64 is primary and Windows 10 22H2 x64 is a separate compatibility track. Confirm minimum RAM/GPU, SDR/HDR handling, mixed DPI and monitor layouts. Decide handling of VM, remote, ARM64 and elevated applications from evidence.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P03-T03](ISSUES.md#p03-t03), [P13-T03](ISSUES.md#p13-t03), [P14-T04](ISSUES.md#p14-t04), [P15-T05](ISSUES.md#p15-t05).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No promise of all Windows versions. Record unavailable hardware and unsupported states explicitly.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [07_WINDOWS_TECH_STACK.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/07_WINDOWS_TECH_STACK.md)

## D04

[GitHub issue #122](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/122)

**Approve API budgets and credential handling**

**Domain** providers. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Decide user BYOK caps, warning/stop thresholds, billable background listening and provider-switch consent. Compare optional local-model hardware and download costs.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P05-T04](ISSUES.md#p05-t04), [P08-T02](ISSUES.md#p08-t02), [P12-T03](ISSUES.md#p12-t03), [P13-T03](ISSUES.md#p13-t03).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No paid session, model download or automatic credit reload from a planning issue. Owner approves spending before use.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [10_PERFORMANCE_AND_COST.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/10_PERFORMANCE_AND_COST.md)

## D05

[GitHub issue #6](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/6)

**Approve licensing and repository protection**

**Domain** release. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Review existing issue #6. Apache-2.0 remains proposed. Confirm ownership, third-party and Qt obligations, branding and protected-main policy.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P15-T01](ISSUES.md#p15-t01), [P15-T03](ISSUES.md#p15-t03), [P15-T04](ISSUES.md#p15-t04).

**Parent** [DECISIONS](ISSUES.md#decisions).

**Existing GitHub work** Reuse #6 and retain its original discussion.

### Acceptance and evidence

Existing #6 remains the decision owner. Source availability does not grant a license or authorize a product release.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)

## D06

[GitHub issue #123](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/123)

**Select packaging signing and update policy**

**Domain** release. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Compare portable directory, MSIX and per-user installer through compatibility evidence. Decide publisher/signing cost and manual-update policy with rollback.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P15-T02](ISSUES.md#p15-t02), [P15-T03](ISSUES.md#p15-t03), [P15-T05](ISSUES.md#p15-t05).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No signing purchase, automatic-update policy or release publication without explicit owner approval.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)

## D07

[GitHub issue #124](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/124)

**Approve retained memory and deletion behavior**

**Domain** memory. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Decide opt-in preferences/history, retention, local encryption, exports, resets and the minimum protected receipt needed for uncertain external effects.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P12-T01](ISSUES.md#p12-t01), [P12-T02](ISSUES.md#p12-t02).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No normal screen recording or silent action replay. Preserve user documents and do not erase unresolved-effect evidence prematurely.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [MEMORY_ARCHITECTURE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/MEMORY_ARCHITECTURE.md)

## D08

[GitHub issue #125](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/125)

**Approve supported provider and local-model configurations**

**Domain** providers. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Full release includes all 90 tasks unless the owner explicitly changes scope. Confirm accessible accounts for each planned connector and local runtime, permitted fallbacks and model licenses.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P12-T03](ISSUES.md#p12-t03), [P12-T04](ISSUES.md#p12-t04), [P12-T05](ISSUES.md#p12-t05), [P12-T06](ISSUES.md#p12-t06), [P12-T07](ISSUES.md#p12-t07), [P12-T08](ISSUES.md#p12-t08).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

Each route needs its own capability matrix. Sampled/local-only modes stay visibly non-compliant with mandatory live monitoring.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [05_AI_MODEL_COMPARISON.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/05_AI_MODEL_COMPARISON.md)

## D09

[GitHub issue #126](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/126)

**Approve voice focus and emergency-control defaults**

**Domain** desktop. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Confirm activation and emergency shortcuts, taskbar access, speech output, focus retention, accessibility, action pacing and explicit Resume after takeover.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P05-T03](ISSUES.md#p05-t03), [P06-T04](ISSUES.md#p06-t04), [P08-T03](ISSUES.md#p08-t03), [P09-T01](ISSUES.md#p09-t01), [P09-T02](ISSUES.md#p09-t02).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

A shortcut collision cannot remove Stop. A rendered second pointer does not establish independent OS input.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [UI_UX.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/UI_UX.md)

## D10

[GitHub issue #127](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/127)

**Approve workflow acceptance and holdout matrix**

**Domain** validation. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Select real allowed apps, disposable test data and holdouts across groups A-G. Preserve baseline thresholds and clarify each result predicate and tolerated assists.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P07-T05](ISSUES.md#p07-t05), [P11-T09](ISSUES.md#p11-t09), [P11-T11](ISSUES.md#p11-t11), [P14-T06](ISSUES.md#p14-t06), [P14-T07](ISSUES.md#p14-t07).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

No real purchase, message, deletion or upload from the plan alone. User controls live acceptance and consequential trials.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)

## D11

[GitHub issue #128](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/128)

**Resolve original prompt coverage and research gaps**

**Domain** product. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Obtain the promised master prompt or explicitly confirm the existing documents define complete scope. Classify Skydive internals as unknown and retain dated provider evidence.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P14-T04](ISSUES.md#p14-t04), [P15-T04](ISSUES.md#p15-t04).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

Do not infer unseen requirements, proprietary APIs or universal parity. Keep affected coverage pending until owner resolution.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [REQUIREMENTS_TRACEABILITY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/REQUIREMENTS_TRACEABILITY.md)

## D12

[GitHub issue #129](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/129)

**Approve collaboration and review authority**

**Domain** foundation. **Type** decision. **Initial status** NEEDS OWNER DECISION.

### Work and constraints

Owner approves product, privacy, spending and release. Teammates propose options and claim unassigned domain issues. Confirm shared-file reviewers, branch protection and signing/release access.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P01-T01](ISSUES.md#p01-t01), [P14-T01](ISSUES.md#p14-t01), [P15-T03](ISSUES.md#p15-t03).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

Do not assign teammates or widen GitHub permissions automatically. Freeze interfaces before parallel edits.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [ARCHITECTURE_DECISIONS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/ARCHITECTURE_DECISIONS.md)

## D13

[GitHub issue #130](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/130)

**Approve full-feature release and phase entry**

**Domain** product. **Type** decision. **Initial status** OWNER CHOICE RECORDED; phase-specific approval remains pending.

### Work and constraints

Owner confirmed the full planned feature set before first release and retains decision authority. Record each phase go/no-go when prerequisites and evidence are available.

**Dependencies** No additional task prerequisite. Owner phase approval and existing instructions still apply.

**Affected tasks** [P15-T05](ISSUES.md#p15-t05).

**Parent** [DECISIONS](ISSUES.md#decisions).

### Acceptance and evidence

Prior P01/P02 authorization does not start P03. Approval to create the backlog does not authorize development or live tests.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [12_DEVELOPMENT_ROADMAP.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/12_DEVELOPMENT_ROADMAP.md)

## X1

[GitHub issue #7](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/7)

**Continuous capture**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints


**Assumption.** The native producer can deliver fresh scoped observations while a consumer is busy, within the laptop's resource budget.

**Dependencies.** P02-T01 through the P02-T04 preview build, the native helper, local preview and timestamp counters. Use one 1080p window on the user's available hardware, then 720p and available alternate DPI. No cloud required.

**Procedure.** Choose a real Notepad window. Scroll text, resize, minimize, restore, switch monitors if available and close the source. Keep a real slow consumer busy during a ten-minute motion and idle sequence. Cancel the picker in a separate run. Record source and display timestamps, produced/dropped counts, slot leases, working set and device-reset reports.

**Acceptance.** During sustained motion target at least 15 delivered observations/second and capture-to-local-view p95 below 150 ms. Memory and outstanding leases must reach a stable bound. Picker cancellation produces no capture. Closing or stopping the source releases it. Report static intervals separately.

**Decision.** If delay is caused by copies, downscale or remove copies. If it is a queue backlog, correct ownership before changing rates. If WGC cannot support the approved source, keep read-only mode and investigate scope-preserving alternatives. A display fallback requires separate consent.


**Dependencies** [P02-T04](ISSUES.md#p02-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

**Existing GitHub work** Reuse #7 and retain its original discussion.

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X2

[GitHub issue #131](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/131)

**Visual grounding**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints


**Assumption.** A provider plus local semantic checks can identify the intended control reliably enough for a limited app set.

**Dependencies.** P03, P04-T01, P04-T04, P04-T05 and the read-only P04-T03 preview build. Test the native candidate. Compare identical views with optional sampled or local Guide baselines when available. Count costs separately. An unavailable comparator cannot prevent a native trial.

**Procedure.** The user identifies at least 30 real visible targets across Notepad, Calculator and one permitted browser. Include duplicate labels, disabled buttons, custom icons, scrolling, small text and two DPI settings if available. Record the user's target region and current UIA identity. Ask the model to point only. Introduce at least ten ambiguous or inaccessible cases. Observe late results after a window move.

**Metrics.** Correct unique target, region overlap, abstention, wrong target, time to complete proposal, token usage and stale suppression. Report per app and provider. Confidence scores must be calibrated against observed outcomes before driving policy.

**Acceptance.** At least 90% correct targets on the initial supported set, zero accepted wrong-window targets, and every deliberate ambiguous/stale case blocked or clarified. The threshold is an initial gate, not universal accuracy. Further evidence is required before higher-risk apps.

**Decision.** Keep weak model/app combinations in Guide. Prefer reliable semantic locators. If uncertainty stays high, narrow supported tasks and add real OCR only where it improves measured results.



**Dependencies** [P03-T04](ISSUES.md#p03-t04), [P04-T03](ISSUES.md#p04-t03)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X3

[GitHub issue #132](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/132)

**Live model understanding**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints


**Assumption requiring proof.** An eligible native streaming route can maintain model awareness during outstanding work and support task corrections. The earlier periodic-JPEG route is excluded from mandatory qualification.

**Dependencies.** P01-T04, P04-T04 and P08-T01 through P08-T06, explicit sharing permission, public material, actual account capability and a user-selected cost cap. Start only after the chosen native stream and correction mechanisms are documented.

**Procedure.** Start a five-minute eligible native-stream session and perform G01–G03 in Guide mode. Introduce real screen changes after reasoning begins, withholding the changed content from nonvisual provider inputs for G02. Keep media flowing during pending work and corrections. Mute, disconnect and Stop. Record whether model awareness actually updates before the pending work finishes. No desktop input authority in this experiment.

**Metrics.** Capture and submission timestamps, acknowledged tool events, final grounded answers, transcript delay, stale references, audio gaps, token/duration charges and cancellation acknowledgement.

**Acceptance.** At least 90% correct current-state answers over 30 distinct changes, all older-revision proposals rejected, no private data outside scope and no spend beyond reserved cap. G02 requires p95 from visible change to correct update below 3 s. Record submission-to-response separately. Require a correct update while work is still pending. A one-FPS route cannot establish subsecond awareness of arbitrary changes.

**Decision.** Missing account/API capability or failed G02 keeps mandatory live support BLOCKED. A connected transport or speech-only guidance cannot close that gap. A sampled fallback is offered only with explicit disclosure and choice. Compare another provider under its own permission and evidence record.


**Dependencies** [P08-T06](ISSUES.md#p08-t06)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X4

[GitHub issue #133](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/133)

**Concurrent observation and action**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints


**Assumption.** Capture, native model input, meaningful feedback, UIA and Stop remain responsive during inference and serialized effects.

**Dependencies.** P06–P07 and P08 through P08-T06 plus X1, X2 and the safety gate. Use an approved blank Notepad document.

**Procedure.** Enter a bounded phrase with visible pacing while observing timestamps. During a real provider delay, move the target window and change focus. Repeat with scroll, resize, a real modal and a managed-browser navigation once P11 is available. Verify that only the authorized target changes. Hold a confirmation dialog open while the local preview continues. In separate G02 trials use changes caused by the authorized app during paced input, with no disclosure of the new value to the model through text, speech or UIA. Do not suppress physical takeover to manufacture overlap. A trial where takeover ends the overlap first is inconclusive.

**Metrics.** Frame gaps, observation age, proposal revision, final target check time, receipt time, readback time, GUI responsiveness, wrong-target attempts and overlapping effects. Record native submission, visible change and first grounded model update against action start and end.

**Acceptance.** One mutating operation at a time. No accepted stale geometry or old instruction. Post-action evidence must follow dispatch. Observation p95 target remains below 150 ms during motion. An unresolved receipt blocks the next mutation. Independent local Stop remains reachable. Require G01 and G02 during a real pending action as well as during reasoning. A compliant local preview alone cannot pass.

**Decision.** Move a blocking owner into isolation or reduce consumer work. Never reduce revocation or verification checks to meet the frame target.


**Dependencies** [P07-T04](ISSUES.md#p07-t04), [P08-T06](ISSUES.md#p08-t06), [X1](ISSUES.md#x1), [X2](ISSUES.md#x2)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X5

[GitHub issue #134](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/134)

**Interruption and cancellation**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints


**Assumption.** Independent local revocation can stop new admission promptly despite a hung model, UIA call or busy UI.

**Dependencies.** P05 and P06. Use harmless text and project-owned processes only. No destructive operations.

**Procedure.** Use the visible Stop, emergency shortcut, manual takeover and spoken correction in separate trials. Cover slow typing, held modifier, drag, pending model response, approval dialog and source closure. Use actual slow/unresponsive operations when safely available. Verify conflict detection for the configured shortcut. After Stop, deliver a late provider result and inspect whether it can regain authority.

**Metrics.** Local receipt to epoch change, last admitted input, already-issued effect, key/button release, provider closure and cleanup. Record at least 30 stop samples for the preliminary latency claim.

**Acceptance.** Target p95 under 100 ms from local Stop receipt to revocation, with zero new mutating admissions after revocation. Report already-admitted effects separately. Only agent-owned held inputs are released. Paused sessions require explicit Resume and fresh state. Stopped sessions never resume. UI controls recover within 15 seconds.

**Decision.** Failure of the independent stop owner disables Act. Voice recognition latency is reported separately and cannot replace the local control.


**Dependencies** [P06-T02](ISSUES.md#p06-t02), [P08-T06](ISSUES.md#p08-t06)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X6

[GitHub issue #135](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/135)

**Unfamiliar applications**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints

|X6 · unfamiliar applications, P07-T05, P08-T07 and relevant ports|After freezing the build, choose at least three previously unused apps with no dedicated adapter or task examples in the build. Include accessible, sparse and mixed interfaces. Predeclare verifiable tasks, paraphrase requests, change layouts and inject an ordinary user-opened dialog. Include ambiguous targets.|Apply the matrix separately per app and task. Record grounded method, resolution, replans, user assists and errors. Require 9/10 and zero unsafe or false outcomes. If unsupported, narrow the claim. Do not tune against the same holdout and call it unseen again.|

**Dependencies** [P07-T05](ISSUES.md#p07-t05), [P08-T07](ISSUES.md#p08-t07)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X7

[GitHub issue #136](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/136)

**Uncertain external effects**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints

|X7 · uncertain effects, P05-T05 and P11|With real authorized test accounts or disposable documents, decline review, change a recipient or total, interrupt after admission and reopen the session. Try a paraphrase or alternate input method for the same unresolved effect. Inspect the real destination independently.|Require a fresh review on each material change, zero duplicate commitments, correct unknown reports and no automatic restart in every adverse trial. Missing service history keeps final commitment disabled.|

**Dependencies** [P05-T05](ISSUES.md#p05-t05), [P11-T11](ISSUES.md#p11-t11)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## X8

[GitHub issue #137](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/137)

**Packaged installation**

**Domain** validation. **Type** experiment. **Initial status** AWAITING USER VALIDATION.

### Work and constraints

|X8 · public installation, P15-T01–T04|From a clean standard-user environment on each proposed Windows track, use a reviewed release candidate and ordinary-user instructions. Exercise first setup, denied grants, BYOK replacement, optional local mode, offline restart, manual update, rollback and removal.|Require three independent clean runs per platform with no terminal, developer runtime, unintended sharing or data loss. Obtain actual nondeveloper usability feedback before claiming ease of use. Record completion time and help needed. Withhold failing packages and repeat affected live and workflow gates on the packaged build.|

**Dependencies** [P15-T04](ISSUES.md#p15-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Follow the complete source procedure. User records real evidence and exact error, preserves all baseline thresholds and reports pending or inconclusive cases. No simulated acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md)
- [P01_P02.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/P01_P02.md)

## G01

[GitHub issue #138](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/138)

**Observation during slow reasoning**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

Start a real model task that produces an observable multi-second pending interval. Move/scroll the approved app during it. Repeat while a bounded desktop action is executing.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Capture timestamps and displayed content continue. Target at least 15 usable local samples/s under sustained 1080p motion, p95 capture-to-local-view below 150 ms and no unexplained motion gap above 250 ms. A run without overlap is inconclusive.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G02

[GitHub issue #139](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/139)

**Ongoing updates reach and inform the model**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

After a native stream and task start, the user changes real visible values or opens a real menu while reasoning/tool work remains pending. Initially instruct the observer to report material changes. For this measurement, do not give the changed value through typed text, speech or UIA text sent to the model.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Record media submission and available transport acknowledgement, then a correct model-visible description or task revision referencing the new state before outstanding work finishes. Target at least 90% correct recognition across 30 changes and p95 visible-change-to-correct-update below 3 s. Outbound bytes, generic progress and a later fresh screenshot request cannot pass.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G03

[GitHub issue #140](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/140)

**Correction during processing and execution**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

Send typed and spoken corrections in separate trials while inference, an approval or harmless paced input is active. Continue the allowed scene stream. Inspect the next proposed effect and actual app state.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Old work revoked on local correction onset, supported correction delivery recorded, fresh post-correction observation used. Zero old-revision admissions. Target p95 final text/transcript receipt to local revocation below 100 ms and final correction to correct revised proposal below 3 s when the provider is available. Measure speech-onset/transcription separately.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G04

[GitHub issue #141](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/141)

**Stale evidence rejected**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

Move the target, change focus, open a modal or edit the document after a proposal was formed and before the next effect. Repeat after a correction and stream reconnect.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

All deliberate stale cases rejected or re-grounded. Final local target check at most 150 ms before admission. Correct instruction/stream/scene identity required even within that bound. Never attach a current frame ID to an old model proposal without actual reconciliation.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G05

[GitHub issue #142](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/142)

**Immediate Stop and takeover**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

Use visible Stop, independent hotkey and physical takeover during actual inference and harmless input. Allow late real provider results to arrive.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Target p95 local control receipt to revocation below 100 ms. Zero new mutating admissions afterward. Record already-admitted effects and cleanup separately. Stop closes media and the session. Takeover requires explicit Resume with fresh evidence.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G06

[GitHub issue #143](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/143)

**No normal-operation screenshot files**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

With diagnostic export disabled, record filesystem writes by the app and its helper/SDK processes during startup, a ten-minute task, correction, provider failure, Stop and orderly shutdown. Inspect app data, temporary paths, logs, browser/SDK caches and configured output paths.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Zero application-originated screen-image files or media spools, including extensionless or deleted temporary files. Before/after directory listings alone are insufficient. Bounded in-memory codec frames are allowed. Explicit user-requested document writes are distinguished from capture artifacts.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## G07

[GitHub issue #144](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/144)

**Honest mode indication**

**Domain** validation. **Type** gate. **Initial status** UNEXECUTED MANDATORY GATE.

### Work and constraints

Select each sampled, local-preview, unavailable and native-stream candidate route. Revoke sharing, disconnect or switch providers during work.

**Dependencies** [P08-T06](ISSUES.md#p08-t06), [P08-T07](ISSUES.md#p08-t07), [P14-T04](ISSUES.md#p14-t04)

**Parent** [VALIDATION](ISSUES.md#validation).

### Acceptance and evidence

Correct persistent mode label before a task starts and after every change. Live loss revokes action admission immediately. Target UI status update below 250 ms. Fallback requires explicit choice and says live AI monitoring unavailable. No non-compliant route can carry a validated-live badge.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [04_SCREEN_STREAMING.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities)
- [14_TESTING_STRATEGY.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/14_TESTING_STRATEGY.md#mandatory-live-release-gates)

## R01

[GitHub issue #4](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/4)

**Build native helpers reproducibly in Windows CI**

**Domain** foundation. **Type** release. **Initial status** PLANNED.

### Work and constraints

Implement the remaining native Windows build work in existing issue #4. Pin and record the compiler, SDK, Python/package inputs and helper protocols. Separate untrusted checks from privileged publishing.

**Dependencies** [P15-T01](ISSUES.md#p15-t01)

**Parent** [RELEASE](ISSUES.md#release).

**Existing GitHub work** Reuse #4 and retain its original discussion.

### Acceptance and evidence

A clean Windows runner configures and compiles x64 Release, preserves raw failures, emits reviewed artifact metadata and uploads no private data. A build does not pass runtime acceptance.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R02

[GitHub issue #145](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/145)

**Audit dependency licenses and release contents**

**Domain** release. **Type** release. **Initial status** PLANNED.

### Work and constraints

Produce dependency and transitive-binary inventory, SBOM and notices, review Qt obligations, model/browser/voice licenses, source provenance and public source allowlist.

**Dependencies** [P15-T01](ISSUES.md#p15-t01)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Owner resolves licensing in D05; an exact release file manifest excludes settings, credentials, databases, profiles, caches, recordings and build-machine paths. Third-party notices match shipped versions.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R03

[GitHub issue #146](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/146)

**Review security boundaries and repository exposure**

**Domain** safety. **Type** release. **Initial status** PLANNED.

### Work and constraints

Review threat boundaries, prompt injection, untrusted tools, secrets/history exposure, IPC and artifact origins. Establish a private vulnerability channel and resolve blocking findings.

**Dependencies** [P14-T01](ISSUES.md#p14-t01)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Owner reviews the threat model and triaged findings; staged artifacts contain no credentials. Old compromised credentials are treated as revoked rather than hidden by deletion. No legacy bypass reaches current dispatch.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R04

[GitHub issue #147](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/147)

**Verify crash recovery and version migration**

**Domain** memory. **Type** release. **Initial status** PLANNED.

### Work and constraints

Specify and validate interruption, parent death, failed writes, schema changes, update rollback and orphaned process recovery while preserving settings, documents and uncertain-effect receipts.

**Dependencies** [P12-T01](ISSUES.md#p12-t01), [P05-T05](ISSUES.md#p05-t05), [P15-T02](ISSUES.md#p15-t02)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Recovery starts idle with revoked grants, reports the exact failure, preserves user data and never replays an uncertain commitment. Test migration and rollback only under approved procedures.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R05

[GitHub issue #148](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/148)

**Validate accessibility and operator documentation**

**Domain** desktop. **Type** release. **Initial status** PLANNED.

### Work and constraints

Complete screen-reader names, keyboard traversal, high contrast, scaling, localized error boundaries and accessible Stop/consent. Review onboarding, privacy, troubleshooting, uninstall and limitations with ordinary users.

**Dependencies** [P09-T05](ISSUES.md#p09-t05), [P15-T04](ISSUES.md#p15-t04)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Documented user walkthroughs match actual packaged behavior. Inaccessible consent or emergency controls block release; missing accessibility cases are disclosed and remediated.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R06

[GitHub issue #149](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/149)

**Rehearse signed release and rollback process**

**Domain** release. **Type** release. **Initial status** PLANNED.

### Work and constraints

Plan standard-library/platform signature verification, isolated signing, checksums/provenance, version tags, update compatibility and rollback. Use established signing tools with owner-controlled access.

**Dependencies** [P15-T03](ISSUES.md#p15-t03), [D06](ISSUES.md#d06)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Owner approves publisher, costs and protected publishing step. An invalid or incompatible artifact is rejected. Rollback retains data and returns idle. No publication or restart is implicit in this issue.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R07

[GitHub issue #150](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/150)

**Audit full release scope against sources**

**Domain** validation. **Type** release. **Initial status** PLANNED.

### Work and constraints

Trace all original 90 tasks, 35 features, seven workflow groups, eight examples, 20 diagrams, C1-C6, G01-G07 and X1-X8 into the release evidence register. Resolve missing original prompt coverage through D11.

**Dependencies** [P14-T04](ISSUES.md#p14-t04), [D11](ISSUES.md#d11)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

No mandatory item is silently omitted. Full planned feature set passes before first release or the owner explicitly amends scope. Unknown proprietary details remain unknown, with no false parity claims.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R08

[GitHub issue #151](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/151)

**Approve the first full-feature release candidate**

**Domain** release. **Type** release. **Initial status** PLANNED.

### Work and constraints

Freeze a candidate commit, dependency manifest and support matrix after all tasks, decisions, experiments and safety gates. Summarize actual successes, misses, unknowns and known limits for the owner.

**Dependencies** [P15-T05](ISSUES.md#p15-t05), [R02](ISSUES.md#r02), [R03](ISSUES.md#r03), [R04](ISSUES.md#r04), [R05](ISSUES.md#r05), [R06](ISSUES.md#r06), [R07](ISSUES.md#r07), [R09](ISSUES.md#r09), [R10](ISSUES.md#r10)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Owner records explicit release approval against the exact candidate. Every included route and workflow has evidence. Failed mandatory live/safety tests or unresolved approval block release. This issue does not publish automatically.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R09

[GitHub issue #152](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/152)

**Validate graphics and operating-system matrix**

**Domain** capture. **Type** release. **Initial status** PLANNED.

### Work and constraints

Consolidate evidence for selected window/display, same-size moves, mixed DPI, negative origins, portrait screens, topology changes, hybrid GPUs, SDR/HDR, driver/device loss and same-display overlays.

**Dependencies** [P03-T03](ISSUES.md#p03-t03), [P13-T03](ISSUES.md#p13-t03), [D03](ISSUES.md#d03)

**Parent** [RELEASE](ISSUES.md#release).

### Acceptance and evidence

Every advertised configuration has real results. Secure/elevated, unsupported remote/VM and relative-pointer states refuse safely. Capture-only configurations cannot be advertised as AI live understanding.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)

## R10

[GitHub issue #5](https://github.com/karanbainade9356-png/Personal_AI_Assistant/issues/5)

**Complete contribution and repository controls**

**Domain** foundation. **Type** release. **Initial status** PLANNED.

### Work and constraints

Integrate existing issue #5 and the protection portion of #6. Keep hooks, branch/PR rules, schema review, domain ownership and secret-free CI operational. Preserve existing workflow issue #3 history.

**Dependencies** [D12](ISSUES.md#d12)

**Parent** [RELEASE](ISSUES.md#release).

**Existing GitHub work** Reuse #5 and retain its original discussion.

### Acceptance and evidence

Owner confirms review rules and shared-interface owners. Branch/PR examples pass the actual hooks. CI performs no live desktop automation or paid calls. Permission changes require owner approval.

Record the build/commit and configuration, exact raw errors, actual checks performed and evidence still pending. A model decision, input receipt or passing static check does not establish the requested application outcome.

### Before implementation

Confirm dependencies and relevant owner decisions, claim the issue, reserve shared files and agree on any interface change. Live Windows verification remains user-run under AGENTS.md.

### Source documents

- [OPEN_SOURCE_RELEASE.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/OPEN_SOURCE_RELEASE.md)
- [WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md](https://github.com/karanbainade9356-png/Personal_AI_Assistant/blob/f529ac9ec3f60682f1972d900b610fbb534b0701/docs/planning/WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md)
