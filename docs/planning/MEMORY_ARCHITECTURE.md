# Memory and evidence lifecycle

## Live context provenance

Keep separate records for newest local observation, latest media submission, actual provider acknowledgements and observable model updates. Preserve stream epoch and correction revision in the RAM task ledger. A context summary cannot claim the model saw an unsent frame or understood an acknowledged instruction. Clear older stream assumptions after reconnect. Store metadata only by default, with no frame files, encoded-media spools or SDK image traces. [G06](14_TESTING_STRATEGY.md#mandatory-live-release-gates) checks the real process family for normal-operation writes.

## Storage boundaries

Proposed defaults minimize retained private data. They apply to our agent and cannot promise identical provider-side retention.

|Store|Contents and owner|Limit, lifetime and deletion|
|---|---|---|
|Working view|Capture helper and perception worker own current visual slots, UIA target descriptors and focus.|Three frame slots, one UI tree. Replace on change. Scrub on source loss, Stop and exit. No media database.|
|Short-term conversation|Coordinator keeps goal, corrections, open questions and last eight relevant user/assistant turns.|RAM only, within current task. Drop raw speech after processing. Redact text before any transmission.|
|Task memory|Current checklist, latest revision, failures, application identities and verified facts keyed by task and operation.|Up to 40 active mutation records under initial budget. Keep evidence references, not screenshots. No automatic restart after a crash.|
|Cross-app handoff|A bounded textual fact and its origin, intended recipient and scope.|Single use. Clear on denial, cancellation, destination change or successful transfer. Avoid global clipboard.|
|Optional persistent preferences|Storage worker holds accessibility choices, preferred locale, approved provider profile metadata and shortcuts.|Explicit opt-in, encrypted per-user values until reset. Neither permission grants nor app authority persist.|
|Optional task summaries|Redacted outcome, timestamp, duration, counts and error category.|Off by default. Seven days or 100 entries, whichever comes first. Expire on write and startup. Delete on reset.|
|Secrets|Dedicated current-user vault with provider key references.|Separate revoke/delete control. Never embed in messages, database journals or exports. No key recovery from task history.|

## Context compression

For an initial 8,192-token **working** budget, reserve 1,024 for fixed rules and schemas, 1,024 for current goal and constraints, 2,048 for current controls and image equivalents, 1,024 for verified facts and sources, 1,024 for recent corrections, 1,024 for output and 1,024 spare. Recalculate from the provider's actual tokenizer and image accounting. A smaller model receives a smaller view, with the rules preserved. A larger context is no reason to disclose more data.

At 75% of budget compact older events into facts with source ID, verification time, reliability and superseded status. Keep still-relevant citations, refusals, unresolved effects and the last user correction verbatim where privacy permits. Never summarize untrusted text into an instruction. Replace full trees with scoped deltas, omit unchanged images from optional summaries without thinning the continuous video path, and ask for clarification if the mandatory context cannot fit. A summary cannot verify an operation.

## Lifecycle and recovery

Use a single SQLite writer with bounded transactions. Protect sensitive values before writing through current-user [DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata), including considerations for WAL, backups and crash reports. Never load old assistant.db skills as executable actions. A preference change invalidates the relevant derived context. On reset revoke active grants, cancel queued persistence, clear live state, remove selected retained items and associated lookup data and close any provider context. Report deletion failures. Local deletion cannot guarantee erasure of remote provider logs or old backups. Memory inspection, export preview and deletion controls must be reachable when offline.

## References and unresolved effects

**Follow-up identity.** Keep one bounded group of at most 40 opaque references for the most recent explicitly related operation in the same visible session. Expire after ten minutes, unrelated activity, reset, profile change, Stop or loss of identity continuity. A group contains task and operation IDs, user and browser context, creation sequence, generation and last verified state. A tab title, URL, index, count or screenshot alone cannot identify a member. Store no page contents with this record. Before using “the tabs you just opened”, intersect with fresh, authenticated live identities. Ask on ambiguity or changed content. No inherited approval.

**Short-lived comparisons.** Keep baseline quantities and units, source citations, approved document versions, destination ranges and necessary distinguishing contact data only in task RAM. Do not include clipboard text, payment data, addresses, full messages or secrets in persistent summaries. Clear transfer buffers on use or interruption. An optional OS clipboard grant explains possible exposure outside this app and requires a sequence check before paste or restoration.

**Nonrepeatable effects.** Offer a separate, explicitly explained storage choice for protected unresolved operations. With this off, the agent may prepare a draft or cart and hand off commitment. It must not issue an external commitment requiring restart reconciliation. This minimal record is separate from opt-in history. Store a random operation ID, action class, protected scoped comparison token, state and creation time. Keep the comparison key in the per-user vault. Retain no plaintext recipient, message, address, card, screenshot, credential or replayable ticket.

1. After exact review and before admission durably reserve the normalized effect, including account, destination, content version and amount where relevant. Use atomic uniqueness in the single writer. Unavailable storage, failed write or an existing unresolved equivalent blocks commitment across every route.
2. Recheck the epoch and terms after storage completes. Distinguish proven non-admission from possible delivery. A crash between reservation and result is uncertain. Never replay on reconnect, correction, restart or provider change.
3. Reconcile from fresh authorized sent history, order history or destination evidence. Only independent evidence can close the effect as verified. Retain a task-local duplicate guard after resolution. A new intended repeat requires explicit user intent and fresh approval.
4. Keep at most 40 unresolved markers. Never evict unresolved entries to admit more work. Offer inspection, reconciliation and deletion. Delete resolved persistent markers promptly. At the limit, on corruption, or after reset, disable unattended commitments and require a user-led history check before re-enabling. Do not equate erased history with nondelivery.

These safeguards limit accidental repeats. They cannot ensure exactly-once delivery by an external service. Where no reliable history or unique result exists, leave the final action with the user.
