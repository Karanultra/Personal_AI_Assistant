# GitHub planning handoff

This is the single handoff checklist for finishing GitHub planning and board setup. It does not authorize agent implementation, runtime acceptance or a product release.

## Start here

- Current repository returned by GitHub — [Karanultra/Personal_AI_Assistant](https://github.com/Karanultra/Personal_AI_Assistant).
- Main implementation tracker — [issue #10](https://github.com/Karanultra/Personal_AI_Assistant/issues/10).
- Implementation-plan pull request — [PR #153](https://github.com/Karanultra/Personal_AI_Assistant/pull/153).
- Phase milestones — [milestones](https://github.com/Karanultra/Personal_AI_Assistant/milestones).
- Current account's project list — [Projects](https://github.com/Karanultra?tab=projects).
- Local plan — [README](README.md), [full issues](ISSUES.md), [owner decisions](DECISIONS.md), [team workflow](TEAM_WORKFLOW.md), [publication receipt](GITHUB_SYNC.json) and [source coverage](SOURCE_COVERAGE.md).

The saved board address was https://github.com/users/karanbainade9356-png/projects/1. The repository now resolves under Karanultra. Confirm the existing board through the current account's project list before editing or updating that address. Do not create a replacement board.

## Completed work

| Work | Verified state |
|---|---|
| Backlog | 147 entries, comprising 143 new issues and four reused issues |
| Current issue state | All 147 open and unassigned at this handoff review |
| Implementation baseline | All 90 original task IDs retained across 15 phases |
| Milestones | 16 confirmed through the API, covering 15 phases and cross-cutting decisions/evidence |
| Issue hierarchy | 146 native parent links verified during publication |
| Domain organization | Domain, kind and status labels published; ownership rules and shared-file coordination documented |
| Decisions and evidence | 13 owner-decision records, X1–X8, G01–G07 and 10 release obligations |
| Templates | Implementation task, owner decision and phase review templates added on the plan branch |
| Projects board | Previously observed with all 147 items in Todo, a Full release board view and a second table view named View 2 |
| Documentation preservation | Earlier research and planning files preserved. README changes add navigation |
| Local and remote plan | Published on docs/implementation-issue-plan |
| PR #153 | Open and unmerged at this review; Non-GUI Checks and Validate PR Title and Commits both passed before this handoff addition |

The owner confirmed that the full planned feature set must pass before the first release. The owner approves product, privacy, spending and release decisions. Teammates may propose choices and claim initially unassigned issues. The original 659-hour estimate remains a baseline; added release obligations have not been re-estimated.

## What the permission problem actually is

Repository access works. The credential used during the handoff review reported push, triage, maintain and admin access. It successfully created and updated issues, labels, milestones, sub-issues and the implementation-plan pull request.

The separate Projects GraphQL requests returned `INSUFFICIENT_SCOPES`. The selected credential continued reporting `gist, read:org, repo, workflow`, without `read:project` or `project`, despite the owner's attempts to save another token. The precise credential-selection cause remains unresolved. A fine-grained repository token is not proof of access to a user-owned Projects board.

The board was created through the already signed-in browser. Further table customization stopped after the repeated raw error `could not capture accessibility state for browser window 66566`. One direct credential-manager diagnostic also timed out after 30 seconds. These failures do not mean issue management is unavailable.

## Required remaining work

### 1. Reconcile the repository/account rename and visibility

- [ ] Confirm that Karanultra is the intended account and repository owner.
- [ ] Locate the existing implementation board from the current account's project list and record its actual current URL.
- [ ] Review saved references to karanbainade9356-png in the new implementation documents, publication script configuration, issue bodies and README. Update operational links in a focused PR after confirming redirects and destinations.
- [ ] Preserve original research as historical evidence. Propose any broader link repair separately instead of rewriting old findings.
- [ ] Review repository and board visibility with the owner. The current repository API reports public; the board's current visibility was not rechecked during this handoff. Do not assume the older private-repository description still applies or change visibility automatically.

**Acceptance** — The owner confirms the intended destinations and visibility. The README, main tracker and implementation index lead to the correct existing board and repository.

### 2. Establish working CLI/API Projects access

- [ ] Authenticate the friend's own GitHub account through an approved local login flow.
- [ ] Have the owner grant the friend the repository and project roles required for their work. Repository access and project access are separate.
- [ ] Identify which credential the chosen tool actually uses. GitHub CLI and Git Credential Manager can use different credentials.
- [ ] Verify read access to the existing board before making a change.
- [ ] Verify write access with a small agreed board change and confirm it persisted.

If GitHub CLI is already installed, useful local diagnostics are:

```powershell
gh auth status --hostname github.com
gh api repos/Karanultra/Personal_AI_Assistant --jq '.full_name'
gh project list --owner Karanultra
```

For an existing GitHub CLI login, the documented Projects scope can be requested through:

```powershell
gh auth refresh --hostname github.com --scopes project
```

Follow the interactive authentication flow locally. If it requires a fresh login, use `gh auth login`. The owner or friend completes authentication and security prompts. Do not send tokens through chat, issues, source files, screenshots or diagnostic output. Do not print authentication tokens to prove success.

GitHub's [Projects API guide](https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-api-to-manage-projects) describes `read:project` for reads and `project` for mutations using the documented classic-token flow. Use the authentication method supported by the chosen tool. A successful repository request alone is insufficient.

**Acceptance** — A CLI/API query returns the existing project's title, URL and items without INSUFFICIENT_SCOPES. An approved board edit can be read back.

### 3. Finish board views and repository linkage

- [ ] Confirm every one of the 147 published backlog entries appears once in the existing board.
- [ ] Keep Full release board as the status view. Todo means planned work, not permission to implement.
- [ ] Rename View 2 to Phases and domains.
- [ ] Configure the table to display title, status, assignee, milestone, labels, linked pull requests and sub-issue progress where supported.
- [ ] Group the phase table by milestone. Use area labels for domain filtering.
- [ ] Add saved views for owner decisions and pending user validation if useful.
- [ ] Confirm the board is linked from the repository's Projects area and that the README and main tracker use the verified current board URL.
- [ ] Inspect the import/auto-add workflow. It previously imported open issues from Personal_AI_Assistant. Confirm its current repository and filter, and avoid bringing unrelated repositories into this board.
- [ ] Test a domain or milestone filter against the issue index. Leave assignees empty until teammates claim work.

**Acceptance** — A teammate can find their domain, inspect a phase's children and prerequisites, see pending owner decisions, and claim a bounded issue. No duplicate board or duplicate issue is created.

Additional custom fields, saved views and automatic state transitions are conveniences. They must not replace the existing decision records, dependencies or acceptance criteria.

### 4. Review and merge the implementation-plan pull request

- [ ] Review PR #153 and its latest checks after this handoff file is included.
- [ ] Confirm existing research is preserved, the original task IDs remain intact, and README links are correct.
- [ ] Confirm templates, the issue inventory, decisions, team workflow and publication receipt are present.
- [ ] Obtain the appropriate owner/reviewer approval and merge through the normal PR process.
- [ ] Verify the implementation plan and handoff are accessible from the default branch after merging.

**Acceptance** — The default-branch README points to the plan and board, and CI passes for the merged commit. An open PR is not the same as a merged plan.

### 5. Reconcile operational records after setup

- [ ] Update only the new implementation publication records to reflect the working authentication method and actual board configuration.
- [ ] Preserve the original failure history as dated context rather than continuing to describe a fixed issue as current.
- [ ] Keep GITHUB_SYNC.json aligned with the real issue numbers and board details.
- [ ] Add a completion comment to issue #10 with the board URL, PR/commit, checks performed and any remaining limitations.
- [ ] Review the publisher before rerunning it. It manages issues, milestones and hierarchy; it does not currently synchronize a Projects board through the API. A publisher re-run alone will not fix board configuration.
- [ ] Avoid overwriting teammate edits to managed issue bodies. Review any publisher conflict explicitly.

**Acceptance** — A teammate can follow one consistent set of working links, and the publication record describes observed results.

## Collaboration rules that remain in force

| Area | Rule |
|---|---|
| Product decisions | Owner approves product, privacy, spending and release choices |
| Full release | Full planned feature set and mandatory live requirements must pass unless the owner explicitly amends scope |
| Claiming work | Start unassigned; claim the issue, resolve prerequisites and reserve shared files |
| Development | Issue creation does not authorize a new phase |
| Evidence | Source presence, compilation, local capture, model understanding and task success are separate |
| Verification | Follow AGENTS.md and explicit user authorizations; do not fabricate controls, handles, outcomes or test evidence |
| Sensitive data | Keep credentials, settings, databases, media, profiles and generated environments out of commits |
| Git workflow | Use a branch and PR, enable .githooks, respect commit limits and preserve unrelated work |

All runtime acceptance remains outside this GitHub handoff. Local screen capture does not prove ongoing AI visual understanding during reasoning or action execution.

## Completion record for the friend

Copy this checklist into a final comment on issue #10 and fill it with actual results:

- [ ] Canonical repository and existing board URL confirmed.
- [ ] Owner-approved repository/project access works for the friend.
- [ ] Projects API read and approved write verified, or the exact remaining error recorded.
- [ ] 147 backlog entries reconciled without duplication.
- [ ] Board and phase/domain table configured and verified.
- [ ] Repository linkage and import workflow confirmed.
- [ ] PR #153 reviewed and merged with passing checks.
- [ ] Default-branch navigation and new publication records updated.
- [ ] Preserved original research, task IDs and runtime acceptance boundaries.
- [ ] Remaining limitations stated explicitly.

Record the account/tool used, PR or commit, resulting board URL and the checks that actually ran. Never include the credential itself.
