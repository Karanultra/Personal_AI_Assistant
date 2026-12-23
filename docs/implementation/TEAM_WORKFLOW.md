# Team ownership and parallel work

Issues start unassigned. A teammate comments on an issue with the proposed scope, prerequisites, files to reserve and expected evidence, then requests assignment from a maintainer. Do not assign identities that have not been supplied. Choose one implementer and a reviewer for each active issue. Product and release approval remain with the owner.

## Domain map

Paths describe ownership areas and proposed contracts. Some files do not exist yet. These are collaboration boundaries, not claims of implemented modules.

| Domain label | Responsibility | Primary paths or contracts |
|---|---|---|
| area:foundation | Repository and build | `README.md`, `requirements.txt`, `native/capture_host/CMakeLists.txt`, `.github/`, `scripts/` |
| area:capture | Windows capture | `native/capture_host/`, `native/common/channel.hpp`, `perception/frames.py` |
| area:perception | Windows semantics and grounding | `native/automation_host/tree.cpp`, `native/automation_host/events.cpp`, `perception/`, `runtime/windows.py` |
| area:providers | Live media and model interfaces | `providers/`, `native/capture_host/stream.cpp` |
| area:safety | Authority, privacy and revocation | `runtime/policy.py`, `runtime/grants.py`, `runtime/interrupt.py`, `storage/secrets.py`, `native/automation_host/control.cpp` |
| area:input | Windows input and verification | `native/automation_host/`, `runtime/dispatch.py`, `runtime/evidence.py` |
| area:planner | Planning and outcome verification | `runtime/planner.py`, `runtime/scheduler.py`, `runtime/events.py`, `runtime/verification.py` |
| area:audio | Voice and audio | `audio/`, `providers/live_transport.py` |
| area:desktop | Desktop interface | `desktop_ui/`, `main.py` |
| area:workflows | Apps, files and Windows controls | `runtime/windows.py`, `runtime/handoff.py`, `runtime/document.py`, `tools/` |
| area:browser | Browser, communications and commerce | `runtime/browser.py`, `runtime/communication.py`, `runtime/commerce.py`, `tools/web_playwright.py` |
| area:memory | Storage and integration catalog | `storage/`, `runtime/integrations.py`, `providers/` |
| area:performance | Resources, timing and cost | `runtime/metrics.py`, `providers/usage.py` |
| area:validation | User acceptance and release evidence | `docs/releases/`, `docs/manual-validation.md`, `tests/` |
| area:release | Packaging and distribution | `packaging/`, `docs/user/`, `docs/releases/`, `THIRD_PARTY_NOTICES.md` |
| area:product | Product decisions | `docs/implementation/`, `issue decision records` |

## Shared-file rules

- Coordinate native/common/channel.hpp and Python IPC records between capture, input and runtime maintainers. Agree on protocol version, ownership, cancellation and compatibility before either side changes.
- Providers own network/media adapters. Safety owns disclosure and grants. A provider never receives direct input authority. Changes to providers/live_transport.py require provider, audio and safety review.
- Perception owns source and layout mapping. Input consumes immutable descriptors and independently checks freshness. UIA objects remain on their owner thread.
- Planner owns revisions and scheduling. Safety owns the final revoke/admit decision. Memory owns persistence, with privacy review for new fields.
- Desktop owns main.py and visible controls. Native work cannot block its event thread. Shared requirements, dependency manifests and README changes need coordination with the build/documentation owner.
- Browser, communications and commerce can split after their identity and action contracts are agreed. All routes still pass the same policy, cancellation and result-verification boundaries.
- Reserve a shared file in the relevant issue before edits. If two claims overlap, agree on one integration issue, a smaller interface-first PR or sequential work. Do not independently rewrite the same contract.

## Work states

| State | Required condition |
|---|---|
| Planned | Scope is recorded. No implementation authority inferred. |
| Needs owner decision | A required product choice is pending. Propose options and link the decision issue. |
| Blocked | A prerequisite, access, build or required evidence is unavailable. Record the exact reason. |
| Ready | Required decisions, dependencies and owner phase scope are satisfied. |
| In progress | A named teammate has claimed scope and reserved affected files. |
| In review | Focused PR and actual non-GUI checks are available. |
| Awaiting user validation | A real Windows or provider procedure needs the user's evidence. |
| Accepted | Evidence satisfies the issue and source acceptance criteria, with required owner review. |

Labels and milestones are navigation aids. The issue record and actual dependency outcomes decide readiness. Initial planned labels must not be interpreted as permission to begin.

## Branch and pull request practice

Create a branch such as feat/p03-t01-controls or fix/p02-t02-frame-lifetime from current main. Enable versioned hooks using scripts/install_hooks.ps1. Keep commit subjects within the repository's 50-character limit and include details in the body. Never bypass hooks or include private settings, databases or media.

One focused PR should reference its task ID, decisions, shared interfaces, raw build failures and verification evidence. Existing source may need validation rather than reimplementation. A docs-only PR cannot close runtime acceptance. Do not close a phase automatically when one child PR merges.

## Evidence and release

User-run GUI and desktop checks follow AGENTS.md unless the user explicitly authorizes a particular exception. No mock controls, fabricated handles, invented deltas, synthetic acceptance or delivery-only success. Retain exact stage and raw error, with secrets removed before sharing.

Keep the task's identity, approved source, Windows/app/provider versions, measured source time, outcome and limitations. File writes or screenshots are not required as proof. Privacy test traces remain local unless explicitly reviewed.

Treat any change to a shared protocol, model capability, mask, input path or package as invalidating affected evidence. Re-run only the impacted approved checks. The full release candidate needs all mandatory gates and an explicit owner decision.
