# Open-source release strategy

## License and ownership

Propose Apache-2.0 for newly authored code owned by the project contributors. This is a planning recommendation, not a license applied in this session. Confirm ownership and existing repository obligations before adding LICENSE. The [Apache license](https://www.apache.org/licenses/LICENSE-2.0) permits reuse under its conditions, including license/notice preservation and identification of modified files. It does not grant another project's trademarks.

Create THIRD_PARTY_NOTICES with dependency version, source URL, license, modifications and redistribution obligations. Audit transitive native libraries, model weights, browser distributions, fonts, icons and audio voices separately. A free client license cannot make hosted inference free.

PySide6 distribution requires reviewing the chosen [Qt modules and licenses](https://doc.qt.io/qtforpython-6/licenses.html). Under an applicable LGPL route, plan required notices, source availability obligations and the user's ability to replace/relink the covered libraries. Review [Qt's distribution guidance](https://www.qt.io/development/open-source-lgpl-obligations) against the exact bundle. Avoid assuming a single-file packager automatically satisfies those obligations. PyQt, FFmpeg build options, Piper and older UI detector dependencies can change the licensing decision.

Maintain original branding and assets. Independently implement unpublished OpenAI components. Public facts and documented APIs can inform the design, while copying proprietary assets or claiming an official relationship is excluded.

## Repository organization

Use the [authored file map](11_PROJECT_BLUEPRINT.md#layout). Keep runtime, native helpers, providers, perception, audio, UI and storage boundaries visible. Place planning in docs/planning, user guidance in future docs/user, contributor design notes in docs/development and release evidence in docs/releases. Exclude private settings, databases, captured media, keys, browser profiles, downloaded models and build output.

Future CONTRIBUTING explains small scoped changes, local style, real-error reporting, schema/version compatibility, manual GUI evidence and review expectations. SECURITY provides private vulnerability reporting. Issue templates collect OS/build/provider and redacted reproduction steps. Pull requests identify behavior, affected authority boundaries and actual evidence. No contributor needs to upload private screenshots.

## CI and CD

These workflows are proposed, uncreated and unexecuted. Current [AGENTS.md](../../AGENTS.md) still prohibits autonomous desktop testing. CI may automate non-GUI checks once the user starts implementation and approves the workflow configuration. Real desktop acceptance stays user-run.

|Future stage|Trigger and permission|Checks and artifact|Gate|
|---|---|---|---|
|Pull-request checks|Untrusted PR, read-only token, no secrets|Formatting, static typing, schema parsing, meaningful pure-function checks, import/dependency inventory|No GUI startup, paid API, model download or production credential|
|Windows build|Pinned Windows x64 image and dependencies|Build native helpers and portable bundle, protocol compatibility, SBOM and notices|All required source modules present, private data absent|
|Dependency review|Lockfile change or scheduled maintainer review|Known advisory review and license changes|Resolve release-blocking findings and preserve audit|
|Manual acceptance|User on a permitted real Windows machine|X1–X7, G01–G07 and supported app scenarios, followed by packaged X8 with redacted result record|All required gates met, unsupported combinations labeled|
|Release preparation|Versioned protected tag after review|Same source inputs, version manifest, checksums and changelog|No unresolved unsafe dispatch or false completion|
|Signing and publishing|Protected environment with maintainer approval|Signed installer and update manifest, portable archive and provenance|Signing credentials inaccessible to untrusted PRs|

Follow [GitHub's secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use). Pin third-party actions to reviewed full commits, minimize token permissions, separate untrusted builds from signing and avoid executing fork code with release secrets. Cache dependencies without persisting keys or user data. Record compiler, Windows SDK, Python minor, package hashes and helper protocol versions.

## Packaging and installation

Start with a per-user portable directory for Windows 11 x64. Bundle matched native helpers and dynamic libraries, a pinned interpreter/runtime as selected by the packager, dependency notices and a readable support matrix. Evaluate a directory-based Python bundler after dependency inventory. Avoid requiring an elevated background service.

After reproducibility and live gates, evaluate a signed [MSIX](https://learn.microsoft.com/en-us/windows/msix/overview) or conventional per-user installer against capture, UIA and helper-launch requirements. The choice depends on a real packaging compatibility trial, not familiarity alone. Check installer product terms separately. Document microphone denial, capture denial, missing model/runtime, offline startup and removal. Keep user documents outside install paths. Uninstall offers an explicit separate choice for settings deletion.

Windows 10 22H2 x64 is a separate compatibility track. Standard Home/Pro support ended on the [published lifecycle date](https://learn.microsoft.com/en-us/lifecycle/products/windows-10-home-and-pro). Record servicing status and untested editions. ARM64, elevated apps, remote sessions and unusual graphics stacks remain unsupported until validated.

## Versions and updates

Use semantic application versions plus an independently versioned IPC and storage schema. Pin provider/model capability manifests and record their verification date. A change in API behavior must not silently widen allowed actions.

Updates occur only after revoking action authority and closing the active session. Download to a project-owned staging location, validate an established signed manifest, publisher identity and artifact integrity using standard Windows/library mechanisms, then install. Keep a known-good package for rollback. Refuse incompatible helper versions and unexpected publisher changes. No custom cryptographic design is proposed.

A rollback returns to Idle and rechecks storage compatibility. It must never re-enable the legacy automatic executor. Failed migration preserves user data and reports the exact failure. Never overwrite user documents as part of an update.

## Mandatory live release admission

Require user-run G01–G07 for each advertised live configuration, plus documented provider capability and account access. A successful build, local capture or sampled task result cannot qualify live AI monitoring. No screenshot image files or frame spools may be written in normal operation. Unsupported modes must say live AI monitoring unavailable, and switching to them requires explicit user choice. The current product release is blocked pending this evidence.

## End-user documentation and release evidence

Document installation, source/mic selection, Guide and Act, provider keys, cost caps, local-only mode, Stop/takeover, supported apps, troubleshooting, privacy/retention, model downloads and uninstall. Provide a capability matrix by Windows build, app, provider and input mode.

Release notes distinguish designed, implemented and user-verified capabilities. Publish experiment conditions and failures alongside success rates. Keep hosted services optional. Use the [workflow matrix](14_TESTING_STRATEGY.md#workflow-acceptance-matrix) for groups A–G. Limit each claim to a specific combination that passed. A narrow preview cannot be presented as the complete product.

## Public GitHub distribution and ordinary-user setup

P15 proposes a versioned GitHub repository and GitHub Releases. Publish only after ownership, license, notices, dependency review, user evidence and explicit release authorization. No release has been produced. Replace historical completion and setup claims in the release-facing README with actual support status, known limitations, privacy defaults and a direct link to reviewed packages.

|User journey|Future release requirement|
|---|---|
|Download and install|Provide a clearly labeled x64 installer after compatibility review, a portable alternative, supported Windows builds, publisher verification steps and rollback instructions. Bundle matched runtimes and helpers. No Git, Python setup, terminal or manual configuration edits for the standard path.|
|First launch|Start idle. Explain Guide and Act. Choose an eligible provider and paste a personal key into the protected local vault, or deliberately configure a supported optional local runtime. Explain model licensing, download size, cost caps, live eligibility and offline limits. Never bundle a developer key.|
|Permissions and use|Select one window, preview permitted disclosure, configure mic and cloud independently, register Stop and try a read-only guide. Explain unavailable live mode, blocked tasks, changing the instruction, private takeover, deleting stored data and key revocation.|
|Maintenance|Offer a manual update from a verified release with change notes, compatibility checks and a rollback package. Automatic updates remain optional pending signed metadata and recovery evidence. Start every updated version idle.|
|Contributing|Document module ownership, reproducible build steps, schemas and compatibility, extension review, provider qualification, tool permissions, disclosure, revocation, responsible reporting and user-run evidence templates. Accept no new provider or MCP integration with independent input authority.|

Release evidence must include [X8](14_TESTING_STRATEGY.md#additional-feasibility-experiments) for each advertised platform, capability records for each provider, representative supported and withheld tasks, pending known issues and results for the actual artifact. Windows 10 and 11 are separate targets. An unsupported edition must be labeled. A failed gate keeps the affected feature unavailable. A failed mandatory live or safety gate blocks the requested live product.
