# Continuous screen observation

## Required behavior and separate capabilities

The [mandatory amendment](WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#mandatory-live-ai-monitoring-requirement) governs this design. Observation is active throughout reasoning, input, verification and correction handling until the user pauses media, revokes permission or stops. Capture, transmission and model understanding have independent state and evidence.

|Capability|Design obligation|What cannot establish it|
|---|---|---|
|C1 Local capture|Acquire approved pixels independently, even during a slow model response.|A single image or an animation in the panel.|
|C2 Ongoing model input|Keep a supported streaming interface supplied during inference and action execution.|A send-on-response loop, response tokens or local FPS.|
|C3 Model awareness|Demonstrate changed-screen information affecting the task while earlier work is pending.|Outbound bytes, receipt acknowledgement or generic spoken progress.|
|C4 Concurrent corrections|Receive voice/text changes, revoke old work and deliver the revised goal through a supported path.|Muting speech while the old action continues.|
|C5 Fresh action basis|Recheck current target, instruction, scope and meaningful scene changes before every effect.|A recent arrival timestamp on an old frame.|
|C6 Immediate user control|Local revocation proceeds independently of model or network completion.|Waiting for a remote cancel acknowledgement.|

A native video track is eligible for investigation only after documenting what the model does with it. All video is frame-based. This requirement does not assume a model processes every captured frame. It does forbid describing periodic selected-image submission as equivalent to the requested ongoing live AI understanding. The [provider audit](05_AI_MODEL_COMPARISON.md#official-provider-evidence) distinguishes those routes.

## In-memory frames and storage

Keep captured surfaces, redacted pixel copies, codec buffers and transport payloads in bounded temporary RAM/GPU allocations. Release leases promptly and clear session ownership on Stop. Do not create PNG/JPEG files, temporary frame directories, media spools, debug image dumps or screenshot attachments to logs by default. Encoding JPEG into memory for a sampled fallback does not make that fallback compliant.

A native stream must receive the same source-bound, disclosure-checked pixels as the approved observer. A provider/browser SDK must not silently open a broader independent screen capture or bypass local masking. The Windows-to-provider media bridge is an implementation uncertainty requiring P04-T04. Its codec and transport dependencies must be verified before selection.

Keep metadata-only diagnostics. Explicit user-requested diagnostic exports require a separate visible mode and are outside normal operation. Test SDK tracing, crash diagnostics and retry paths for unintended image writes. The requirement concerns application-originated screen-image artifacts. Do not claim that operating-system paging can never touch memory.

## Observation choices

All design choices here are **PROPOSED**. Operating-system capabilities are documented in the linked primary sources. No capture or model experiment has been run.

|Approach|Strength|Limitation and decision|
|---|---|---|
|Capture, reason, act, capture|Easy diagnostic, low idle work|Blind while inference runs if sequential. Keep only as a manual diagnostic.|
|Continuous desktop video|Preserves motion and transitions locally|Produces far more data than most reasoning endpoints consume. Separate acquisition from export.|
|Event-driven capture|Responds to focus and structure changes with little idle work|Custom canvases may emit no accessibility event. Combine with continuous pixels.|
|Adaptive frame sampling|Reduces optional OCR and fallback image calls|Selected-image submission is non-compliant as the primary live model path. Local filtering cannot stand in for model awareness.|
|Accessibility observation|Structured text, supported control actions and identity|Incomplete, slow or unavailable on games, custom rendering and privileged apps. Treat missing values as unknown.|
|Hybrid observation|Cross-checks a current control with visible geometry|Needs timestamp alignment and disagreement handling. Selected baseline.|

A video stream consists of frames. The useful difference is whether acquisition continues independently while the agent thinks and acts. Maintain separate counters for captured, processed, dropped, displayed and model-submitted frames. A 30 FPS producer does not establish 30 model decisions per second.

## Capture lifecycle

Use a C++/WinRT helper with [Windows Graphics Capture](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture), an explicit source picker and D3D11. The API supports window or display capture and a system capture indicator. Feature-detect support on the real Windows build. Device or source loss invalidates the session view.

**Observed in P02 source.** [Frame callbacks](../../native/capture_host/frames.cpp) signal the native owner. It drains available WGC frames, checks content size and source time, copies via a D3D11 staging texture and publishes valid BGRA into an available leased slot. Three CPU transport slots are separate from the three WGC buffers. Contended slots may cause a counted drop. The [reader](../../perception/frames.py) makes a bounded copy for local preview. No model export path is enabled.

**Proposed for P03 onward.** Advance a separate layout revision for movement, scaling, rotation and owner changes even when buffer dimensions stay constant. Recheck authorized identity before and after the read and before export. Block export and admission if the scope or geometry is uncertain. See [Windows display cases](WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md#display-capture-and-privacy).

Run downscaled tile comparison on the newest frame. Use a starting 15 FPS processing budget during motion with a 30 FPS capture stretch goal, both subject to X1. Refresh local semantics on focus or structural change, with a bounded fallback read. Keep static idle work low. A modal, layout change or source closure invalidates affected targets immediately. Ignore caret-only changes for model export when no task depends on them. No fixed pixel threshold is accepted until X2 demonstrates small-control recall.

Keep separate monotonic times for capture, UIA read start/end, proposal, final target check, dispatch and verification. A fresh arrival can contain an old frame. A static capture source may emit no new frame, so fresh independent UIA or DOM evidence may verify a state. Otherwise return Unknown.

## Technologies and transport

|Technology|Role and trade-off|Decision|
|---|---|---|
|WGC|Window and display source selection with GPU frames|Primary scoped source.|
|[Desktop Duplication](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/desktop-dup-api)|DXGI display surfaces and move/dirty regions, with rotation and cursor handling|Later display-only compatibility option. Requires a display grant.|
|Direct3D 11 and DXGI|Surfaces, copies, device management and shared resources|Primary native graphics interface. Keep copies measurable.|
|[Direct3D 12](https://learn.microsoft.com/en-us/windows/win32/direct3d12/directx-12-programming-guide)|Explicit GPU scheduling and resource barriers|Defer. Complexity without a demonstrated bottleneck benefit.|
|[MSS](https://github.com/BoboTiG/python-mss)|Simple Python capture and diagnostic comparison|Optional user-run diagnostic. Does not supply our permission or buffer contracts.|
|[DXcam](https://github.com/ra1nty/DXcam)|Python Windows capture wrapper with Desktop Duplication heritage|Prototype comparator. Confirm selected backend, scope and buffer behavior at a pinned revision.|
|[OpenCV](https://opencv.org/license/)|Resize, tile differences and image transformations|Optional local processing. It does not define authorization.|
|[FFmpeg](https://ffmpeg.org/legal.html)|Media conversion and encoding|Defer until an endpoint needs encoded video. Build options change license obligations.|
|[WebRTC](https://webrtc.org/)|Low-latency media, negotiation and congestion handling|Only for a provider with a supported media protocol.|
|[WebSocket](https://datatracker.ietf.org/doc/html/rfc6455)|Bidirectional framed messages|The reviewed periodic JPEG route is fallback only. A socket connection cannot qualify C2 or C3.|
|Hardware encoding|Reduces CPU load for supported compressed-video destinations|Optional later. JPEG image APIs cannot consume arbitrary H.264 by assumption.|
|Shared memory|Avoid repeated local pixel serialization|Three bounded slots with access restrictions, generation and leases.|
|Async tasks|Overlap media, model responses and control|Coordinator plus isolated native owners. See [concurrency](CONCURRENCY.md).|

## Grounding and export

Prefer a unique, current UIA control or a managed-browser locator. Combine visible labels, bounding boxes, window identity and supported patterns. OCR yields text regions, not guaranteed clickable controls. An icon detector may propose a region with confidence but cannot invent a semantic identity. Recheck the actual foreground and hit-tested target immediately before coordinate input. A captured window can remain visible in its stream while another window covers it on the desktop.

Store inverse transforms for crop, letterboxing, model resize, rotation, monitor origin and DPI. Reject a changed layout rather than reusing coordinates. Negative desktop coordinates are valid. HDR tone mapping, mixed DPI, remote sessions and protected surfaces require real device checks.

Before export, intersect task scope with permitted source, remove unrelated controls and mask sensitive pixels and text. Submit a contextual crop where sufficient. Escalate to a larger authorized view only after local disclosure checks. For sampled fallbacks, keep one pending image. For native streaming, use bounded media transport with congestion control and codec-aware dropping, independently of inference.

Gemini request APIs accept sampled visual inputs. The earlier sampled [Gemini Live Interactions](https://ai.google.dev/gemini-api/docs/live-api/live-interactions) route accepts JPEG video frames at one FPS, alongside audio. Other routes have their own capability contracts in [the provider plan](05_AI_MODEL_COMPARISON.md). Streaming text responses alone does not establish video ingestion. That periodic-JPEG route is now explicitly non-compliant with the mandatory requirement. Native streaming eligibility and model behavior are assessed separately.

## Bandwidth

These are arithmetic examples using 8-bit BGRA and decimal MB. JPEG sizes are assumptions for UI content, not measured encoder results. Actual text density, quality and motion can change them substantially. Base64 expands by about 4/3 before protocol overhead.

|Resolution|Raw MB/frame|Raw local MB/s at 15 / 30 FPS|Assumed JPEG KB/frame|JPEG wire MB/hour at 0.2 / 1 / 5 FPS, including base64|
|---|---:|---:|---:|---:|
|1280 × 720|3.6864|55.296 / 110.592|100|96 / 480 / 2400|
|1920 × 1080|8.2944|124.416 / 248.832|200|192 / 960 / 4800|
|3840 × 2160|33.1776|497.664 / 995.328|700|672 / 3360 / 16800|

Raw bytes equal width × height × 4. Estimated base64 traffic equals assumed JPEG bytes × FPS × 3600 × 4/3 per hour. Three 1080p payloads occupy 24.88 MB, or 99.53 MB for three 4K UHD payloads. The [P02 mapping](../../native/common/channel.hpp) reserves a fixed 108 MiB plus 256 bytes across three slots regardless of the selected size. Measure working set, GPU surfaces, staging and consumer copies separately. See [performance decisions](WINDOWS_ARCHITECTURE_GAP_ANALYSIS.md#performance-decisions).

At 16 kHz mono PCM16, continuous input is 32 KB/s or 115.2 MB/hour before framing, and about 153.6 MB/hour if base64 encoded. Provider output audio is additional. Compression and lower sampling can reduce transport. Neither directly establishes lower billable image tokens. [Budget calculations](10_PERFORMANCE_AND_COST.md) use provider billing units.

## Active-stream failure

On stream loss, stalled transport, missing privacy clearance or a material scene change that has not been reconciled, revoke action admission and show live AI monitoring unavailable. Keep local observation running only while its permission remains valid. A slow reasoning response must not itself stop capture or media transmission. Reconnection creates a new stream epoch and requires fresh current-state evidence before input. A fallback requires an explicit user choice and a persistent non-compliant mode label.

## Validation decision

X1 determines native capture viability. X2 measures grounding. X3 determines live provider suitability. X4 checks observation during input and inference. X5 checks interruption. Preserve scope, bounded memory and independent Stop when tuning performance. If native capture fails, expose the failure and remain read-only. Never label intermittent manual screenshots as a successful live pipeline.

## Scene changes and private handoffs

P02-T05 covers every capture and export path. Three leased capture slots, at most two additional pending raw or redacted frames, and proposed encoded limits of 2 MiB and 250 ms prevent growing backlogs. Count leases held by libraries and helpers. If a transport cannot bound media retention, cannot avoid disk writes or cannot ingest the filtered source, exclude it. Dropping obsolete optional OCR work never replaces ongoing model input.

|During authorized work|Immediate local response|Required before the next effect|
|---|---|---|
|Reasoning, approval, tool wait or input in progress|Maintain independent capture, filtered native video, model feedback and correction channels. Record overlapping monotonic intervals.|Current stream, grounded task context and G04 target check. A send timestamp cannot establish awareness.|
|Unexpected dialog, product change, new tab or lost focus|Mark the affected scene dirty, suspend its proposals and surface a priority event. Do not export a new unapproved surface.|Resolve identity and relevant facts again. Renew the review if a recipient, price, quantity, document version or scope changed.|
|New app, monitor or permission boundary|Pause action admission. Stop old export before rebinding. Advance stream and scope epochs and dispose of old frames.|Explicit selection, new source and identity checks, fresh visual understanding and current intent. Never fill a gap by sharing the desktop.|
|Authentication, payment or private takeover|Enter private pause before sensitive entry. Revoke input and close capture, media, microphone and semantic reads. Clear buffers. Display actual shutdown status.|User completes the step privately and selects Resume and an allowed surface. Reconcile any external effect from fresh evidence before proposing more.|
|Missing updates, SDK congestion, incompatible model, budget or disclosure failure|Revoke input, end unsafe export and display live monitoring unavailable. Retain the unresolved action state.|Fresh grant and successful stream reconciliation. Offer local or sampled Guide only by explicit choice.|

No private pause or gap counts as an active live interval. During sustained motion measure source age, queue age, provider input and grounded changes separately. A static UI can have few new frames. If health and current task context cannot be established, withhold action. Require a fresh relevant model update after a material change or correction. Use the G02 timing target as an initial review deadline of 3 seconds for such changes. A timeout pauses action even if a later response arrives.
