# Hardware and operating budgets

## Mandatory live cost limitation

The sampled-workload prices below cannot be presented as the cost of satisfying mandatory live AI monitoring. The primary route is currently unqualified. Its actual sustained media, reasoning, correction and task costs require measurement after account/API qualification. Low-cost sampled and offline modes remain explicitly non-compliant fallbacks. Preserve the historical tariff examples as budgeting context, without promising a compliant live product at those costs.

## Baseline

No device or API measurements were made. All ranges are **engineering estimates** for a single 1080p view and one user, intended to size experiments. The [baseline targets](../../WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#measurements) are acceptance criteria. OpenAI's [published product comparisons](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#13-performance-and-evaluation) concern a different system.

|Configuration|Expected working set and load during motion|Feasible work and constraints|
|---|---|---|
|8 GB RAM, integrated graphics, CPU inference|0.4–1.2 GB app excluding browser, CPU 10–35%, GPU 5–25% for capture and display|Minimum exploratory setup, modest 4-core CPU. Downscale to 720p, use UIA and cloud only when permitted. Large local VLM plus browser may page or fail.|
|16 GB, modern 6-core, integrated graphics|0.6–1.8 GB base, local 4B model may add 5–9 GB, CPU 10–40% or 60–100% during CPU decoding, GPU 5–35% for display/capture|Recommended student setup. One model, short context, local speech sequentially when memory is tight.|
|32 GB, dedicated NVIDIA GPU with 8–16 GB VRAM|0.8–2.5 GB base, 4B inference roughly 4–8 GB VRAM plus runtime, CPU 5–30%, GPU 25–95% under inference|Compare larger contexts and local voice. Larger multimodal weights can exceed this GPU. Verify kernels, shared GPU pressure and thermal throttling.|
|32 GB CPU inference with no dedicated GPU|Base plus roughly 5–12 GB RAM for a small quantized model, CPU 60–100% during inference|Local privacy, potentially slow. CPU-only inference still needs a compatible Windows display and capture device for WGC. No assumption of headless GPU-free capture.|

Allow 2–8 GB of additional browser, OS and target-app load beyond the agent, and model-dependent disk space. Integrated graphics share memory. CPU percentages refer to total system capacity. GPU engines overlap, so loads and latencies cannot be summed blindly.

## Timing assumptions

|Stage|Provisional range|How to measure|
|---|---|---|
|Content change to local capture|8–80 ms in motion|Reference change to QPC frame time|
|Region processing and copy|3–35 ms, OCR may add 40–500 ms|Capture time to ready observation with and without OCR|
|Network overhead|40–350 ms|Request boundaries separated from local queue delay|
|Model decision|Cloud 0.3–4 s, local GPU 0.4–6 s, CPU 2–30 s or longer|Last submitted evidence to complete parsed proposal, never first token alone|
|Dispatch and target reaction|5–80 ms plus 50–1500 ms or longer to new state|Receipt and fresh evidence clocks|
|Verified single step|Cloud roughly 0.5–6 s, local CPU 2–35+ s|Measure wall time separately. The periodic one-FPS fallback has an additional sampling interval. Native awareness delay requires measurement. Human approval excluded.|

A slow, expensive or unreliable model can be unsuitable even if capture succeeds. No benchmark here supports proprietary see-to-click latency. [Bandwidth and memory arithmetic](04_SCREEN_STREAMING.md#bandwidth).

## Cost model

Official model links and tariff units are in the [model table](05_AI_MODEL_COMPARISON.md#model-evidence), checked 2026-12-19. Conversion uses [NSE reference-rate statistics, 18 Dec 2026](https://www.nseindia.in/report-detail/rbi-reference-rate-statistics) at ₹92.3659/USD. The rolling page may later move. Planning assumes 2 active hours/day and 22 days/month. No GST, bank spread, broker top-ups, equipment, power, retries, tool fees, web grounding or unused subscriptions. Billing is provider-specific. These figures are examples rather than invoices.

- Sampled work assumes 120 turns/hour × 1,500 **billable** input tokens including image equivalents and 100 output tokens including reasoning. This gives 0.18 million input and 0.012 million output per hour. A Flash-Lite hour is 0.18 × $0.30 + 0.012 × $2.50 = $0.084. Real image, tool and context tokens vary.
- Live 1 assumes 60 minutes each of audio input and one-FPS video at published approximations $0.005 and $0.015/min, six spoken output minutes at $0.018/min and the same text token basket at $0.75/$4.50. The student mix uses the sampled Flash-Lite workload plus five minutes of Live media and half a minute of speech output, excluding extra Live text. Count context reprocessing, caches and additional tools from returned usage.
- GPT-Live-1.2 assumes 60 minutes at $0.07/min with active video plus the entire Terra basket. Duplex assumes $0.105/min with video and example thinking input/output volumes of 0.18M/0.012M. These modes deliver different capabilities.

|Scenario|Hour USD / INR|Day USD / INR|Month USD / INR|
|---|---:|---:|---:|
|Offline, existing hardware|$0.000 / ₹0.00|$0.000 / ₹0.00|$0.000 / ₹0.00|
|Gemini Flash-Lite|$0.084 / ₹7.76|$0.168 / ₹15.52|$3.696 / ₹341.38|
|OpenRouter listed Flash-Lite|$0.084 / ₹7.76|$0.168 / ₹15.52|$3.696 / ₹341.38|
|GPT-6 Luna|$0.024 / ₹2.22|$0.048 / ₹4.43|$1.056 / ₹97.54|
|GPT-6.1 Terra|$0.240 / ₹22.17|$0.480 / ₹44.34|$10.560 / ₹975.38|
|Claude Sonnet 5.5|$0.480 / ₹44.34|$0.960 / ₹88.67|$21.120 / ₹1950.77|
|Gemini Live 1 media and text example|$1.497 / ₹138.27|$2.994 / ₹276.54|$65.868 / ₹6083.96|
|Student mix, Flash-Lite plus 5 min Live media|$0.193 / ₹17.83|$0.386 / ₹35.65|$8.492 / ₹784.37|
|GPT-Live-1.2 video with Terra workload|$4.440 / ₹410.10|$8.880 / ₹820.21|$195.360 / ₹18044.60|
|Gemini Live Duplex 1 AV and thinking example|$6.660 / ₹615.16|$13.320 / ₹1230.31|$293.040 / ₹27066.90|

## Spending decisions

1. **Free where possible.** Existing machine, local observation and UIA, existing installed local speech and weights. Zero token charges do not imply zero electricity or model downloads. Free Google quota is project-specific. The [Gemini terms](https://ai.google.dev/gemini-api/terms) restrict unpaid sensitive, personal and confidential inputs and include age, purpose and regional requirements. Use public nonsensitive material only when eligible. 
2. **Student.** The historical ₹500/month scenario fits sampled Flash-Lite under these assumptions, with limited headroom. The five-minute Live mix exceeds it. Require explicit opt-in for cloud sharing and cap live use separately. If the cap cannot sustain the live session, pause the task. Over 44 hours the ₹500 ceiling is about $0.123/hour. After the sampled workload roughly $0.039/hour remains, less than two input-only AV minutes. Disable paid sharing if no cap is configured.
3. **Performance.** Compare verified outcomes per rupee with local capture plus Terra or Claude. Enable live conversation for selected intervals only. Streaming throughout the month costs far more here. An open-source client cannot promise free hosted full-desktop reasoning or the private Skydive inference stack.

Reserve worst-case input, maximum output and the next media interval before sending. Reconcile usage by unique request and model, including cached input, billable thought and tool tokens. Close paid media on Stop or exhausted reserve. Warn at 50% and 80%. A lost final usage record retains its reservation until reconciled. Compare estimated and billed usage after any future authorized experiment.

## Workload accounting for general tasks

Measure active native media minutes, observed changes during reasoning and input, correction latency, accepted and rejected steps, independent verification time, paid calls and bytes per verified outcome for each [workflow](14_TESTING_STRATEGY.md#workflow-acceptance-matrix). Include failed trials in aggregate cost. With zero verified outcomes report total spend and an undefined cost per success. Split waiting for user review from provider time, retaining any actual media charge incurred while waiting. Track the configuration and permitted scope alongside the totals. P13-T02 can reduce optional OCR or labeled fallback traffic. It cannot switch the observer to sampled images to meet a cap.
