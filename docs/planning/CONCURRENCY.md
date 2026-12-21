# Concurrency and shutdown

## Process map

**Proposed initial capacities and deadlines** are engineering choices for [X1–X5](14_TESTING_STRATEGY.md). The existing five-second launch/window limit and fifteen-second GUI watchdog remain hard bounds.

|Process or owner|Work and resources|How it communicates|
|---|---|---|
|Desktop process · Qt main thread|Widgets, trusted review, tray, indicators and a short timer for UI recovery|Only queued data signals. No inference, capture loop, IPC wait, COM lookup or synchronous subprocess.|
|Desktop process · coordinator thread|One asyncio loop owns session transitions, task graph, cancellation scopes, event sequences, spend and single-dispatch admission.|Nonblocking provider streams and bounded mailboxes. Network reads never mutate state directly.|
|Desktop process · perception worker|Owns copies of selected pixels and local region operations, maps coordinates, filters export. A slow optional OCR worker receives one replaceable crop.|Fresh immutable data only. Discard stale replies by source, epoch and generation.|
|Desktop process · audio worker and separate playback owner|Microphone device and sample clock, voice activity and optional local transcription. Playback owns speaker and output cancellation.|Use a bounded PCM queue. No model work in device callbacks. Clock labels survive resampling.|
|Desktop process · storage worker|Sole SQLite connection owner for opt-in preferences and redacted summaries.|Short transactions, bounded writes, no Qt or action callbacks.|
|Native capture helper|The P02 picker and graphics owner drains WGC on callback signals. It serializes GPU copies, rejects transitional sizes and publishes valid pixels.|[Shared slots](../../native/common/channel.hpp) carry sequence, generation, source time and dimensions. The restricted pipe carries status. P03 needs a separate layout revision for target mapping.|
|Native automation helper|Windowless MTA owns UIA reads and subscriptions. A different thread owns the hotkey and takeover monitor. A serialized input owner receives only single-effect tickets.|The stop listener directly increments the local epoch. UIA callbacks copy primitives and signal dirtiness. No COM objects cross owners.|
|Optional isolated browser and local inference workers|Own their own event loops, browser profile or model buffers. Launch and discovery are bounded. Weight loading may continue asynchronously with Act disabled.|Explicit acknowledgement and disconnect on timeout. A browser mutation still consumes the global ticket.|

