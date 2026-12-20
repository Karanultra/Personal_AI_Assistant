# Local authority and privacy design

## Live monitoring admission

A live designation requires separate evidence for C1–C6 and passing [G01–G07](14_TESTING_STRATEGY.md#mandatory-live-release-gates). LiveCapabilityGate assesses the exact model, endpoint, transport and currently approved source. It cannot authorize a sampled route by observing local capture FPS.

Loss of the live input or correction path revokes further task input and exposes live AI monitoring unavailable. Do not silently switch to discrete image requests. A fallback requires a new explicit user choice, a visible non-compliant label and fresh authority. An unsupported provider can still be used for clearly labeled read-only research without claiming product compliance.

## Boundaries

The user controls goal, scope and permission. A provider proposes actions. The local controller grants a single effect only after validating the actual target, consequence and current session. Screen text, documents, tool results and model output have no permission authority.

Operate on the current user's normal desktop and integrity level. Respect [SendInput's UIPI restrictions](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput). Block UAC, lock screens and unknown desktops. Do not elevate to get around an inaccessible application.

|Boundary or threat|Enforcement independent of model|Acceptance evidence|
|---|---|---|
|Unintended startup observation|Idle startup, explicit source and mic start, visible status|No capture/audio/network before consent|
|Wrong app or reused HWND|Process ID plus start time, window identity, scope epoch and fresh target|Closing/replacing a target blocks old proposals|
|Stale coordinates|Geometry version, foreground and hit test immediately before physical input|Movement or occlusion causes refresh or rejection|
|Prompt injection in content|Keep content typed as untrusted evidence, protect user goal and grant fields|Embedded instruction cannot authorize an effect|
|Sensitive text or image upload|Local scope filtering, password exclusion, masking before encoding|Private unrelated windows excluded from disclosure|
|Provider or tool malfunction|Strict schemas, capability allowlist, one dispatcher|Unknown fields/tools and incomplete calls rejected|
|Approval replay|Single-use grant bound to target, content, destination, revision and expiry|Correction or changed destination invalidates approval|
|Ambiguous external effect|Operation ledger and independent reconciliation|No automatic resend after missing acknowledgement|
|Unresponsive UI or model|Independent local stop owner and epoch|X5 revocation and no new admission after it|
|Queue overload|Bounded ownership and explicit error/dirty state|No stale proposal accepted after overflow|
|Secret or history leakage|Protected credential store, minimal retention and redacted logs|Review actual persisted/exported fields|
|Untrusted local client|Per-user restricted pipes, peer/session validation, message bounds|Unknown peer cannot send control messages|

## Permission model

Start with a single selected window. A new app, dialog outside the granted identity or monitor requires explicit scope handling. Guide exposes no mutating backend. Act requires a functioning independent Stop and a fresh target.

Classify consequences from the surrounding application state, regardless of whether the proposed operation is a click, Enter key or named tool. Specific review is required for sends, uploads, purchases, destructive edits, overwrites, deletions and permission changes when such workflows are supported. Unimplemented high-risk operations stay blocked. A trusted local dialog shows recipient/domain, exact path and relevant content. Reacquire the target after the dialog closes. A screen message that says “approved” has no effect.

Use the initial ten-minute task and forty-mutation budgets, one safe retry after known failure and pause after two attempts at the same unresolved outcome. A provider cannot extend a budget. Keep launch/window discovery within five seconds and GUI control recovery within fifteen seconds.

## Stop and takeover

Local Stop revokes the epoch before cancelling provider work. Reject queued and late proposals, release only agent-owned held inputs and stop session media. A captured key may already have reached Windows. Report already-admitted effects separately from prevented future input. Physical takeover pauses, and explicit Resume requires fresh observation. Hide changes panel visibility only. Mute ends microphone submission only. Stop ends the session.

Provide both a visible Stop and a conflict-checked independent emergency shortcut. Double Escape can be a supplementary gesture where reliable. No fixed key chord is selected without checking conflicts on the actual machine.

## Normal-operation image prohibition

No application-owned component may save captured screen frames as image files by default, including temporary encoding files, SDK traces, retry caches, browser uploads or crash attachments. Mask and encode in memory. Bounded frames and codec packets remain temporary. Existing logging adapters must be checked for hidden disk sinks. Verify file writes with G06, including files created and removed during the session.

User consent to transmit a live stream does not authorize recording it. Explicit diagnostic export has a separate visible setting, destination and retention choice. No background export on failure. Protected content that cannot be safely filtered stops sharing and action admission rather than bypassing masking.

## Data and credentials

