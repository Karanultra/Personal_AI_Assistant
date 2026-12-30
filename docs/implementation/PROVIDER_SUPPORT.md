# Provider and local model support

**[D08 · #125](https://github.com/Karanultra/Personal_AI_Assistant/issues/125) · Proposal for owner review · 30 December 2026**

**Keep local preview available and Gemini trials paused.** No route has
demonstrated the required live behavior. Keep automatic provider switching
off. For occasional, offline help, evaluate Qwen first only if the owner
later approves a download. For live observation, defer any paid comparison
until the budget and microphone requirements are settled. This review needs
no API key, desktop session, model download or purchase.

## What the evidence supports

| Intended use | Recommendation | Evidence still needed |
|---|---|---|
| View one approved source locally | Keep the existing preview with **Live AI monitoring unavailable** visible | Preview performance provides no evidence that a model noticed a change |
| Get occasional guidance | Offer only as an explicitly chosen mode labelled **Sampled AI mode - live AI monitoring unavailable** | [#44](https://github.com/Karanultra/Personal_AI_Assistant/issues/44) covered offline filtering and refusal. Provider responses remain unverified |
| Notice changes during a pending decision | Leave disabled. Preserve [#46](https://github.com/Karanultra/Personal_AI_Assistant/issues/46) for a separately authorized test | A new answer must reflect the changed screen before that decision ends. A connected track or streamed answer alone cannot establish this |
| Keep data on the PC | Prefer existing local inspection. Defer local model installation | Verify the exact runtime, weights, memory use and behavior with the network disconnected |

The [live review](LIVE_PROVIDER_REVIEW.md) records prior Windows runs, including
one with 21 local handoffs and only two recognized changes. The cause of the
misses remains uncertain. No new trial ran for D08.

## Capability matrix for the eight catalog routes

At [b0d30ff](https://github.com/Karanultra/Personal_AI_Assistant/tree/b0d30ffb48e9172b341cff46174c4d37bd467e37),
the [offline catalog](../../providers/catalog.py) classified all eight routes
as unqualified. The table separates the documented interface from observed
results. For the [six project capabilities](../../providers/base.py), C1 is
local capture, C2 is ongoing model input and C4 is concurrent voice and typed
steering. **All eight lack full evidence for C3** (awareness during reasoning
and action), **C5** (fresh evidence for action) **and C6** (local revocation
across the entire operation). A working preview Stop covers only the preview.

| Catalog route | C1 and C2 · Image path | C4 · Steering limits | Access and disposition |
|---|---|---|---|
| `windows-preview` | Local capture demonstrated. No model receives video | Local Stop, no model conversation | No account needed. Local preview only |
| `gemini-rtc` | The local WebRTC track received the test panel. [Native input](https://aistudio.google.com/docs/live-api/live-interactions) documented | Audio and discrete text supported. The trial kept the microphone off | Prior operator connection only. Current tier, region and access unverified. Paused |
| `gemini-rtc-jpeg` | Periodic JPEGs on the WebRTC events channel, up to 1 FPS | Audio and discrete text documented | Separate entitlement check required. Sampled only |
| `gemini-jpeg` | Periodic JPEGs over WebSocket, up to 1 FPS | Audio and discrete text documented | [Sampled Guide](../../providers/base.py) uses this route label. The offline check exercised filtering and refusal only. Sampled only |
| `gemini-duplex` | [Duplex 1](https://aistudio.google.com/docs/models/gemini-live-duplex-1) accepts a native track | Mid-session discrete text turns unavailable | Account unverified. Cannot run the existing numbered text protocol unchanged |
| `openai-rtc` | [GPT-Live-1.2 WebRTC](https://developers.openai.com/api/docs/guides/voice-webrtc?api=live) documents H.264 video | The guide negotiates audio. Operation with the microphone off and typed corrections needs proof | Account and region unverified. [Video pricing](https://developers.openai.com/api/docs/pricing#live-session-duration) is USD 0.07/minute before additional services. No paid use approved |
| `ollama-chat` | [Qwen 3.5 4B](https://ollama.com/library/qwen3.5:4b) receives [images per request](https://docs.ollama.com/capabilities/vision) | Request messages only in this profile | Runtime and weights unverified. Sampled local candidate only |
| `minicpm-duplex` | [MiniCPM-o 4.5](https://huggingface.co/openbmb/MiniCPM-o-4_5) documents local duplex inference | Typed changes during processing unverified | Windows bridge and performance unverified. Research candidate only |

The [Gemini trial](../../scripts/check_live_guide.py) limits sharing to its
public panel after local approval. [Google's unpaid service terms](https://aistudio.google.com/docs/terms)
describe possible use of submissions for improvement and human review.
Keep private material out of any future free-tier trial. Do not infer
permission for a different route from the prior connection.

## Planned connectors and tools

These are design choices for [the planned integrations](../MASTER_PLAN.md#p12-t03).
They add no entries to the catalog. Each cloud account, exact model version, regional
entitlement and retention setting is **unverified** for this review. Keep
these integrations disabled until their prerequisites and evidence exist.

| Candidate | Input and response contract | Privacy and cost checks | Failure behavior |
|---|---|---|---|
| [Gemini 3.8 Flash](https://aistudio.google.com/docs/models/gemini-3.8-flash) planner | Request images, function calls and structured output. No Live API on this model | Separate planner grant and token charges under the [budget proposal](API_BUDGETS.md) | Reject an outdated proposal. Never treat this as a replacement observer |
| [OpenAI Responses](https://developers.openai.com/api/docs/guides/images-vision) · [#99](../MASTER_PLAN.md#p12-t04) | Request images. Bind [function results](https://developers.openai.com/api/docs/guides/function-calling) to the original `call_id`. [Delegation](https://developers.openai.com/api/docs/guides/live-delegation) does not carry the live track | Review [data controls](https://developers.openai.com/api/docs/guides/your-data) per endpoint. Include model and tool charges | Reject unsupported fields, incomplete arguments and stale IDs. Leave delegation off |
| [Claude Messages](https://platform.claude.com/docs/en/build-with-claude/vision) · [#100](../MASTER_PLAN.md#p12-t05) | Images in a request. Match each [tool result](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) to its `tool_use_id` | Verify [retention by feature](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) and [token, cache and tool costs](https://platform.claude.com/docs/en/about-claude/pricing) | Stop on refusal or incomplete blocks. No tool execution on receipt |
| [OpenRouter](https://openrouter.ai/docs/guides/overview/multimodal/overview) · [#101](../MASTER_PLAN.md#p12-t06) | Request images only for compatible models. Require supported parameters and one authorized upstream | Review [both recipients](https://openrouter.ai/docs/guides/privacy/data-collection) and [fees](https://openrouter.ai/docs/faq). Record the model and actual endpoint | Deny routing if the approved upstream cannot be isolated. Disable automatic fallback |
| Custom endpoint · [#102](../MASTER_PLAN.md#p12-t07) | Unknown until the exact host, tenant, schema version, input type, cancellation and result IDs are reviewed | Verify the TLS endpoint, credential scope, recipient, retention and price. Treat loopback as a separate profile | Refuse redirects, unknown fields or missing evidence. API resemblance grants no access |
| Extension or MCP tool · [#103](../MASTER_PLAN.md#p12-t08) | Require a known manifest, schema, origin, permissions and revocation path | Review each downstream recipient, data field and charge | Keep unknown manifests disabled. Revoking the extension invalidates pending calls |

For any request-based planner, discard the proposal when the source, layout,
consent or instruction changes. A new frame cannot make an old answer current.
A separate observer must still pass the [live gates](../MASTER_PLAN.md#g01).

For [OpenRouter routing](https://openrouter.ai/docs/guides/routing/provider-selection),
require `allow_fallbacks=false`, `require_parameters=true` and an explicit
`only` list. A provider name can match multiple endpoint variants. Confirm
that every possible match satisfies the approved region and data policy
before sending. Checking the returned upstream can detect a mismatch only
after disclosure.

## Local installation review

The [reference PC](https://github.com/Karanultra/Personal_AI_Assistant/issues/121)
has 16 GB RAM and Intel UHD graphics. Disk sizes do not establish that a
model fits in memory or that it can keep up with capture.

| Candidate for [#98](../MASTER_PLAN.md#p12-t03) | Published license and size | Evidence needed before use |
|---|---|---|
| Ollama with Qwen 3.5 4B | [Ollama source](https://github.com/ollama/ollama/blob/main/LICENSE) lists MIT. [Qwen weights](https://huggingface.co/Qwen/Qwen3.5-4B) list Apache-2.0. [Q4_K_M](https://ollama.com/library/qwen3.5/tags) is 3.3 GB plus [Windows runtime space](https://docs.ollama.com/windows) | Pin the package and model digest. Measure RAM and latency alongside capture. [Disable cloud features](https://docs.ollama.com/faq). Verify local-only output or explicit unavailability with WAN disconnected |
| MiniCPM-o 4.5 | [Upstream model card](https://huggingface.co/openbmb/MiniCPM-o-4_5) lists Apache-2.0. [Four weight files](https://huggingface.co/openbmb/MiniCPM-o-4_5/tree/main) total about 18.74 GB | The published duplex example uses NVIDIA CUDA. Require a reviewed Windows path on the target hardware and measure memory, capture gaps, response latency and cancellation |

Recheck the exact artifact, dependencies, custom code, notices and
redistribution terms before any installation or packaging. No download,
redistribution or hardware purchase is authorized.

## Decisions and handoff

1. **If the live observer is lost**, pause work requiring live awareness,
   invalidate pending proposals and show that monitoring is unavailable.
   Continue a local preview only while its own grant remains valid.
2. **If a different mode is requested**, require an explicit choice.
   Recheck the source, recipient, account, region, budget and disclosure
   rules. Never forward a prior frame or credential to another provider.
   A local failure must never cause a cloud request.
3. **Before enabling a route**, record its exact model, endpoint, transport,
   SDK or runtime version, entitlement, approved data, cost bounds, allowed
   fallback, evidence and owner decision. Use sanitized references only.
   Record unavailable access as unverified and keep the route disabled.

The owner can review the proposed defaults without running anything.
Reopen the review if a model, upstream recipient, license, region or billing
policy changes.

This comparison leaves [provider selection](LIVE_PROVIDER_REVIEW.md),
[spending](API_BUDGETS.md) and [live qualification](MODELS_STACK_AND_PERFORMANCE.md)
separate. All planned connectors remain in scope. The document changes no
runtime behavior, phase approval or release status.
