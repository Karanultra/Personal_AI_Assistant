# Full implementation issue plan

This plan turns the existing research into GitHub work that teammates can claim and review. The previous Markdown files remain the preserved design record. [All issue specifications](ISSUES.md), [owner decisions](DECISIONS.md), [domain ownership](TEAM_WORKFLOW.md) and [source coverage](SOURCE_COVERAGE.md) form the new execution layer. [GitHub publication status](GITHUB_STATUS.md) records actual issue and milestone links.

The owner confirmed on 23 December 2026 that the full planned feature set must pass before the first release. The owner approves product, privacy, spending and release decisions. Issues start unassigned and use domain labels. Teammates may propose alternatives and claim work through the issue workflow.

## Scope and status

The original baseline contains 90 task IDs in 15 phases and 659 estimated engineering hours. This issue plan preserves every task and its prerequisites. It adds 13 owner-decision records, 8 experiment records, 7 mandatory live-gate records and 10 release obligations under four coordinating issues. There are 147 backlog entries. Four entries reuse existing GitHub issues rather than creating duplicate work.

The extra review, integration and release obligations have not been added to the baseline estimate. Do not treat 659 hours as a newly estimated total, delivery commitment or team schedule. Milestones have no invented due dates. Full release covers all baseline tasks, including alternate-provider and local-inference tasks, unless the owner explicitly changes scope.

P01/P02 have source recorded. Build and acceptance evidence need reconciliation in the existing validation issue. Earlier interrupted installation activity does not prove a usable build. P03 and later implementation require the stated prerequisites and owner phase approval. This publication authorizes planning and issue management only.

## Start here

1. Open the full implementation tracker from [GitHub status](GITHUB_STATUS.md).
2. Review [decisions](DECISIONS.md) and the relevant phase. Propose options before resolving any open product choice.
3. Claim one unassigned issue using [team workflow](TEAM_WORKFLOW.md). Reserve shared files and agree on interfaces.
4. Implement only after dependencies and applicable owner decisions are resolved.
5. Attach code-review and user-run evidence, then request acceptance. Source presence and a successful build are separate from feature validation.
6. Release only after all included tasks, decision outcomes, experiment evidence and mandatory gates pass and the owner approves the frozen candidate.

## Phase map

| Phase | Scope | Default domain |
|---|---|---|
| P01 | Baseline and isolation | foundation |
| P02 | Live Windows capture | capture |
| P03 | Screen semantics | perception |
| P04 | Read-only model guidance | providers |
| P05 | Safety and cancellation | safety |
| P06 | Verified input | input |
| P07 | Supervised autonomous loop | planner |
| P08 | Live speech and video | audio |
| P09 | Floating interface | desktop |
| P10 | Cross-application work | workflows |
| P11 | Browser and documents | browser |
| P12 | Memory and replanning | memory |
| P13 | Performance | performance |
| P14 | Security and reliability | validation |
| P15 | Distribution | release |

The numeric phases are organizational. The original dependency graph controls execution. P05-T04 credential protection and P04-T04 native streaming feasibility must happen early, before broad autonomous workflow expansion. Read-only P04-T04 depends on P04-T01, P01-T04, P05-T04 and P02-T05. Experiments that involve input require later safety and dispatcher prerequisites.

```mermaid
flowchart TD
    O[Owner choices and scope] --> B[P01 and P02 source and capture evidence]
    B --> S[P03 semantics and scoped export]
    B --> K[Early P05-T04 credential protection]
    S --> N[P04-T04 native streaming feasibility]
    K --> N
    N --> G[P05 safety and P06 verified input]
    G --> A[P07 planning and P08 concurrent steering]
    A --> U[P09 interface and P10 to P12 workflows]
    U --> Q[P13 resources and P14 evidence]
    Q --> R[P15 packaging and full release review]
    D[Decisions revisited at each phase] --> N
    D --> Q
```

## Mandatory live requirement

Preserve C1 local capture, C2 ongoing model input, C3 changed-screen understanding during pending reasoning/actions, C4 concurrent voice/text corrections, C5 fresh action evidence and C6 independent Stop/takeover. Native transport alone cannot qualify the product. Periodic image submissions and local preview do not pass C2/C3.

G01–G07 and X1–X8 have their own issues. Full procedures and thresholds remain in [the existing validation plan](../planning/14_TESTING_STRATEGY.md). No test has been passed by creating these issues.

## GitHub organization

Each phase has a milestone, a phase issue and its original task sub-issues. Owner decisions, release work and experiment/gate records have coordinating parent issues. Labels identify domain, kind and evidence state. Every issue links to source documents, prerequisites, shared-file boundaries and applicable decisions.

The [Projects board](https://github.com/users/karanbainade9356-png/projects/1) was created through the signed-in browser and verified with all 147 items in Todo. It has the Full release board and a second table view. The API credential still returns INSUFFICIENT_SCOPES for Projects, so the board was not synchronized through GraphQL. The table view's attempted rename encountered repeated accessibility capture failures and browser automation stopped. Domain labels, milestones and the issue hierarchy provide the verified work breakdown. Repository visibility is unchanged, so teammates need access to this private repository.

## Maintenance

[BACKLOG.json](BACKLOG.json) is the machine-readable specification. [ISSUES.md](ISSUES.md) is the complete human-readable inventory. [GITHUB_SYNC.json](GITHUB_SYNC.json) stores actual GitHub numbers and relationship results after publication. [The publisher](../../scripts/publish_implementation_plan.py) defaults to validating the plan without network access. Its explicit publish mode creates missing entries, reuses marked issues and records failures before exiting. Do not rerun it to overwrite teammate edits.

```powershell
py -3.13 -B scripts/publish_implementation_plan.py
py -3.13 -B scripts/publish_implementation_plan.py --publish
```

Publishing uses the existing Git credential in memory and never prints it. The script neither assigns teammates nor changes branch protection, repository visibility, secrets or licensing.
