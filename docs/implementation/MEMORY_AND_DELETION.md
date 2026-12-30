# What the assistant should remember and forget

**[D07](../MASTER_PLAN.md#d07) proposal for [#124](https://github.com/Karanultra/Personal_AI_Assistant/issues/124) · 30 December 2026 · Awaiting owner review**

Start with **three independent choices, all off**. Someone who wants larger
text should be able to keep that preference without saving a task history.
Someone who clears their history should still be protected against a duplicate
order after a crash. Merging this proposal grants no storage or action permission.

## Choices for the owner

| Opt-in | What enabling it would keep locally | What leaving it off means |
|---|---|---|
| Remember preferences | Encrypted accessibility, locale, shortcut and approved profile choices until changed or reset | Choose again in the next session |
| Keep task summaries | Encrypted outcome, timestamp, duration, counts and error category for up to seven days and at most 100 entries | No persistent task history |
| Protect against repeat submissions | Up to 40 protected receipts for actions with an uncertain outcome, until resolved or deliberately removed | The assistant can help prepare a draft or cart. The user makes the final submission whenever recovery would require a receipt |

Offer each choice before its first write. Explain the fields, lifetime and
consequences of declining. Never restore permission to capture, share, spend
or act from a saved profile. Keeping more records exposes more information
on the device. The third choice reduces accidental retries across restarts
but cannot guarantee exactly-once delivery.

## What exists today

The [preview settings](../../runtime/settings.py) define timing and helper
configuration. [Provider settings](../../providers/settings.py) encode a route
and an opaque credential handle. Looking up the handle leaves cloud use
disabled. The [vault](../../storage/secrets.py) protects credentials for the
current Windows user. The [offline restart check](https://github.com/Karanultra/Personal_AI_Assistant/issues/51)
covered a disposable credential. It did not exercise history, deletion,
export or recovery of external actions.

The following rules extend the [memory plan](../planning/MEMORY_ARCHITECTURE.md).
They are proposals for future implementation and verification.

## During a task

- Keep up to three capture slots and one current control tree in memory.
  Replace superseded observations and clear them on source loss, Stop or
  exit. Never record the screen during normal operation or spool media to disk.
  Discard raw speech after processing.
- Keep the goal, corrections, open questions, last eight relevant turns and
  up to 40 active action records in task memory. Keep evidence references
  with their source, revision and verification time. A local observation,
  a submission and a model response are distinct events. On correction,
  invalidate obsolete targets, grants and pending work. Recheck facts that
  still apply. On reconnect, discard assumptions about the old stream.
- Keep at most one group of 40 opaque follow-up references in the same
  visible session. Expire it after ten minutes or sooner on unrelated work,
  identity loss, profile change, Stop or reset. Recheck identity before use.
  Clear single-use transfers on use, refusal, cancellation or recipient change.
  End the task on Stop or exit. Never resume actions from a summary or a
  legacy database.

## If a submission might have succeeded

Suppose the app closes after sending an order but before receiving confirmation.
On reopening, show **Outcome unknown** and offer a user-led order history check.
A missing confirmation alone cannot justify a second order.

1. After exact review, reserve the effect durably before allowing submission.
   Store only a random operation ID, action class, protected comparison token,
   state and creation time. Compare the normalized account, destination,
   content version and amount as applicable in memory. Keep the comparison
   key separately in the user vault. Exclude raw values and replayable requests.
2. Use one writer and enforce uniqueness atomically across routes. Recheck
   the session, approval and exact terms after the write. A matching open
   receipt, failed write, missing key or unreliable store blocks submission.
   At 40 open receipts block new submissions. Never expire or evict a receipt
   to make room.
3. Release a reservation promptly if the action provably never started.
   Otherwise retain it through interruption, restart and provider changes.
   Resolve only from fresh, authorized, independent evidence such as sent
   history or an order record. If the evidence is inconclusive, keep the
   block. If reliable history is unavailable, leave submission to the user.
4. Delete resolved receipts promptly. Keep a duplicate check for the current
   task. Any intended repeat requires a new request and fresh approval.
   Never automatically retry. Unsettled charges remain a separate
   [budget question](API_BUDGETS.md). Clearing memory must never restore
   spending capacity while a charge is uncertain.

## Inspect, export and reset offline

| Control | Proposed behavior |
|---|---|
| Inspect | Show retained categories, counts, age and expiry offline. For an open receipt show action class, time and state. Offer reconciliation separately before accessing any external history. |
| Export | Preview selected preferences and redacted summaries only. Show the destination and explain that the readable copy will outlive a reset. Write only after confirmation. Cancelling creates no file. Exclude receipts, identifiers, credentials and private content. |
| Turn off or clear a category | Turning off prevents new entries. Existing summaries still expire and open receipts still block duplicates. Offer deletion separately and show what remains. Clear history removes summaries and their indexes. Reset preferences restores defaults. Neither clears open receipts. |
| Reset memory | Revoke active grants, close provider context and invalidate queued writes before clearing task state, preferences, summaries and derived lookups. Return the choices to off. List protected receipts and keys retained for reconciliation separately. |
| Remove protected records | Explain duplicate risk and offer reconciliation first. Require separate confirmation for irreversible removal. Never silently discard a key needed for other receipts. After reset, loss, corruption, capacity exhaustion or removal, keep automatic submission blocked across restarts pending a user-led history check and fresh setup. |
| Remove a credential | Remove its local handle and vault entry separately. Explain how to revoke the key at its provider. Local removal alone cannot revoke it there. |

Enforce both summary limits on startup, on write and before every read or
export. Drop entries aged seven days or more, then keep the newest 100.
Never include private titles, page
text, transcripts, clipboard contents, addresses, messages, payment data or
secrets in summaries. Preserve user documents, including assistant-created
documents and exported copies. Report partial deletion by category, keep
failed items inaccessible and offer retry. Confirm the result after reopening.
Local reset cannot guarantee erasure from old backups, OS storage or remote logs.

## Storage and evidence required before adoption

Use a single SQLite writer with bounded transactions and a reset generation
that rejects late writes. Protect sensitive fields before they reach SQLite.
[SQLite journals and temporary files](https://www.sqlite.org/tempfiles.html)
and the [write-ahead log](https://www.sqlite.org/wal.html) can contain database
content. Keep plaintext out of indexes, logs, backups and crash reports.
Use current-user [Windows DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).
Software running as the same user may also decrypt protected data.
If protection fails, block the write and explain which feature is unavailable.

| Future user-run check | Required observation |
|---|---|
| [Bound context](../MASTER_PLAN.md#p12-t01) | Check each choice separately, the 101st summary and the seven-day boundary. Cancel export, then inspect a confirmed copy. Reset during a queued write and reopen. No obsolete action or preference returns. Documents and exports survive. |
| [Changing goals](../MASTER_PLAN.md#p12-t02) | Narrow the criteria and change the destination. Only compatible verified facts remain. No old grant, transfer or queued operation reaches the former target. |
| [Interrupted action](../MASTER_PLAN.md#p05-t05) | Interrupt an approved harmless test, clear history and restart. Check a duplicate through another route, a full store, a lost key and explicit deletion. No replay or automatic release of uncertainty. |
| [Capture privacy](../MASTER_PLAN.md#g06) | Trace the app and helper processes through the full gate with diagnostic export disabled. Check temporary and deleted files too. No screen files or media spools. |

Record the owner's choices, rationale, approver, date and exceptions on
[#124](https://github.com/Karanultra/Personal_AI_Assistant/issues/124).
Reopen review before expanding fields, retention, export scope, account
sharing or recovery authority. The checks above remain pending.