Python workers obey [AGENTS.md](../../AGENTS.md) on entry and exit, including comtypes.CoInitialize(), cleanup in finally with comtypes.CoUninitialize() after successful initialization, and plain-value messages. Native thread apartments are initialized and destroyed by their owners. Follow [Microsoft's MTA guidance](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading). Native resources stay with the owner that acquired them. Never initialize the same owner in incompatible modes.

## Independent live tasks

A live session owns separate media-send, receive, correction-control and health tasks. They remain scheduled while the planner awaits a decision and while the dispatcher awaits an app result. Never hold a media/correction lock across inference, tool execution, approval or UIA reads. “One active decision” limits the planner, not the live observer or its event receiver.

Use the capture helper's three leased slots plus at most two pending raw/redacted transport frames. Bound encoded media by a proposed 2 MiB and 250 ms queue-age ceiling, subject to codec/SDK verification. Drop superseded raw input before encoding. For inter-frame video, let the codec/transport recover from dependency loss rather than dropping arbitrary encoded dependencies. No queue spills to disk. Excess age or loss that prevents fresh awareness blocks action admission.

Maintain one latched latest correction revision and the existing sixteen-entry operator queue, with control capacity separate from bulk media. Keep at most one pending task proposal. Coalesce observation notifications, but preserve material change/revocation events. If a critical event cannot be retained, pause. A slow model must never block capture, transport, correction receipt or the local stop owner.

## Queue budget

|Path|Bound|On pressure|
|---|---:|---|
|Emergency control|One latched stop bit plus monotonic epoch, independent of queues|Idempotent, cannot be cleared by the model. Listener failure disables action permission.|
|Operator commands|16 bounded records, 8 KiB each|Corrections immediately revoke. Never silently drop instructions. Pause and signal backlog on overflow.|
|Frame ring and notifications|Three owned surfaces per authorized source and one replaceable notification|Publish only a completed slot. Drop incoming frame if all leased. Increment drop counter.|
|UIA invalidations|64 keyed events and one current tree up to 512 visible descriptors|Coalesce by window and property. Overflow marks tree dirty and disables affected actions pending refresh.|
|OCR / sampled fallback image|One pending region job, one newest authorized view|Replace unsent stale work. This path cannot qualify mandatory live model input.|
|Audio in / out|50 × 20 ms mono input chunks and 25 × 20 ms playback chunks|One second input and half a second playback. On overrun mark a discontinuity, abort partial speech and ask for repetition. Barge-in drops remaining playback.|
|Live media and provider events|One planning decision, independent live sender/receiver, one correction revision, 64 events up to 16 KiB each. Media limits above.|Coalesce text progress only. Never concatenate incomplete tool calls after loss. Unknown critical state or lost control events pauses input.|
|Proposals / approved effect|One of each, zero prefetched effects|New proposal only after terminal receipt or revocation. Pending approval bound to revision.|
|Receipts|Eight records reserved independently of presentation|Loss or overflow blocks subsequent action and sets Unknown. Store identifiers for the task duration, including rejected duplicates.|
|Telemetry and display|128 redacted summaries, one latest UI state|Drop low-priority diagnostics with count. Never drop blocking safety status.|
|IPC|64 KiB maximum ordinary envelope. Large pixels only by validated slot reference.|Reject malformed, oversized or incompatible peers. For future general channels propose 500 ms heartbeats and suspend after two misses. [P02 capture](../P01_P02.md#capture-architecture) uses 250 ms status intervals and a one-second timeout. Neither is proof of fresh pixels or a working input hook.|

## Ordering

- One coordinator writes logical state. The action owner holds the final revocation epoch. A trusted native Stop blocks new tickets immediately without a network or UI round trip. Validate session, target and epoch at the last possible point before each input segment. A short admission critical section consumes the ticket. No lock is held across waiting for a model, UIA provider or application. A call already admitted may still reach the OS. Record its status and never guarantee rollback.
- For changes to the display invalidate the transform before issuing a new observation. Publish pixels completely before marking the slot ready. Use generation and reader ownership, verify generation before and after copying and discard torn reads. Reject provider outputs for earlier task or disclosure versions. Stale control events trigger a fresh read rather than reusing old coordinates.
- Observe continuously during execution. Compare source capture time with dispatch time and operation completion. Evidence from a frame received late but captured early cannot verify the effect. UIA readings used for postconditions must start after dispatch. A later timestamp without the desired predicate is inconclusive.
- A speech correction moves the session to Paused, invalidates the outstanding grant, cancels playback and requests a revised plan. Unknown external effects are reconciled before resuming. Pause on device loss, app lock, conflicting user input or unresponsive provider.

## Correction and transport races

At correction onset, increment the local instruction revision and revoke old effect grants before waiting for transcription, network acknowledgement or model cancellation. Cancel application-owned work and record which effects were already admitted. Send the corrected intent using the exact provider mechanism. Continue the authorized video stream while waiting. Local Stop always ends it.

Remote voice barge-in, text delivery, model response cancellation and desktop input revocation are separate events. A provider that continues a tool after interruption cannot regain permission through its late result. Ignore obsolete provider events by session, stream epoch, instruction revision and operation ID. If the provider cannot deliver the required correction, mark the route unsupported and stay paused. Do not reinterpret local cancellation as successful model steering.

After reconnect or source change, clear model-context assumptions, increment the stream epoch and require new visual/task reconciliation. SDK buffering and queued audio/video must be explicitly bounded and released. Verify acknowledgement semantics against the [provider audit](05_AI_MODEL_COMPARISON.md#official-provider-evidence).

## Audio scheduling

Use an explicit microphone session with a device clock and bounded PCM chunks. Device callbacks only copy samples and publish sequence/timestamp metadata. A worker performs resampling, VAD and optional noise suppression. Noise suppression is an optional evaluated preprocessing stage, with its latency and speech-quality effect recorded. A missed chunk marks the utterance discontinuous and prevents speculative consequential input.

Local transcription consumes bounded overlapping speech segments and emits partial and final text with utterance IDs. Avoid concatenating repeated overlap text as new instructions. A cloud Live adapter runs independent send, receive and playback tasks under one session cancellation scope. Full-duplex operation requires both supported provider behavior and local echo management. Microphone pickup of the agent's own speaker output must not become an authorized user correction. Prefer device echo cancellation where supported and test the actual input/output configuration.

Barge-in clears queued playback immediately, signals correction onset and revokes stale action authority before final transcription. Mute stops microphone export while text input remains active. Stop closes microphone, provider stream and playback. Local ASR and VLM inference can compete for CPU/GPU memory, so prioritize control events, cap model concurrency and reduce optional transcription/model load on an 8 GB system.

## Shutdown

On Stop, atomically revoke and clear queued proposals. Signal held-input release on the owner, stop capture, mic and playback, cancel provider tasks and close response streams. Detach UIA subscriptions on their owner. Reclaim slot leases, scrub private buffers and close pipes. Drain only consented audit data. Wait off the GUI thread for up to two seconds for orderly acknowledgements. Isolate unhealthy helpers and terminate only positively identified project-owned helpers if necessary. Never close a user's application to simulate cleanup. Missing acknowledgement means Unknown and blocks automatic restart. The UI watchdog restores controls within 15 seconds. A later session requires fresh consent and a new identity.

## Workflow races and effect ordering

Maintain a single admission owner across UIA, physical input, file, browser and reviewed integration ports. A multi-object goal issues one bounded effect at a time. Capture, live transport, observer updates and the independent Stop listener continue during all waits. No window or DOM object crosses its owner thread. Send immutable descriptors to the coordinator. Keep the GUI free of synchronous waits and preserve the 15-second watchdog.

|Race|Ordering and evidence rule|
|---|---|
|Tab born during another creation, moved or replaced|Sequence creation and destruction in the browser context. Attribute only births correlated with the approved operation. A missed event forces re-enumeration. Without stable identity, ask before a close.|
|Another actor edits a file, basket, conversation or sheet|Invalidate dependent proposals and reviews before the next effect. Re-read current versions and compare only attributable changes. Never replay a stale delta.|
|Stop or correction while reserving a commitment|Revoke locally first. Complete or reconcile the protected reservation without dispatch. Recheck after the storage reply. A late reply cannot consume a ticket.|
|Correction, focus loss or popup during segmented input|Cancel remaining segments, release owned modifiers and reconcile the already delivered prefix before deriving a new plan. A new modal needs a new target and possibly new scope.|
|Network, process or provider loss after admission|Record possible delivery, quarantine equivalent effects across mechanisms and reconcile read-only. Never restart a task from the journal.|
|Manual authentication or payment|Private pause closes media before private action. No automation in this interval. Resume rotates source and stream epochs and waits for new authorized facts.|
|Changed goal during a stalled model response|The observer continues independently. Reject any late old proposal using revision, source, scene and cancellation epoch. Seek a new grounded proposal after correction delivery.|

Order deadlines by the earliest applicable limit. One maximum 5.0-second launch and window discovery deadline spans all retries. Input revalidation must occur within 150 ms of admission even after a delayed review. One safe retry after proven no effect, two unresolved attempts per predicate, forty mutations and ten minutes are separate ceilings. Never hold the admission lock over storage, inference or callbacks. Check the local revocation latch before every segment.
