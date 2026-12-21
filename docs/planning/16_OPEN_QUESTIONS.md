# Feasibility and unresolved questions

## Mandatory live blocker

The earlier feasibility assessment is conditional on the [current provider audit](05_AI_MODEL_COMPARISON.md#mandatory-live-monitoring-capability-audit). A useful sampled prototype does not fulfill the mandatory product requirement. No fully qualified accessible live configuration is established. Resolve native streaming, concurrent visual awareness, corrections and G01–G07 before release. The revised implementation estimate is 659 engineering hours before contingency, with no promised date for resolving provider limitations.

## Feasibility answers

|Question from the original request|Assessment|
|---|---|
|1 Can we realistically build it?|A scoped Windows assistant with continuous local observation, guidance and supervised app workflows is a feasible engineering objective. Reliability is unproven until the applicable X1–X8 trials and G01–G07. Broad universal autonomy is outside the evidence.|
|2 Can the initial version be free?|Local capture, UIA and guidance can avoid API charges on existing hardware. Local models require suitable memory and compute. Eligible cloud free tiers have conditions and quotas. Hardware, electricity and distribution costs remain.|
|3 How close to Skydive?|Voice/text steering, annotations and selected cross-app tasks are plausible. Exact model quality, proprietary latency and broad coverage cannot be promised. Compare only observed identical workflows.|
|4 Which technologies?|Python/PySide6 coordinator and UI, isolated C++/WinRT WGC/D3D11/UIA owners, restricted IPC, early native media evaluation and optional labeled local or sampled guidance. Rust remains a viable helper alternative.|
|5 First AI model?|Investigate Gemini Live 1 over native WebRTC for read-only awareness first, subject to the existing provider audit. Flash-Lite and local Qwen image requests are non-compliant sampled comparators. No provider is qualified.|
|6 Biggest challenges?|Target identity under motion, hung COM isolation, independent revocation, accurate verification, privacy filtering and model delays. Continuous capture alone cannot solve these.|
|7 What first?|Baseline import/source inventory, idle read-only startup and selected-window capture with timestamps and clean shutdown.|
|8 Hardware?|16 GB RAM is the recommended student starting point. 8 GB favors cloud and smaller views. 32 GB plus a suitable dedicated GPU improves local-model options. These are estimates, not a tested support matrix.|
|9 Timeline?|659 engineering hours, roughly 55–66 weeks at 10–12 hours/week. With a proposed 20–30% reserve allow 66–86 weeks, excluding provider delays and user trial time. The narrower estimate without four optional connectors is 635 hours.|
|10 What depends on proprietary infrastructure?|Private OpenAI runtime, model tuning, scheduling and intervention configuration remain unavailable. Public APIs provide different capability sets. Comparable behavior does not require copying these internals.|
|11 What can stay local?|Capture, UIA, target checks, policy, input, verification, stop, preference storage and optionally OCR, speech and VLM inference. Cloud reasoning and speech must be explicitly enabled.|
|12 Which experiments before commitment?|X1 capture, X2 visual grounding, X3 Gemini Live, X4 concurrent observation/action, X5 cancellation, X6 unfamiliar apps, X7 uncertain consequences and X8 packaged setup. All are designed in [the validation plan](14_TESTING_STRATEGY.md).|

## Critical review

|Risk or questionable assumption|Correction or decision|Status|
|---|---|---|
|Skydive is Mac-only|Official 18 December update adds Windows. Preserve original research and use the addendum.|Documented|
|Every “streaming” API ingests live video|Capabilities are per endpoint. Text streaming and sampled images have distinct contracts.|Documented, account access unverified|
|30 captured FPS gives 30 model decisions|Separate acquisition, processing, export and reasoning rates.|Requires X1/X3|
|Receipt means success|Require independent post-action predicates and report Unknown.|Requires P06/X4|
|Model confidence is calibrated|Use abstention and real user-labeled targets before choosing thresholds.|Requires X2|
|Any approved click is harmless|Classify actual consequence, destination and current application context.|Requires P14|
|COM cancellation is immediate|Isolate a hung owner, revoke independently, report already-admitted effects.|Requires X5|
|Local model size equals memory use|Include runtime, KV cache, image processor, browser and shared GPU allocation.|Requires hardware trial|
|₹500/month covers continuous live audio/video|The example Live workloads exceed that budget. Pause upon budget loss. Explicit sampled or local preview modes cannot qualify live use.|Documented estimates|
|All local source is release-ready|Baseline index/source inventory needs clean-checkout validation and missing dependency review.|Pending P01|
|Native helper complexity is justified|X1 should establish value early. Rust is a source-backed alternative. Avoid D3D12 and unnecessary services.|Requires X1|
|All optional providers fit the original schedule|Added four connector tasks and updated effort. Entitlement delays remain outside estimate.|Documented estimate|
|Cross-provider fallback is transparent|Switching changes data recipient, capability, context and billing. Revoke and obtain applicable consent.|Designed|
|Package license follows top-level source license|Review Qt, native binaries, browser/model/voice artifacts and notices separately.|Pending release audit|
|Source inspection verifies runtime|Static findings establish reachable code and defaults only.|Experiments pending|
|All original twenty diagram names are known|Available original has eleven named diagrams. Nine added diagrams are proposed coverage.|BLOCKED pending promised master prompt|
|Short latency trial proves a guarantee|Report distribution and worst case under recorded conditions. Windows is not a real-time guarantee.|Validation design only|

## Open decisions

The user has not supplied laptop specifications, provider entitlement or a separate master prompt. These are not barriers to writing the design. Hardware-specific thresholds, account capability verification and exact unseen requirement correspondence remain unresolved.

Do not choose a paid plan, install a model or begin development from these documents alone. The next implementation stage requires the user's development instruction. Keep all tasks unchecked until actual evidence exists. The final [traceability audit](REQUIREMENTS_TRACEABILITY.md) separates planning completion from experimental validation.
