# Windows packaging, signing and recovery

**[D06](../MASTER_PLAN.md#d06) proposal for [#123](https://github.com/Karanultra/Personal_AI_Assistant/issues/123) · 30 December 2026 · Awaiting owner review**

Evaluate a **portable folder and signed MSIX** on Windows 11 x64 first.
Build the folder first so the team can isolate missing files before testing
MSIX installation. Keep a conventional per-user installer as a fallback
if the packaged app cannot meet the same requirements. Switching the
installer under [#115](../MASTER_PLAN.md#p15-t02) needs an owner decision.

Propose **manual updates only and zero signing spend for now**. No publisher
has been selected here. This comparison authorizes no build for distribution,
certificate purchase, automatic updater or release.

## Evidence available

- At [`32c80d4`](https://github.com/Karanultra/Personal_AI_Assistant/tree/32c80d4e973a81bb369eb826f1f5d1ac661f072d),
  [Windows CI](../../.github/workflows/ci.yml) builds the x64
  [capture helper](../../native/capture_host/CMakeLists.txt) and runs core
  tests. [That run passed](https://github.com/Karanultra/Personal_AI_Assistant/actions/runs/52739099506).
  The job does not install a bundle or exercise desktop capture.
- [Preview settings](../../runtime/settings.py) expect
  `build/capture/capture_host.exe` relative to the source root.
  [Python IPC](../../runtime/ipc.py) and the [native header](../../native/common/channel.hpp)
  both specify protocol version 1. A packaged build must find its own
  matching helper even when launched from a shortcut outside the source tree.
- [Runtime dependencies](../../requirements.txt) use version ranges. The
  [live trial dependencies](../../scripts/requirements-live.txt) are separate.
  The planned portable specification and MSIX manifest are absent from that
  revision. All three formats still need installation evidence.

## Compatibility comparison

Use the same locked app, runtime, Qt libraries and plugins, native helper
and notices for each candidate. Test from a clean standard-user account
with no build tools or existing app installation.

| Candidate | Reason to try it | What could block it |
|---|---|---|
| Portable x64 folder | A versioned directory makes it easy to inspect contents and keep a previous build alongside it. | Move the extracted folder to a path containing spaces. Check helper lookup and Qt startup. Reject mixed files, dependence on the working directory or writes to the app folder. Removal must leave documents intact. |
| Signed MSIX | Windows gives the app package identity and protects the installed files against modification. [Package storage rules](https://learn.microsoft.com/en-us/windows/msix/desktop/desktop-to-uwp-behind-the-scenes) can change where writes go. | Test picker cancellation, capture, UI Automation, helper communication, vault access and uninstall. Check redirected data and open receipts through upgrade and removal. Block distribution if required state disappears silently. |
| Conventional per-user installer | [Windows Installer](https://learn.microsoft.com/en-us/windows/win32/msi/installation-context) supports user-specific shortcuts and registry entries. This option could preserve the folder layout if MSIX fails. | Verify installation, repair, update and removal under one user without elevation, services, autostart or changes to another account. Review the installer tool's terms and maintenance cost before adopting it. |

## Publisher and cost

For public downloads, require the owner to approve the legal publisher,
its displayed name, who can sign, a renewal plan and a spending ceiling.
Keep personal verification documents and signing credentials out of GitHub.
For MSIX, [match the manifest publisher to the certificate subject](https://learn.microsoft.com/en-us/windows/msix/package/sign-msix-package-guide)
and verify device trust. Never ask ordinary users to install a test root
or bypass a Windows warning.

| Route | Planning cost in USD | Decision needed |
|---|---|---|
| Self-signed test certificate | No certificate purchase | Isolated development only. A clean machine must accept the public candidate without manual trust changes. |
| Azure Artifact Signing Basic | [Microsoft lists $9.99 per month for 5,000 signatures and $0.005 per extra signature](https://azure.microsoft.com/en-us/products/artifact-signing). | Check the actual publisher against [Public Trust eligibility](https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart). Individual eligibility currently requires US or Canadian location. Organization rules differ. Eligibility here is unverified. |
| Certificate authority | [Microsoft estimates $300–500 per year](https://learn.microsoft.com/en-us/windows/msix/package/signing-package-overview) for organization validation. | Obtain a current quote covering identity requirements, key storage, renewal and taxes. No purchase is approved. |

Recheck pricing and eligibility before choosing. If no trusted, affordable
signer is available, hold public distribution. Keep build jobs separate from
protected signing and owner approval under [#116](../MASTER_PLAN.md#p15-t03).
Resolve [licensing](../MASTER_PLAN.md#d05) and [release access](../MASTER_PLAN.md#d12)
before issuing signed artifacts.

## Manual update and recovery

1. **Before publishing**, lock inputs and inventory files under
   [#114](../MASTER_PLAN.md#p15-t01). Exclude keys, user data, captured
   media and developer profiles. Timestamp signatures. Use [Windows signature
   verification](https://learn.microsoft.com/en-us/windows/win32/seccrypto/using-signtool-to-verify-a-file-signature)
   on the final signed artifacts. Bind the publisher, version, architecture,
   file hashes, helper protocol and storage schema to signed release metadata.
   Cover the portable archive and its contents too.
2. **Before installing**, show changes and recovery options. Require an
   explicit user choice. Stop capture and helpers, revoke grants and close
   sessions. Stage separately and verify the signed metadata and downloaded
   files before running them. Reject a changed publisher, invalid or revoked
   signature, unverified integrity, incompatible helper or unapproved downgrade.
   Leave the current version intact on failure.
3. **On upgrade**, preserve a verified recovery build and compatible protected
   state. Keep documents outside install paths. Start in Idle with input and
   sharing disabled. If migration fails, preserve the original data, show the
   exact local error and keep control disabled. Never resume queued work.
4. **On recovery**, verify the approved recovery build again. Restore a
   compatible complete folder or use the installer's tested recovery path.
   [App Installer normally moves to higher versions](https://learn.microsoft.com/en-us/windows/msix/app-installer/update-settings).
   For MSIX, plan a newly signed higher version containing the last safe
   code with compatible data handling. Avoid blanket downgrades. Never
   restore stale approvals or overwrite [unresolved submission records](MEMORY_AND_DELETION.md).
   If safe recovery is unproven, leave the app disabled and preserve the data.

## Evidence required before a release

For [#118](../MASTER_PLAN.md#p15-t05) follow [X8](../MASTER_PLAN.md#x8)
and the [release plan](../planning/OPEN_SOURCE_RELEASE.md). Record each
candidate separately. Require three independent clean runs per claimed
platform. Keep Windows 10 22H2 x64 separate from Windows 11 x64.

- Record package hash, version, OS build, signer verification, time, assistance
  needed and actual nondeveloper feedback. No terminal or developer runtime
  should be required. Record failures and untested steps separately.
- Check first launch, denied microphone and capture access, Stop, offline
  restart, invalid key replacement, optional local mode, failed update,
  recovery and removal. Confirm no unintended sharing, autostart, replay
  or document loss. Offer settings deletion separately.
- Repeat affected live and safety checks on the actual package. Withhold a
  failing variant. [Full release approval](../MASTER_PLAN.md#d13) remains
  separate, including the unresolved [live provider trial](https://github.com/Karanultra/Personal_AI_Assistant/issues/46).

Record the chosen formats, publisher, cost limit, update and recovery policy,
approver, date and rationale on [#123](https://github.com/Karanultra/Personal_AI_Assistant/issues/123).
Revisit the choice when publisher identity, signing terms, supported Windows
builds, helper protocols or storage compatibility change.
