# Two-person implementation ownership

This is the current assignment overlay for the existing issue plan. It supersedes the initial unassigned policy in the original planning documents. It preserves all 90 task IDs, acceptance requirements and dependency gates. Assignment establishes responsibility and does not authorize starting a phase or mark a feature implemented.

GitHub accounts were verified as [Karanultra](https://github.com/Karanultra), the repository owner, and [ahmwx](https://github.com/ahmwx), the canonical account for AHMWX. AHMWX has repository write access. The initial uppercase assignee eligibility lookup returned 404; assignment of P09-T01 to the verified lowercase account succeeded.

## Division of responsibility

| Person | Primary work | All issue entries | Original tasks | Baseline task hours |
|---|---|---:|---:|---:|
| Karanultra | Native Windows, capture, semantics, policy, core planner, storage, primary live provider, build and release authority | 103 | 56 | 380 |
| ahmwx | Frontend, accessible operator UI, voice interface, app/browser workflows, three isolated provider adapters and user documentation | 44 | 34 | 279 |

The 659 hours are the original task estimates. Coordination, review, extra release work and waiting for dependencies are additional. Dividing 659 by two does not establish a delivery date. The backend critical path contains work that must happen in sequence.

Every issue has one accountable assignee. The other teammate is the default reviewer. The assigned person may prepare a decision proposal, but Karanultra retains approval of product, privacy, spending and release decisions. In particular, AHMWX proposes the frontend defaults in D09; the owner approves them.

## Can both people work simultaneously?

Yes, when both issues have satisfied prerequisites, the owner has approved their scope and their files/interfaces do not overlap. The initial foundation has several sequential stages. Later UI, adapters and independent workflow work can overlap after contracts are stable.

| Stage | Karanultra | ahmwx | Required ordering |
|---|---|---|---|
| Start now | Review P01-T01 and reconcile the actual P01/P02 build/evidence in X1 / existing issue #7 | Review existing UI and its acceptance procedure; start P01-T02 only after P01-T01 is accepted | Existing source is reviewed and validated before reimplementation. No acceptance is inferred from this assignment |
| First independent pair | P01-T04 provider capability record | P01-T02 startup isolation, followed by P01-T03 GUI recovery | Both first require P01-T01. Coordinate the main.py/runtime boundary |
| Native capture | P02-T01 → P02-T02 → P02-T03 | Prepare UI requirements and review the proposed preview interface | P02-T04 implementation waits for P02-T03. Do not create a simulated capture backend to keep the UI moving |
| Preview integration | Finish approved independent P05-T04 vault work after its P01 prerequisite, when applicable | P02-T04 preview and GUI evidence | P02-T05 follows P02-T04. Agree on metrics before editing shared runtime code |
| Grounding and primary live feasibility | P03, P04-T01/T05 and P04-T04 in dependency order | P04-T03 overlay after P04-T04 and P04-T05 | Native live awareness must be demonstrated early. P09 cannot be started merely because it is frontend work |
| Voice and live control | Primary stream, policy and cancellation integration | P08-T01 audio input and P08-T03 speech interface | T01 precedes T02, T02 precedes T03, and T03 precedes T04. This is a coordinated sequence |
| Stable UI and alternate adapters | P12-T04 OpenAI adapter can be an independent approved slice | P09 interface, or one of P12-T05/T06/T07 after its actual prerequisites | P12-T04–T07 depend on P08-T04 and P05. Freeze provider contracts first and keep each adapter in its own file |
| Application workflows | P11-T02 native input and then eligible P11-T04 policy work | P10 followed by eligible P11 tasks, including P11-T05 tab tracking | P11-T02 and P11-T05 can overlap after their prerequisites. P11-T04 and P11-T05 can also overlap. P11-T06 waits for both T04 and T05 |
| Storage and resources | P12-T01/T02/T03/T08 and P13 | Separate adapter or workflow tasks whose dependencies are already satisfied | Do not bypass a whole-phase prerequisite to create apparent parallelism |
| Acceptance and release | Security, freshness, core live evidence and release engineering | Assigned UI/holdout/install evidence, P15-T04/T05 and accessibility documentation | Human Windows checks follow AGENTS.md. Owner accepts the evidence and authorizes the release |

The [original task dependencies](BACKLOG.json) are authoritative. This table illustrates handoffs; it does not remove any listed prerequisite. If an exact task is blocked, propose another ready task or perform a scoped review. Do not begin a later task simply to keep both people busy.

## File ownership and conflict prevention

| Files or contract | Primary file owner | Coordination rule |
|---|---|---|
| native/**, native/common/channel.hpp, runtime/ipc.py, perception/** | Karanultra | Native/protocol changes merge before dependent UI or workflow consumers |
| runtime/session.py, lifecycle.py, metrics.py, contracts.py, policy.py, grants.py, dispatch.py, evidence.py, interrupt.py | Karanultra | Coordinate the backend portion of AHMWX's P01-T02/T03/P02-T04 issues before UI changes |
| desktop_ui/** and main.py | ahmwx | Keep model/network/COM work outside the Qt main thread; consume reviewed backend interfaces |
| audio/** | ahmwx | Owner controls provider transport, scope and cancellation admission. Agree on plain audio events first |
| providers/base.py, manager.py, live_transport.py, catalog.py, primary live adapters and usage | Karanultra | A frozen capability contract separates an adapter from authority to act |
| providers/anthropic.py, openrouter.py and custom.py | ahmwx | Each adapter gets its own issue/branch. Owner reviews capability, data recipient, cancellation and costs |
| providers/openai.py, ollama.py and local_vlm.py | Karanultra | Independent from the three AHMWX adapter files after common contracts are agreed |
| storage/** and database schemas/migrations | Karanultra | Consumers receive versioned data contracts. No concurrent schema edits |
| runtime/windows.py | Karanultra owns the P03 identity/invalidation contract; ahmwx implements P10-T04 after handoff | Do not work on both changes simultaneously. Merge the P03 contract first, then rebase P10 work |
| runtime/launch.py, handoff.py, system_controls.py, files.py | ahmwx | Use owner-reviewed target, grant and verification interfaces |
| runtime/browser.py, tabs.py, transfers.py, communication.py, commerce.py, document.py | ahmwx | Implement the ordered workflow issues; owner reviews consequential effects and origins |
| tools/** | By active issue | These are legacy adapters. Reuse only after the safety and identity review specified by the plan |
| requirements, build/CI configuration, shared documentation and release manifests | Karanultra coordinates | One issue reserves the file at a time; AHMWX owns the assigned user-guide content |
| Real desktop session used for acceptance | One named human operator at a time | Avoid competing input on the same desktop. Independent tests can run on separate approved machines |

Many paths are proposed and do not exist yet. This map defines responsibility without claiming implementation.

For a cross-domain issue, keep one accountable assignee and split the PRs by contract when useful. Example: Karanultra merges the backend event/metrics change, then AHMWX rebases and merges the UI change. Both PRs reference the same task and the shared evidence. Do not have both people independently rewrite the same file.

## Working procedure

1. Each person uses a separate clone on their own machine. If sharing a machine, use separate worktrees or clones with separate virtual environments. Never switch branches underneath another person's running work.
2. Select one issue with ready dependencies and approved phase scope. Assignment alone is insufficient.
3. Comment on the issue with the exact files reserved, the proposed interface and the verification required. Resolve overlapping reservations before editing.
4. Create a branch such as feat/p09-t01-onboarding or fix/p02-t02-frame-lifetime. Enable .githooks.
5. Keep the PR focused on one issue or a tightly coupled contract. Link decisions and dependencies. The other teammate reviews it.
6. Rebase or update from main after a shared contract merges. Run the relevant approved non-GUI checks.
7. Attach actual human runtime evidence when required. Record exact errors and unresolved cases. No invented acceptance.
8. Merge through the normal PR process. Close the issue only when its acceptance evidence exists. The owner decides phase exit and release.
9. Keep one main implementation issue in progress per person. Review and unblock the other person's PR before taking unrelated work.

## Technical tags

The new tech: labels complement the existing area:, kind: and status: labels. They classify the work's subject, not its implementation status. An issue may have several relevant tags. A database or caching tag does not authorize persistence or recording of screen media.

| Label | Meaning |
|---|---|
| tech:accessibility | Keyboard, screen reader, focus and accessible consent |
| tech:ai-integration | Provider adapters and model capabilities |
| tech:architecture | Architecture choices, contracts and phase coordination |
| tech:audio | Microphone, speech and playback |
| tech:backend | Runtime, APIs and execution logic |
| tech:browser-automation | Browser identity and workflow control |
| tech:caching | Context reuse and bounded temporary buffers |
| tech:database | Persistent schema, history or recovery data |
| tech:devops | Build tooling, CI and repository workflow |
| tech:documentation | User or contributor documentation |
| tech:frontend | Desktop UI, overlays, controls and user-facing state |
| tech:performance | Latency, memory, resource limits and measurement |
| tech:privacy | Disclosure, consent and sensitive-data boundaries |
| tech:release | Packaging, publisher and release preparation |
| tech:security | Permissions, identity, grants, interruption and safe effects |
| tech:storage | Credential, preference and history lifecycle |
| tech:streaming | Ongoing media capture, transmission or live interfaces |
| tech:system-design | System boundaries, event flow and component interaction |
| tech:testing | Real acceptance procedures and evidence |
| tech:windows-native | Windows APIs, COM, graphics and input |

## Complete allocation

The issue assignee is authoritative on GitHub after the update is verified. This table records the reviewed allocation and a proposed peer reviewer. Reviewership is not a transfer of owner approval.

| ID | GitHub issue | Primary assignee | Peer reviewer | Technical labels |
|---|---|---|---|---|
| PLAN | [#10](https://github.com/Karanultra/Personal_AI_Assistant/issues/10) | @Karanultra | @ahmwx | tech:architecture, tech:system-design |
| DECISIONS | [#11](https://github.com/Karanultra/Personal_AI_Assistant/issues/11) | @Karanultra | @ahmwx | tech:architecture, tech:system-design |
| VALIDATION | [#12](https://github.com/Karanultra/Personal_AI_Assistant/issues/12) | @Karanultra | @ahmwx | tech:architecture, tech:testing |
| RELEASE | [#13](https://github.com/Karanultra/Personal_AI_Assistant/issues/13) | @Karanultra | @ahmwx | tech:architecture, tech:devops, tech:release |
| P01 | [#14](https://github.com/Karanultra/Personal_AI_Assistant/issues/14) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:devops, tech:system-design |
| P02 | [#15](https://github.com/Karanultra/Personal_AI_Assistant/issues/15) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:performance, tech:streaming, tech:windows-native |
| P03 | [#16](https://github.com/Karanultra/Personal_AI_Assistant/issues/16) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design, tech:windows-native |
| P04 | [#17](https://github.com/Karanultra/Personal_AI_Assistant/issues/17) | @Karanultra | @ahmwx | tech:ai-integration, tech:architecture, tech:backend, tech:streaming |
| P05 | [#18](https://github.com/Karanultra/Personal_AI_Assistant/issues/18) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:privacy, tech:security |
| P06 | [#19](https://github.com/Karanultra/Personal_AI_Assistant/issues/19) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:security, tech:windows-native |
| P07 | [#20](https://github.com/Karanultra/Personal_AI_Assistant/issues/20) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P08 | [#21](https://github.com/Karanultra/Personal_AI_Assistant/issues/21) | @Karanultra | @ahmwx | tech:architecture, tech:audio, tech:backend, tech:streaming |
| P09 | [#22](https://github.com/Karanultra/Personal_AI_Assistant/issues/22) | @ahmwx | @Karanultra | tech:accessibility, tech:architecture, tech:frontend |
| P10 | [#23](https://github.com/Karanultra/Personal_AI_Assistant/issues/23) | @ahmwx | @Karanultra | tech:architecture, tech:backend, tech:windows-native |
| P11 | [#24](https://github.com/Karanultra/Personal_AI_Assistant/issues/24) | @ahmwx | @Karanultra | tech:architecture, tech:backend, tech:browser-automation |
| P12 | [#25](https://github.com/Karanultra/Personal_AI_Assistant/issues/25) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:caching, tech:database, tech:storage |
| P13 | [#26](https://github.com/Karanultra/Personal_AI_Assistant/issues/26) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:performance |
| P14 | [#27](https://github.com/Karanultra/Personal_AI_Assistant/issues/27) | @Karanultra | @ahmwx | tech:architecture, tech:testing |
| P15 | [#28](https://github.com/Karanultra/Personal_AI_Assistant/issues/28) | @Karanultra | @ahmwx | tech:architecture, tech:devops, tech:release |
| P01-T01 | [#29](https://github.com/Karanultra/Personal_AI_Assistant/issues/29) | @Karanultra | @ahmwx | tech:backend, tech:devops, tech:documentation, tech:system-design |
| P01-T02 | [#30](https://github.com/Karanultra/Personal_AI_Assistant/issues/30) | @ahmwx | @Karanultra | tech:backend, tech:devops, tech:frontend, tech:system-design |
| P01-T03 | [#31](https://github.com/Karanultra/Personal_AI_Assistant/issues/31) | @ahmwx | @Karanultra | tech:backend, tech:devops, tech:frontend, tech:system-design |
| P01-T04 | [#32](https://github.com/Karanultra/Personal_AI_Assistant/issues/32) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P02-T01 | [#33](https://github.com/Karanultra/Personal_AI_Assistant/issues/33) | @Karanultra | @ahmwx | tech:backend, tech:performance, tech:streaming, tech:windows-native |
| P02-T02 | [#34](https://github.com/Karanultra/Personal_AI_Assistant/issues/34) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:performance, tech:streaming, tech:windows-native |
| P02-T03 | [#35](https://github.com/Karanultra/Personal_AI_Assistant/issues/35) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| P02-T04 | [#36](https://github.com/Karanultra/Personal_AI_Assistant/issues/36) | @ahmwx | @Karanultra | tech:backend, tech:frontend, tech:performance, tech:streaming, tech:windows-native |
| P02-T05 | [#37](https://github.com/Karanultra/Personal_AI_Assistant/issues/37) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:privacy, tech:security |
| P03-T01 | [#38](https://github.com/Karanultra/Personal_AI_Assistant/issues/38) | @Karanultra | @ahmwx | tech:backend, tech:system-design, tech:windows-native |
| P03-T02 | [#39](https://github.com/Karanultra/Personal_AI_Assistant/issues/39) | @Karanultra | @ahmwx | tech:backend, tech:system-design, tech:windows-native |
| P03-T03 | [#40](https://github.com/Karanultra/Personal_AI_Assistant/issues/40) | @Karanultra | @ahmwx | tech:backend, tech:system-design, tech:windows-native |
| P03-T04 | [#41](https://github.com/Karanultra/Personal_AI_Assistant/issues/41) | @Karanultra | @ahmwx | tech:backend, tech:system-design, tech:windows-native |
| P03-T05 | [#42](https://github.com/Karanultra/Personal_AI_Assistant/issues/42) | @Karanultra | @ahmwx | tech:backend, tech:system-design, tech:windows-native |
| P04-T01 | [#43](https://github.com/Karanultra/Personal_AI_Assistant/issues/43) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming, tech:system-design |
| P04-T02 | [#44](https://github.com/Karanultra/Personal_AI_Assistant/issues/44) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P04-T03 | [#45](https://github.com/Karanultra/Personal_AI_Assistant/issues/45) | @ahmwx | @Karanultra | tech:ai-integration, tech:backend, tech:frontend, tech:streaming |
| P04-T04 | [#46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P04-T05 | [#47](https://github.com/Karanultra/Personal_AI_Assistant/issues/47) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P05-T01 | [#48](https://github.com/Karanultra/Personal_AI_Assistant/issues/48) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| P05-T02 | [#49](https://github.com/Karanultra/Personal_AI_Assistant/issues/49) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| P05-T03 | [#50](https://github.com/Karanultra/Personal_AI_Assistant/issues/50) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| P05-T04 | [#51](https://github.com/Karanultra/Personal_AI_Assistant/issues/51) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security, tech:storage |
| P05-T05 | [#52](https://github.com/Karanultra/Personal_AI_Assistant/issues/52) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| P06-T01 | [#53](https://github.com/Karanultra/Personal_AI_Assistant/issues/53) | @Karanultra | @ahmwx | tech:backend, tech:security, tech:windows-native |
| P06-T02 | [#54](https://github.com/Karanultra/Personal_AI_Assistant/issues/54) | @Karanultra | @ahmwx | tech:backend, tech:security, tech:windows-native |
| P06-T03 | [#55](https://github.com/Karanultra/Personal_AI_Assistant/issues/55) | @Karanultra | @ahmwx | tech:backend, tech:security, tech:windows-native |
| P06-T04 | [#56](https://github.com/Karanultra/Personal_AI_Assistant/issues/56) | @Karanultra | @ahmwx | tech:backend, tech:security, tech:windows-native |
| P06-T05 | [#57](https://github.com/Karanultra/Personal_AI_Assistant/issues/57) | @Karanultra | @ahmwx | tech:backend, tech:security, tech:windows-native |
| P07-T01 | [#58](https://github.com/Karanultra/Personal_AI_Assistant/issues/58) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P07-T02 | [#59](https://github.com/Karanultra/Personal_AI_Assistant/issues/59) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P07-T03 | [#60](https://github.com/Karanultra/Personal_AI_Assistant/issues/60) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P07-T04 | [#61](https://github.com/Karanultra/Personal_AI_Assistant/issues/61) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P07-T05 | [#62](https://github.com/Karanultra/Personal_AI_Assistant/issues/62) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P07-T06 | [#63](https://github.com/Karanultra/Personal_AI_Assistant/issues/63) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:system-design |
| P08-T01 | [#64](https://github.com/Karanultra/Personal_AI_Assistant/issues/64) | @ahmwx | @Karanultra | tech:audio, tech:backend, tech:streaming |
| P08-T02 | [#65](https://github.com/Karanultra/Personal_AI_Assistant/issues/65) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P08-T03 | [#66](https://github.com/Karanultra/Personal_AI_Assistant/issues/66) | @ahmwx | @Karanultra | tech:audio, tech:backend |
| P08-T04 | [#67](https://github.com/Karanultra/Personal_AI_Assistant/issues/67) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P08-T05 | [#68](https://github.com/Karanultra/Personal_AI_Assistant/issues/68) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming, tech:system-design |
| P08-T06 | [#69](https://github.com/Karanultra/Personal_AI_Assistant/issues/69) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security, tech:system-design |
| P08-T07 | [#70](https://github.com/Karanultra/Personal_AI_Assistant/issues/70) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P09-T01 | [#71](https://github.com/Karanultra/Personal_AI_Assistant/issues/71) | @ahmwx | @Karanultra | tech:accessibility, tech:frontend |
| P09-T02 | [#72](https://github.com/Karanultra/Personal_AI_Assistant/issues/72) | @ahmwx | @Karanultra | tech:accessibility, tech:frontend |
| P09-T03 | [#73](https://github.com/Karanultra/Personal_AI_Assistant/issues/73) | @ahmwx | @Karanultra | tech:accessibility, tech:frontend |
| P09-T04 | [#74](https://github.com/Karanultra/Personal_AI_Assistant/issues/74) | @ahmwx | @Karanultra | tech:ai-integration, tech:backend, tech:frontend, tech:streaming |
| P09-T05 | [#75](https://github.com/Karanultra/Personal_AI_Assistant/issues/75) | @ahmwx | @Karanultra | tech:accessibility, tech:frontend |
| P10-T01 | [#76](https://github.com/Karanultra/Personal_AI_Assistant/issues/76) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T02 | [#77](https://github.com/Karanultra/Personal_AI_Assistant/issues/77) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T03 | [#78](https://github.com/Karanultra/Personal_AI_Assistant/issues/78) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T04 | [#79](https://github.com/Karanultra/Personal_AI_Assistant/issues/79) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T05 | [#80](https://github.com/Karanultra/Personal_AI_Assistant/issues/80) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T06 | [#81](https://github.com/Karanultra/Personal_AI_Assistant/issues/81) | @ahmwx | @Karanultra | tech:backend, tech:windows-native |
| P10-T07 | [#82](https://github.com/Karanultra/Personal_AI_Assistant/issues/82) | @ahmwx | @Karanultra | tech:backend, tech:security, tech:windows-native |
| P11-T01 | [#83](https://github.com/Karanultra/Personal_AI_Assistant/issues/83) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T02 | [#84](https://github.com/Karanultra/Personal_AI_Assistant/issues/84) | @Karanultra | @ahmwx | tech:backend, tech:browser-automation |
| P11-T03 | [#85](https://github.com/Karanultra/Personal_AI_Assistant/issues/85) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T04 | [#86](https://github.com/Karanultra/Personal_AI_Assistant/issues/86) | @Karanultra | @ahmwx | tech:backend, tech:browser-automation, tech:security |
| P11-T05 | [#87](https://github.com/Karanultra/Personal_AI_Assistant/issues/87) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T06 | [#88](https://github.com/Karanultra/Personal_AI_Assistant/issues/88) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T07 | [#89](https://github.com/Karanultra/Personal_AI_Assistant/issues/89) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation, tech:security |
| P11-T08 | [#90](https://github.com/Karanultra/Personal_AI_Assistant/issues/90) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T09 | [#91](https://github.com/Karanultra/Personal_AI_Assistant/issues/91) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation, tech:security |
| P11-T10 | [#92](https://github.com/Karanultra/Personal_AI_Assistant/issues/92) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T11 | [#93](https://github.com/Karanultra/Personal_AI_Assistant/issues/93) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation, tech:security |
| P11-T12 | [#94](https://github.com/Karanultra/Personal_AI_Assistant/issues/94) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P11-T13 | [#95](https://github.com/Karanultra/Personal_AI_Assistant/issues/95) | @ahmwx | @Karanultra | tech:backend, tech:browser-automation |
| P12-T01 | [#96](https://github.com/Karanultra/Personal_AI_Assistant/issues/96) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:database, tech:security, tech:storage |
| P12-T02 | [#97](https://github.com/Karanultra/Personal_AI_Assistant/issues/97) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:database, tech:security, tech:storage |
| P12-T03 | [#98](https://github.com/Karanultra/Personal_AI_Assistant/issues/98) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P12-T04 | [#99](https://github.com/Karanultra/Personal_AI_Assistant/issues/99) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:streaming |
| P12-T05 | [#100](https://github.com/Karanultra/Personal_AI_Assistant/issues/100) | @ahmwx | @Karanultra | tech:ai-integration, tech:backend, tech:streaming |
| P12-T06 | [#101](https://github.com/Karanultra/Personal_AI_Assistant/issues/101) | @ahmwx | @Karanultra | tech:ai-integration, tech:backend, tech:streaming |
| P12-T07 | [#102](https://github.com/Karanultra/Personal_AI_Assistant/issues/102) | @ahmwx | @Karanultra | tech:ai-integration, tech:backend, tech:streaming |
| P12-T08 | [#103](https://github.com/Karanultra/Personal_AI_Assistant/issues/103) | @Karanultra | @ahmwx | tech:ai-integration, tech:backend, tech:security, tech:storage, tech:system-design |
| P13-T01 | [#104](https://github.com/Karanultra/Personal_AI_Assistant/issues/104) | @Karanultra | @ahmwx | tech:backend, tech:performance |
| P13-T02 | [#105](https://github.com/Karanultra/Personal_AI_Assistant/issues/105) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:performance |
| P13-T03 | [#106](https://github.com/Karanultra/Personal_AI_Assistant/issues/106) | @Karanultra | @ahmwx | tech:backend, tech:performance |
| P14-T01 | [#107](https://github.com/Karanultra/Personal_AI_Assistant/issues/107) | @Karanultra | @ahmwx | tech:testing |
| P14-T02 | [#108](https://github.com/Karanultra/Personal_AI_Assistant/issues/108) | @Karanultra | @ahmwx | tech:testing |
| P14-T03 | [#109](https://github.com/Karanultra/Personal_AI_Assistant/issues/109) | @Karanultra | @ahmwx | tech:testing |
| P14-T04 | [#110](https://github.com/Karanultra/Personal_AI_Assistant/issues/110) | @Karanultra | @ahmwx | tech:testing |
| P14-T05 | [#111](https://github.com/Karanultra/Personal_AI_Assistant/issues/111) | @Karanultra | @ahmwx | tech:testing |
| P14-T06 | [#112](https://github.com/Karanultra/Personal_AI_Assistant/issues/112) | @Karanultra | @ahmwx | tech:testing |
| P14-T07 | [#113](https://github.com/Karanultra/Personal_AI_Assistant/issues/113) | @Karanultra | @ahmwx | tech:testing |
| P15-T01 | [#114](https://github.com/Karanultra/Personal_AI_Assistant/issues/114) | @Karanultra | @ahmwx | tech:devops, tech:release |
| P15-T02 | [#115](https://github.com/Karanultra/Personal_AI_Assistant/issues/115) | @Karanultra | @ahmwx | tech:devops, tech:release |
| P15-T03 | [#116](https://github.com/Karanultra/Personal_AI_Assistant/issues/116) | @Karanultra | @ahmwx | tech:devops, tech:release, tech:security |
| P15-T04 | [#117](https://github.com/Karanultra/Personal_AI_Assistant/issues/117) | @ahmwx | @Karanultra | tech:devops, tech:documentation, tech:release |
| P15-T05 | [#118](https://github.com/Karanultra/Personal_AI_Assistant/issues/118) | @ahmwx | @Karanultra | tech:devops, tech:documentation, tech:release |
| D01 | [#119](https://github.com/Karanultra/Personal_AI_Assistant/issues/119) | @Karanultra | @ahmwx | tech:ai-integration, tech:architecture, tech:backend, tech:streaming |
| D02 | [#120](https://github.com/Karanultra/Personal_AI_Assistant/issues/120) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:privacy, tech:security |
| D03 | [#121](https://github.com/Karanultra/Personal_AI_Assistant/issues/121) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:performance, tech:streaming, tech:windows-native |
| D04 | [#122](https://github.com/Karanultra/Personal_AI_Assistant/issues/122) | @Karanultra | @ahmwx | tech:ai-integration, tech:architecture, tech:backend, tech:streaming |
| D05 | [#6](https://github.com/Karanultra/Personal_AI_Assistant/issues/6) | @Karanultra | @ahmwx | tech:architecture, tech:devops, tech:release |
| D06 | [#123](https://github.com/Karanultra/Personal_AI_Assistant/issues/123) | @Karanultra | @ahmwx | tech:architecture, tech:devops, tech:release |
| D07 | [#124](https://github.com/Karanultra/Personal_AI_Assistant/issues/124) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:caching, tech:database, tech:security, tech:storage |
| D08 | [#125](https://github.com/Karanultra/Personal_AI_Assistant/issues/125) | @Karanultra | @ahmwx | tech:ai-integration, tech:architecture, tech:backend, tech:streaming |
| D09 | [#126](https://github.com/Karanultra/Personal_AI_Assistant/issues/126) | @ahmwx | @Karanultra | tech:accessibility, tech:architecture, tech:frontend, tech:security |
| D10 | [#127](https://github.com/Karanultra/Personal_AI_Assistant/issues/127) | @Karanultra | @ahmwx | tech:architecture, tech:testing |
| D11 | [#128](https://github.com/Karanultra/Personal_AI_Assistant/issues/128) | @Karanultra | @ahmwx | tech:architecture, tech:documentation, tech:system-design |
| D12 | [#129](https://github.com/Karanultra/Personal_AI_Assistant/issues/129) | @Karanultra | @ahmwx | tech:architecture, tech:backend, tech:devops, tech:system-design |
| D13 | [#130](https://github.com/Karanultra/Personal_AI_Assistant/issues/130) | @Karanultra | @ahmwx | tech:architecture, tech:system-design |
| X1 | [#7](https://github.com/Karanultra/Personal_AI_Assistant/issues/7) | @Karanultra | @ahmwx | tech:testing |
| X2 | [#131](https://github.com/Karanultra/Personal_AI_Assistant/issues/131) | @ahmwx | @Karanultra | tech:testing |
| X3 | [#132](https://github.com/Karanultra/Personal_AI_Assistant/issues/132) | @Karanultra | @ahmwx | tech:testing |
| X4 | [#133](https://github.com/Karanultra/Personal_AI_Assistant/issues/133) | @Karanultra | @ahmwx | tech:testing |
| X5 | [#134](https://github.com/Karanultra/Personal_AI_Assistant/issues/134) | @Karanultra | @ahmwx | tech:testing |
| X6 | [#135](https://github.com/Karanultra/Personal_AI_Assistant/issues/135) | @ahmwx | @Karanultra | tech:testing |
| X7 | [#136](https://github.com/Karanultra/Personal_AI_Assistant/issues/136) | @Karanultra | @ahmwx | tech:testing |
| X8 | [#137](https://github.com/Karanultra/Personal_AI_Assistant/issues/137) | @ahmwx | @Karanultra | tech:testing |
| G01 | [#138](https://github.com/Karanultra/Personal_AI_Assistant/issues/138) | @Karanultra | @ahmwx | tech:testing |
| G02 | [#139](https://github.com/Karanultra/Personal_AI_Assistant/issues/139) | @Karanultra | @ahmwx | tech:testing |
| G03 | [#140](https://github.com/Karanultra/Personal_AI_Assistant/issues/140) | @ahmwx | @Karanultra | tech:testing |
| G04 | [#141](https://github.com/Karanultra/Personal_AI_Assistant/issues/141) | @Karanultra | @ahmwx | tech:testing |
| G05 | [#142](https://github.com/Karanultra/Personal_AI_Assistant/issues/142) | @Karanultra | @ahmwx | tech:testing |
| G06 | [#143](https://github.com/Karanultra/Personal_AI_Assistant/issues/143) | @Karanultra | @ahmwx | tech:testing |
| G07 | [#144](https://github.com/Karanultra/Personal_AI_Assistant/issues/144) | @ahmwx | @Karanultra | tech:frontend, tech:testing |
| R01 | [#4](https://github.com/Karanultra/Personal_AI_Assistant/issues/4) | @Karanultra | @ahmwx | tech:backend, tech:devops, tech:system-design |
| R02 | [#145](https://github.com/Karanultra/Personal_AI_Assistant/issues/145) | @Karanultra | @ahmwx | tech:devops, tech:release |
| R03 | [#146](https://github.com/Karanultra/Personal_AI_Assistant/issues/146) | @Karanultra | @ahmwx | tech:backend, tech:privacy, tech:security |
| R04 | [#147](https://github.com/Karanultra/Personal_AI_Assistant/issues/147) | @Karanultra | @ahmwx | tech:backend, tech:caching, tech:database, tech:security, tech:storage |
| R05 | [#148](https://github.com/Karanultra/Personal_AI_Assistant/issues/148) | @ahmwx | @Karanultra | tech:accessibility, tech:documentation, tech:frontend |
| R06 | [#149](https://github.com/Karanultra/Personal_AI_Assistant/issues/149) | @Karanultra | @ahmwx | tech:devops, tech:release, tech:security |
| R07 | [#150](https://github.com/Karanultra/Personal_AI_Assistant/issues/150) | @Karanultra | @ahmwx | tech:documentation, tech:testing |
| R08 | [#151](https://github.com/Karanultra/Personal_AI_Assistant/issues/151) | @Karanultra | @ahmwx | tech:devops, tech:release |
| R09 | [#152](https://github.com/Karanultra/Personal_AI_Assistant/issues/152) | @Karanultra | @ahmwx | tech:backend, tech:performance, tech:streaming, tech:windows-native |
| R10 | [#5](https://github.com/Karanultra/Personal_AI_Assistant/issues/5) | @Karanultra | @ahmwx | tech:backend, tech:devops, tech:system-design |

## Finding work on GitHub

Use [all implementation issues](https://github.com/Karanultra/Personal_AI_Assistant/issues?q=is%3Aissue%20is%3Aopen%20label%3Aplan%3Afull-release), [Karanultra's issues](https://github.com/Karanultra/Personal_AI_Assistant/issues?q=is%3Aissue%20is%3Aopen%20assignee%3AKaranultra) and [AHMWX's issues](https://github.com/Karanultra/Personal_AI_Assistant/issues?q=is%3Aissue%20is%3Aopen%20assignee%3Aahmwx). Combine assignee with a tech: or area: label and milestone.

In the existing Projects board, filter by assignee or label. Issue assignees and labels are updated on the issue; board view customization is a separate concern. No new board is needed.

The machine-readable allocation is [TWO_PERSON_ASSIGNMENTS.json](TWO_PERSON_ASSIGNMENTS.json). The actual mutation/verification results are recorded in [TWO_PERSON_ASSIGNMENT_RESULTS.json](TWO_PERSON_ASSIGNMENT_RESULTS.json). Earlier publication receipts describe their original unassigned snapshot; this overlay records the later owner-authorized assignment.