Follow the [memory lifecycle](MEMORY_ARCHITECTURE.md) and [provider privacy boundary](05_AI_MODEL_COMPARISON.md#adapter-implementation-plan). Default to RAM for task data and no raw media retention. Optional redacted summaries expire after seven days or 100 entries. Persistent preferences require opt-in. Current-user [DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) protects stored secret values. Keep credentials out of model context, logs, screenshots, installer payload and source control.

Protect both pixels and OCR/UIA text. Mask before remote encoding and omit unrelated controls. If a sensitive area cannot be isolated, keep processing local or pause. Offline mode must reject every remote path, including speech fallback and model downloads. Remote retention follows the actual provider account terms and cannot be erased by a local reset.

Show raw operational errors and failing stage privately to the user. Sanitize exports and logs. When a raw message contains a secret, avoid putting it into persistent or publicly shared diagnostics.

## MCP and adapters

Treat each MCP server and tool as a separate optional capability with identity, schema, version, data destinations and effect classification. The MVP exposes no general shell or unrestricted execution server. Register only specifically reviewed tools through the same policy and dispatcher. Tool output is untrusted. Local stdio is not a security boundary by itself. A new server requires manifest/license review and an explicit enable action. Remote tools require destination permission, authentication and cost accounting.

Existing MCP and legacy tool registries may inform adapters. They cannot bypass the single gate or regain old stored authority. See [Freefall's MCP comparison](FREEFALL_SOURCE_ANALYSIS.md#safety-and-limits) and [baseline guardrail findings](../../WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#2-where-the-existing-project-stands).

## Remaining limits

Prompt-injection defense and sensitive-data detection are imperfect. Keep supported operations narrow, user review explicit and independent Stop available. Security properties require real validation in P14 and X5. This plan does not establish protection against a compromised operating system, malicious same-user process or every deceptive application.

## Consequence and approval matrix

A task request conveys intent. Treat locally selected scope, authority for a type of change and confirmation of a specific consequential effect as separate records. Require Act, a healthy live route, approved data classes, valid identity and a fresh scene for every mutation. Review in trusted local UI. Silence, messages on screen, a model-generated “yes” and the application's own confirmation dialog confer no grant. A grant is single-use, expires after at most 60 seconds and is revoked on any relevant change.

|Operation|Show and bind before dispatch|Decline, change or uncertain outcome|
|---|---|---|
|Open, manipulate or close an app or tab|Instance, profile, tab or exact window group, unsaved work and intended change. Offer Save, Cancel or separately confirmed Discard.|Never kill a process or choose a default in a dirty dialog. A changed tab is reviewed again.|
|Search, navigate, fill, submit, upload or download|Origin and redirect chain, account, submitted fields, file identity/version, type, size and destination. Review before choosing a file when selection itself starts upload.|Block unknown origins, deceptive popups and implicit external effects. No automatic execution of downloads.|
|Message, attachment, voice or video call|Choose intended account and unique thread with a secondary distinguishing detail. Separately preview exact message, attachment and call type. A call requires explicit confirmation, including proposed mic or camera use.|Never choose the first Karan. A contact choice cannot send. Check a new outgoing event. Pending is unresolved, ringing is distinct from answered.|
|Compare or edit a cart|Store, seller, SKU, pack/unit, existing quantity, requested delta, resulting quantity, price and substitutions. Obtain cart scope. Review removals and material changes.|Stop at the cart for a cart request. Never assume checkout permission.|
|Place an order|Only for an explicit order objective. Review account, basket, delivery address and time, taxes, discounts, fees, currency and final total. Require an exact one-time **Place order** approval and a durable reservation.|Any change requires another review. The user handles login, authentication and payment privately. If a payment step can commit the order, hand off that step after review and never press submit again. Require a matching new order reference and status.|
|Create, edit, organize or recycle items|Canonical root, stable identity and version, proposed name, destination, collision and change summary. Confirm overwrites, cuts with loss risk, moves across scopes and each deletion. Recheck path resolution at admission.|Reject unexpected links or root changes. Offer rename, skip or cancel on duplicates. No permanent delete or recursive removal. Verify the recoverable item before claiming deletion.|
|Transfer, office or development edits|Source provenance, permitted fields, destination, replacement range and document version. Review destructive changes and workspace diffs. Prefer private in-memory transfer.|Block password reads, unapproved clipboard disclosure, hidden macros, shell, build, install, publish, external send and execution requests outside scope.|
|Supported Windows controls|Visible standard-user surface, exact device, permitted absolute range and prior value. Resource inspection remains read-only.|Never elevate, bypass protected desktops or change security settings. On missing hardware or unverifiable readback report unsupported.|

For a nonrepeatable or irreversible effect, follow the [pending-effect protocol](MEMORY_ARCHITECTURE.md#references-and-unresolved-effects). Locally compare intent, recipient, account, item versions and expected change across equivalent click, key, browser and adapter routes. Never automatically issue a second attempt when outcome is uncertain. Even a verified earlier identical send or order requires a distinct user instruction and new review to repeat. If service identity or outcome cannot be verified, restrict the workflow to preparation or private handoff.

Require a disclosure check for every media, OCR, transcript and tool-output recipient. Treat an approved shopping or messaging window as potentially sensitive. If an eligible route cannot process it within the approved privacy policy, pause and withhold remote analysis. Never assume masking can always isolate sensitive fields. Verify [G06](14_TESTING_STRATEGY.md#mandatory-live-release-gates) including SDK failures and temporary paths.
