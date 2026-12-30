# Licensing and protection for main

**[D05](../MASTER_PLAN.md#d05) review for [#6](https://github.com/Karanultra/Personal_AI_Assistant/issues/6) · 30 December 2026 · Awaiting owner decisions**

The owner can decide how to protect `main` while ownership review continues.
The proposal requires one independent review and the three existing checks
once both contributors can review each other's work. Keep Apache-2.0 proposed
until the team confirms which files it can license.

## What the review established

| Evidence at [`724799a`](https://github.com/Karanultra/Personal_AI_Assistant/tree/724799a52dbb5a499862bfd715186f3f4561bca8) | Finding | Still open |
|---|---|---|
| [License status](../../LICENSE.md) and GitHub repository metadata | The project describes Apache-2.0 as a proposal. GitHub returned `NOASSERTION`. No root `LICENSE` or third-party notices file was tracked. | Ownership, authorization and the exact scope of any grant |
| GitHub branch and ruleset queries on 30 December | The public repository reported `protected: false` for `main`, no required checks, no rules returned for the branch and no listed rulesets. | Owner approval, configuration and a fresh enforcement check |
| [PR #229](https://github.com/Karanultra/Personal_AI_Assistant/pull/229) | All three PR jobs passed. The two CI jobs also passed on the [main push](https://github.com/Karanultra/Personal_AI_Assistant/actions/runs/52740616502). | Whether GitHub would block a merge without review or with a failing check |

This review leaves the license, access, workflows and branch settings unchanged.
It grants no permission to redistribute the project or publish a release.

## Decision 1 · Which files could carry Apache-2.0?

[GitHub explains the limits of public repository access](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository).
Keep the current status while any of these questions remain unanswered.

1. **Who can grant rights?** For each source and documentation group, record
   its origin, contributors, any employer or third-party rights, prior terms,
   changes and evidence of authorization. Review legacy imports, borrowed
   examples and assets separately. A commit author or CODEOWNERS entry alone
   cannot establish ownership. Keep private agreements out of public issues.
2. **Which terms apply?** If approved, use the complete
   [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) for the
   covered files and identify exclusions explicitly. Review the contributor
   patent grant and its termination conditions. For redistributed Apache
   material, provide the license, mark changed files, preserve applicable
   source notices and reproduce relevant upstream NOTICE attributions where
   required. Keep separate third-party terms with their components.
3. **Which name and assets can ship?** Confirm original branding, icon and
   font rights. Section 6 limits trademark use. Avoid implying endorsement by
   a provider or the product used as a research reference. Exclude or replace
   material with uncertain rights before any approved distribution.

If the owner selects another license, repeat the compatibility review.
Any adoption needs a separate approved change to the license and public
claims. Resolve unclear rights with qualified counsel before release.

## Third-party checks for the Windows build

The [runtime requirements](../../requirements.txt) specify ranges.
These upstream declarations guide the audit. Recheck the actual locked
versions, files and transitive dependencies for each distributed package.

| Direct dependency | Upstream information | Check in the candidate |
|---|---|---|
| [PySide6-Essentials](https://pypi.org/project/PySide6-Essentials/) | LGPLv3, GPLv2 or GPLv3 options and a separate commercial route | Identify the selected terms for each shipped Qt component and plugin |
| [pydantic](https://pypi.org/project/pydantic/) | [MIT](https://opensource.org/license/mit) | Check the bundled core extension and its dependencies separately |
| [comtypes](https://pypi.org/project/comtypes/) | [MIT](https://opensource.org/license/mit) | Preserve the copyright and permission notices |
| [psutil](https://pypi.org/project/psutil/) | [BSD-3-Clause](https://opensource.org/license/bsd-3-clause) | Include the copyright notice, conditions and disclaimer for binary distribution |
| [pywin32](https://pypi.org/project/pywin32/) | The project identifies mixed licenses | Inspect the selected files, their headers and included license texts individually |

[The shell](../../main.py) and [preview](../../desktop_ui/preview.py) import
QtCore, QtGui and QtWidgets. Inventory the actual Qt DLLs, platform plugins,
bindings, Shiboken and [third-party components](https://doc.qt.io/qtforpython-6/licenses.html).
Check [module licensing](https://doc.qt.io/qt-6/licensing.html) individually.
For an LGPLv3 route review [section 4](https://doc.qt.io/qt-6/lgpl.html)
and [Qt's distribution guidance](https://www.qt.io/development/open-source-lgpl-obligations).
Include applicable notices, license texts, corresponding source or a compliant
offer and any required installation information. Demonstrate that users can
replace or relink the covered libraries and run the result. Preserve the
right to reverse engineer for debugging those modifications. Test this
on each [proposed package](PACKAGING_AND_UPDATES.md), including signed MSIX.
If a format prevents compliance, withhold it and reconsider the format,
component or licensing route with the owner.

Separate [development](../../requirements-dev.txt), [legacy](../../requirements-legacy.txt)
and [live trial](../../scripts/requirements-live.txt) dependencies. Check
what ships, including Python, native redistributables, codecs, models,
browsers and voices. For [the locked build](../MASTER_PLAN.md#p15-t01)
and [R02](../MASTER_PLAN.md#r02), reconcile the file manifest, software bill
of materials and notices. Record version, hash, origin, rights holder,
terms, changes, redistribution obligations and evidence for each component.
Withhold unknown items and keep credentials, private state and media out.

## Decision 2 · How should main be protected?

After approval, apply the proposed [GitHub branch protections](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches)
to the exact branch `main`.

- Require a pull request, one approval from an eligible teammate other
  than the author, dismissal of stale approvals and resolved conversations.
  Require an up-to-date branch. This may mean another build and review
  when the base changes. If the reviewer is unavailable, the merge waits.
- Block force pushes and branch deletion. Apply the rule to administrators
  too once the team verifies reviewer coverage and agrees how to recover
  lost access. Do not add an automatic bypass or change anyone's role.
- Require these exact checks from GitHub Actions. Revisit the rule before
  renaming a job or changing its triggers.

| Check name | Workflow | When it runs |
|---|---|---|
| `Non-GUI Checks` | [CI](../../.github/workflows/ci.yml) | PRs targeting main and pushes to main |
| `Windows Native Build and Core Tests` | [CI](../../.github/workflows/ci.yml) | PRs targeting main and pushes to main |
| `Validate PR Title and Commits` | [Commit Lint](../../.github/workflows/commit-lint.yml) | PRs targeting main, with a job condition that skips Dependabot |

**Dependabot needs an explicit policy.** GitHub treats
[a conditionally skipped job as successful](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions).
Requiring the lint check alone would still allow that exception. Keep both
CI jobs and human review for bot PRs. Decide separately whether to keep
the exception or add bot-specific validation.

**Requiring code-owner approval now risks a deadlock.**
[CODEOWNERS](../../.github/CODEOWNERS) lists one account per matching rule,
including the default owner and the override for `main.py`.
[The last matching rule takes precedence](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners).
[Authors cannot approve their own PRs](https://docs.github.com/en/pull-requests/how-tos/review-pull-requests/approving-a-pull-request-with-required-reviews).
Keep owner routing for review requests. Defer mandatory code-owner approval
until [D12](../MASTER_PLAN.md#d12) confirms independent coverage for both
authors, including changes to workflows and CODEOWNERS itself.

## Evidence to record after an approved change

For [R10](../MASTER_PLAN.md#r10), re-read branch protection and
[effective rules](https://docs.github.com/en/rest/repos/rules#get-rules-for-a-branch).
Inspect a real PR from each contributor before merging. Confirm a missing
approval or pending required check blocks the merge, a changed diff needs
fresh approval, and all three expected checks appear on a human PR.
Record the bot outcome separately. No direct push to main is needed.

Record each decision, approver, date, scope, rationale and remaining
exceptions on [#6](https://github.com/Karanultra/Personal_AI_Assistant/issues/6).
Recheck on ownership, packaging, review access or workflow changes.
[Release protection](../MASTER_PLAN.md#p15-t03) and
[publication review](../MASTER_PLAN.md#p15-t04) still require separate evidence.
