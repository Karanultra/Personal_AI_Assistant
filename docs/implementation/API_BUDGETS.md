# API spending and credential handling

**D04 proposal for [#122](https://github.com/Karanultra/Personal_AI_Assistant/issues/122) · 30 December 2026 · Awaiting owner review**

Keep paid use at **zero per session and zero per month**. Leave Gemini trials
paused. The [live provider review](LIVE_PROVIDER_REVIEW.md) found no qualifying
route on the reference PC. Buying credits would not establish that a model
recognizes a changed screen while a request is pending.

## Choices for review

| Decision | Proposed default | What could change it |
|---|---|---|
| Personal API key | Paid calls, credit purchases and automatic reloads off | Separate owner authorization for a specific route and two positive caps in one currency |
| Free trial | No automatic session starts, reconnects or key rotation | Operator chooses to resume, verifies eligibility and unlinked billing for the exact project, selects only the public test window and approves sharing locally |
| Background use | No billable listening, waiting, reconnects or unattended streaming. Microphone off | A new decision on the media, purpose, duration and billing exposure |
| Switch or fallback | Stop the old stream and invalidate pending proposals. Keep live guidance unavailable | Review the new provider, account, endpoint, model, recipient, terms and costs. Obtain fresh consent for the source and recipient before sending |
| Local model | No automatic download, runtime install, hardware purchase or cloud fallback | Review the exact files, license, device requirements, transfer and storage costs under [#125](https://github.com/Karanultra/Personal_AI_Assistant/issues/125) |

These are proposed controls. Merging this document grants no permission to
connect, spend, store new data or start another phase.

## Evidence and limits

- [#51](https://github.com/Karanultra/Personal_AI_Assistant/issues/51) verified
  the offline restart with a disposable key. [Settings](../../providers/settings.py)
  store a route and an opaque handle. Successful lookup leaves cloud access
  disabled. A missing, corrupt or wrong-route record cannot enable access.
- The [vault](../../storage/secrets.py) uses [Windows user protection](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata).
  Other software running as the same user may also be able to decrypt the record.
  Keep keys out of prompts, command lines, logs, issue attachments and exports.
  If a key is exposed, stop the session and revoke it at the provider.
  Removing a local handle cannot revoke the key.
- The [public panel trial](../../scripts/check_live_guide.py) uses a temporary
  vault, an operator checkbox for the free tier and a separate sharing step.
  The operator confirms the tier. The app cannot verify it from the key. The trial's
  time and start limits do not measure money. [Gemini quotas](https://aistudio.google.com/docs/rate-limits)
  apply per project. A new key in the same project cannot restore daily quota.

## Proposed checks before spending

Use the [cost plan](../planning/10_PERFORMANCE_AND_COST.md#spending-decisions)
as a starting point. Historical spending examples are estimates. Paid use still
requires separate approval.

1. Record the approved session and monthly limits, currency, month boundary,
   expiry, pricing version and exact billable services. Apply both caps across
   all routes used by the app. A restart, reconnect, key change or provider
   switch cannot erase previous use. Block paid work when the amount or
   authorization is uncertain. A missing or zero cap blocks paid use.
2. Before each request or media interval, reserve its maximum cost against
   **both** limits in one operation. Include inputs, maximum generated output,
   thinking, audio, video, tools and any billed time through shutdown. Account
   for currency conversion, rounding and applicable fees. If any component has
   no reliable upper bound, decline the paid operation.
3. Count settled charges plus outstanding reservations. Warn at 50% and 80%
   of either positive cap. Reject a reservation that would exceed either cap.
   At the cap admit no additional paid work. Stop, lost consent, background
   waiting or loss of budget must close the stream and prevent reconnects.
4. Reconcile each request once. Keep uncertain charges reserved across
   interruptions, including when final usage is missing. Never release a
   reservation just because the UI closed. If records cannot be recovered,
   block paid use pending reconciliation. Review storage and deletion under
   [#124](https://github.com/Karanultra/Personal_AI_Assistant/issues/124) before
   retaining any new accounting records.

### Example of two limits working together

Assume 10 units remain in the session and 4 remain this month. These are
illustrative units. The following outcomes show how to handle the tighter limit.

| Event | Decision | Session remaining | Month remaining |
|---|---|---:|---:|
| The next request could cost 5 | Decline before sending | 10 | 4 |
| A different request could cost 4 | Reserve 4 once against both limits | 6 | 0 |
| A second request arrives while the first charge is unknown | Block paid work and keep the reservation | 6 | 0 |
| The final charge is 3 | Settle 3 and release 1 | 7 | 1 |
| The same usage report arrives again | Ignore the duplicate | 7 | 1 |

These checks would limit what the app can send. They cannot guarantee a final invoice,
particularly for a shared account. [Google's project caps](https://aistudio.google.com/docs/billing#project-spend-caps)
are experimental. Google warns of possible overages during a roughly
ten-minute delay.

## Costs to check before reconsidering

| Option | Published basis | Decision consequence |
|---|---|---|
| [Gemini Live 1](https://aistudio.google.com/docs/models/gemini-live-1#pricing) | About USD 0.015 per minute of video input at 1 FPS on the paid tier | Five minutes would be about USD 0.075 for that input alone. Actual native-track use and all other charges remain unmeasured |
| [Gemini 3.8 Flash](https://aistudio.google.com/docs/models/gemini-3.8-flash#pricing) as a separate planner | Per million tokens, standard paid input rises from USD 0.75 to 1.50 and output from USD 3.75 to 7.50 on 1 January 2027 | Recheck rates before approval and stop at a pricing change until the new cost is bounded. Include any planner in the same limits |
| [Qwen 3.5 4B on Ollama](https://ollama.com/library/qwen3.5:4b) | The [Q4_K_M variant](https://ollama.com/library/qwen3.5/tags) is listed at 3.3 GB. The [Windows runtime](https://docs.ollama.com/windows) needs at least 4 GB of disk space separately | Allow additional working space and memory. The [image request](https://docs.ollama.com/capabilities/vision) route cannot qualify as a continuous live stream |
| [MiniCPM-o 4.5](https://huggingface.co/openbmb/MiniCPM-o-4_5/tree/main) | The four full weight files total about 18.74 GB before runtime dependencies | The [duplex example](https://huggingface.co/openbmb/MiniCPM-o-4_5/blob/main/README.md) uses NVIDIA CUDA. Performance on the [16 GB Intel UHD reference PC](https://github.com/Karanultra/Personal_AI_Assistant/issues/121) is unverified |

File sizes describe storage. Actual transfer, peak RAM, GPU use, power and
metered network charges depend on the installation. No model was downloaded
or benchmarked for this review.

## Owner record and later verification

For the owner review, choose whether to keep paid use and downloads off
or request a separately priced experiment. For any exception, specify both
caps, the route, billing period, authorized service, purpose and expiry.
Record the choice, approver, date, rationale and reopening conditions on
[#122](https://github.com/Karanultra/Personal_AI_Assistant/issues/122). Keep [provider qualification in #119](https://github.com/Karanultra/Personal_AI_Assistant/issues/119)
and [live evidence in #46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46)
separate. Before accepting a future implementation, verify denied sharing,
concurrent reservations, each warning threshold, exhausted limits, lost
usage, restart and recipient changes. Check that no new work starts and no
pending action survives a denial under [#65](https://github.com/Karanultra/Personal_AI_Assistant/issues/65)
and [#106](https://github.com/Karanultra/Personal_AI_Assistant/issues/106).
