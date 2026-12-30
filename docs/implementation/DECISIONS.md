# Owner decisions and consultation points

The owner confirmed full planned scope before first release, retains product/privacy/spending/release authority, and requested unassigned issues organized by domain. These are recorded choices. Further choices below remain unresolved until the owner records an outcome in the linked issue.

A decision is not approved because its issue is closed. Record options, evidence, cost/privacy consequences, the selected choice, rationale, affected tasks, approver, date and conditions that reopen it. Keep credentials and private task contents outside issue comments.

## Decision register

| ID | Consultation needed | Domain | Affected tasks |
|---|---|---|---|
| [D01](ISSUES.md#d01) | Select and qualify the primary live model interface | providers | P01-T04, P04-T04, P08-T02, P08-T05, P08-T06 |
| [D02](ISSUES.md#d02) | Approve sharing scope and private handoffs | safety | P04-T01, P05-T02, P08-T01, P09-T05 |
| [D03](ISSUES.md#d03) | Approve hardware and Windows support matrix | capture | P03-T03, P13-T03, P14-T04, P15-T05 |
| [D04](ISSUES.md#d04) | Approve API budgets and credential handling · [Proposal for review](API_BUDGETS.md) | providers | P05-T04, P08-T02, P12-T03, P13-T03 |
| [D05](ISSUES.md#d05) | Approve licensing and repository protection · [Proposal for review](LICENSING_AND_PROTECTION.md) | release | P15-T01, P15-T03, P15-T04 |
| [D06](ISSUES.md#d06) | Select packaging signing and update policy · [Proposal for review](PACKAGING_AND_UPDATES.md) | release | P15-T02, P15-T03, P15-T05 |
| [D07](ISSUES.md#d07) | Approve retained memory and deletion behavior · [Proposal for review](MEMORY_AND_DELETION.md) | memory | P12-T01, P12-T02 |
| [D08](ISSUES.md#d08) | Approve supported provider and local-model configurations · [Capability matrix for review](PROVIDER_SUPPORT.md) | providers | P12-T03, P12-T04, P12-T05, P12-T06, P12-T07, P12-T08 |
| [D09](ISSUES.md#d09) | Approve voice focus and emergency-control defaults | desktop | P05-T03, P06-T04, P08-T03, P09-T01, P09-T02 |
| [D10](ISSUES.md#d10) | Approve workflow acceptance and holdout matrix | validation | P07-T05, P11-T09, P11-T11, P14-T06, P14-T07 |
| [D11](ISSUES.md#d11) | Resolve original prompt coverage and research gaps | product | P14-T04, P15-T04 |
| [D12](ISSUES.md#d12) | Approve collaboration and review authority | foundation | P01-T01, P14-T01, P15-T03 |
| [D13](ISSUES.md#d13) | Approve full-feature release and phase entry | product | P15-T05 |

## Required phase consultation

At phase entry, the teammate summarizes ready prerequisites, evidence, files/interfaces to change, unresolved decisions, spend or sharing implications and the proposed acceptance procedure. The owner approves the concrete scope or narrows it. At exit, present the actual build, outcome, raw errors and unexecuted checks. The owner decides whether to accept evidence and advance.

For routine implementation choices within already approved contracts, teammates may proceed and document their reasoning. Changes to product scope, capture scope, exported data, input authority, persistence, paid use, licenses, publisher identity or release claims require a decision first. This avoids asking the owner to approve every internal line of code while preserving meaningful control.

No user reply means no decision. A failed model qualification keeps mandatory live capability blocked. If the full release proves infeasible, present measured limits and alternatives to the owner instead of silently shipping a reduced claim.

## Decisions already settled by the existing plan

Retain Python/PySide6, C++/WinRT WGC/D3D11 capture, restricted IPC, isolated COM owners, and normal Windows consent. Standardize active development and CI on **Python 3.11 x64**. Run UI Automation and input in a separate **Python** worker process (`automation/` using `comtypes` + `ctypes` `SendInput`), revisiting C++ only if real Windows measurements show a bottleneck. See [MASTER_PLAN.md](../MASTER_PLAN.md) for the staged build order; final release version numbers are deferred until a prototype reaches releasable quality. Input, application launch, and COM code must meet `AGENTS.md`.

## Projects permission

The GitHub API returned INSUFFICIENT_SCOPES for Projects access even after the owner reported saving a project-enabled token. The API continued selecting the older credential. The board was subsequently created through the already signed-in browser and verified with 147 Todo items. Automated API access remains unresolved. Never paste a credential into an issue or chat or change permissions automatically.
