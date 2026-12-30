# D01 live video provider review

Reviewed 30 December 2026 against [main at 592ea6c](https://github.com/Karanultra/Personal_AI_Assistant/tree/592ea6c68490b94f7f20ca28acec29cc9b5ee583).
This is a proposal for [#119](https://github.com/Karanultra/Personal_AI_Assistant/issues/119).

**Recommendation.** Pause repeated Gemini trials. Keep the existing local
preview available and live monitoring unavailable. No reviewed alternative
has demonstrated this task on the reference PC within the current no-spend,
microphone-off scope. Keep [#46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46)
and [#122](https://github.com/Karanultra/Personal_AI_Assistant/issues/122) open.
No account, key, billing, model, or permission change follows from this review.

## What the Windows runs establish

The task is to identify a new pair of words from the approved video while
the original request is still pending. Each row is one operator run.

| Revision and operator evidence | Observation | Implication |
|---|---|---|
| [#221, proactive video off](https://github.com/Karanultra/Personal_AI_Assistant/issues/46#issuecomment-8211725828) | 28 changes completed. Answers 2 through 28 matched the preceding pair. `BLOCKED: Five-minute trial limit reached` | A reply can refer to an old view even when local delivery continues. |
| [#222, proactive video on](https://github.com/Karanultra/Personal_AI_Assistant/issues/46#issuecomment-8211954420) | Two completed changes, no current match. `BLOCKED: Unrequested timer between requests` | A call occurred outside a numbered request. The log does not identify its origin. |
| [#223, paired setup](https://github.com/Karanultra/Personal_AI_Assistant/issues/46#issuecomment-8212252476) | 21 completed changes, two correct, 16 classified as unknown and three missing. `BLOCKED: Unexpected two-word report` before the next timer | The run had already missed the recognition target before the terminal error. Discarded replies cannot be rescored. |

On #223 all 21 changes reached the local video track during the timer.
The local minimum was 25.9 FPS, paint p95 was 44.9 ms and the largest
gap was 176.9 ms. Correct update p95 was 5,474.7 ms across just two
matches. The session provided no per-frame confirmation of model use.
Neither server overload nor a key problem can be diagnosed from those
measurements. A previous rate limit is a separate issue.

[PR #224](https://github.com/Karanultra/Personal_AI_Assistant/pull/224)
offers the reporting function only after a validated timer call.
Its [build and offline checks](https://github.com/Karanultra/Personal_AI_Assistant/actions/runs/52695470190)
passed. A live result for that revision is absent from this review.

## Candidates under the same constraints

| Route | What the interface supports | What prevents selection |
|---|---|---|
| [Gemini Live 1](https://aistudio.google.com/docs/live-api/live-interactions) · `gemini-live-1` | Native WebRTC video and numbered text input. API-key sessions can replace tools during a session. | The operator reached the service on the free tier. Applying a new tool declaration in time, recognizing the latest pair reliably and meeting the latency target remain unproven. |
| [Gemini Live Duplex 1](https://aistudio.google.com/docs/models/gemini-live-duplex-1) · `gemini-live-duplex-1` | Google documents free-tier availability, continuous audio and 1 FPS vision. | It lacks mid-session discrete text turns. The current test needs numbered text requests and an observable end to each pending turn. A different model ID alone cannot supply those boundaries. |
| [GPT-Live-1.2](https://developers.openai.com/api/docs/models/gpt-live-1.2) · `gpt-live-1.2` | The [WebRTC guide](https://developers.openai.com/api/docs/guides/voice-webrtc?api=live) describes H.264 video and negotiated audio. | [Published pricing](https://developers.openai.com/api/docs/pricing#live-session-duration) lists USD 0.07 per minute with video. Five continuous minutes would cost USD 0.35 before any backend or tool charges. No budget or recipient change is approved. The [audio guidance](https://developers.openai.com/api/docs/guides/live-conversations) calls for active audio input. Compatibility with the current receive-only audio offer is unverified. |
| [MiniCPM-o 4.5](https://huggingface.co/openbmb/MiniCPM-o-4_5/blob/main/README.md) · local duplex | The project describes local duplex streaming and examples for NVIDIA or Apple hardware. | Those examples do not establish real-time performance on the [Windows 11 x64, 16 GB, Intel UHD reference PC](https://github.com/Karanultra/Personal_AI_Assistant/issues/121). No model download, Windows integration or benchmark is approved here. |

**Conditional comparison.** GPT-Live is the most relevant second cloud
candidate in the [existing catalog](../../providers/catalog.py) for a native
video comparison. First resolve pricing and microphone-free operation.
[OpenAI's delegation guide](https://developers.openai.com/api/docs/guides/live-delegation)
also describes sampled images that can be sent to a backend, even shortly
after sharing stops. A delegated planner does not inherit the continuous
track. Leave delegation disabled in any proposed observer-only comparison.
Review recipients and retention before any separate planner integration.

Google's periodic JPEG route and [Ollama vision requests](https://docs.ollama.com/capabilities/vision)
carry individual images. Local UI Automation and OCR can help identify
controls. None of these can replace a native stream for this measurement.
Never send the answer through OCR, UI text, speech, prompts or tool results.

## Conditions for another trial

1. **State one testable change.** For #224, check whether the timer starts
   before a report and whether current first answers improve. A run that
   merely stays connected cannot establish recognition. Keep the run paused
   until the operator chooses to test. No automated retries or key rotation.
2. **Record the exact scope.** Before a provider switch, obtain the owner's
   choice of model and endpoint, region and account entitlement, costs and
   limits, SDK or transport versions, and the new recipient's data policy.
   Account and region access for alternatives were not checked. Require
   fresh consent even for the same panel. Keep the microphone off.
3. **Preserve the media boundary.** Reuse the single selected public window,
   in-memory mask and verified 640 × 360 panel from the [Windows check](../../scripts/check_live_guide.py).
   The [existing bridge](../../providers/gemini_live.py) uses
   [aiortc and aiohttp](../../scripts/requirements-live.txt), sends video and
   only receives audio. Verify the negotiated codec and cancellation before
   comparing a different transport. Do not open another desktop capture.
4. **Separate observation from action.** In a future planner integration,
   associate an observer update with the active grant, source generation,
   layout and instruction revision. A mismatch or Stop must invalidate
   pending proposals. Recheck local evidence before using any proposal.
   This read-only comparison grants no desktop input.

## When to stop an unqualifiable run

Use one run and the [existing scorer](../../providers/live_transport.py).
The read-only targets are [G01](../MASTER_PLAN.md#g01) and [G02](../MASTER_PLAN.md#g02).
Require 30 distinct changes with real pending overlap, at least 15 usable
local samples/s, paint p95 below 150 ms and no unexplained gap above 250 ms.
Require at least 27 correct first reports after elapsed and before idle,
with correct update p95 below 3,000 ms. Keep the existing time limits,
six shared blank replacements and cleanup checks.

An operator can choose **Stop** once either bound is certain.

- **Four completed misses.** Even perfect remaining answers produce at most
  26/30. In #223, the first four displayed changes all missed. Blank starts
  without a displayed change do not count as misses.
- **Two correct updates at or above 3,000 ms.** With 27–30 correct answers,
  the scorer's nearest-rank p95 is the second slowest. Two such updates
  make a passing latency impossible. Use exact timings or the aggregate
  threshold count. A rounded console value of 3,000 ms alone is ambiguous.

Stopping early produces incomplete evidence. Record it as such, retain only
sanitized counts and the stop reason, and never pool attempts. These are
manual stopping criteria. The software still runs under its existing limits.
A future read-only pass would still leave action overlap, correction,
revocation and the rest of the [live qualification gates](MODELS_STACK_AND_PERFORMANCE.md)
for separate review.
