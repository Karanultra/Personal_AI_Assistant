# OpenAI Skydive on macOS
*Architecture analysis of live observation, multimodal control and safety*

**Research date** 19 December 2026 · **Scope** The publicly documented Mac experience and evidence about its launch-era implementation · **Method** Public-source review

## Executive summary

**CONFIRMED · High.** Skydive receives live desktop video while acting. Speech goes into the model as a stream of audio tokens. Users can give new spoken or typed directions before the first instruction has finished executing. OpenAI identifies **GPT-6.1 Terra** in the Skydive appendix and documents synchronous, two-stage safeguards. These are unusually specific disclosures about the system. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**INFERRED · High.** The most useful mental model is a control loop with several things in progress at once. While the Mac is performing a pointer movement, later screen information and a correction from the user can already be on their way to the model. There is still a delay between seeing a target and touching it. In a changing application, the important question is **how old the evidence behind the next action is when that action takes effect**. A fast video stream can still produce an obsolete click. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/)

**INFERRED · Medium to high for the examined build.** Reports about the same Mac release point to a native Skydive application, a helper, ScreenCaptureKit and a WebRTC framework. An independent static analysis describes a possible mixed visual and accessibility path, display switching, and cancellation of unexecuted inputs. Evidence for those finer details is much thinner. Public packaging evidence cannot show exactly which features were enabled or which data reached inference. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E2](https://github.com/openai/codex/issues/68242) [E3](https://github.com/openai/codex/issues/68883) [E4](https://github.com/openai/codex/issues/68776) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)

**UNKNOWN.** The capture cadence, resolution seen by the model, enforced age limit on inputs, visual token count, exact action representation, context retention algorithm, server topology and accuracy of individual safety decisions remain undisclosed. No public source examined demonstrates that every video frame becomes an inference step or that every action has an independent verifier. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [P12](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

### Reading guide

|Question|Section|
|---|---|
|What can a user actually do, and which evidence counts?|[1. Product and evidence](#1-product-and-evidence)|
|Where is the boundary between the Mac and the service?|[2. System architecture](#2-system-architecture)|
|How does the desktop remain visible during a click?|[3. Live screen monitoring](#3-live-screen-monitoring) and [4. Communication and concurrency](#4-communication-and-concurrency)|
|How do pixels, speech and goals become actions?|[5. Model](#5-multimodal-model), [6. Grounding](#6-screen-understanding-and-grounding), [7. Reasoning](#7-reasoning-and-recovery), [8. Execution](#8-macos-action-execution), [9. Voice](#9-voice-and-interruption)|
|What remains in memory, what is shown and what can be blocked?|[10. Context](#10-memory-and-context), [11. Interface](#11-desktop-interface), [12. Safety](#12-safety-and-permissions)|
|How fast, and which technologies can be identified?|[13. Performance](#13-performance-and-evaluation), [14. Technology evidence](#14-technology-identification)|
|How would one request unfold end to end?|[15. Worked example](#15-end-to-end-working-principle)|
|Which claims remain unresolved?|[16. Findings and limitations](#16-findings-and-limitations), [17. Sources](#17-references)|

## 1. Product and evidence

### 1.1 Evidence rules

The label at the start of a paragraph, table or diagram applies to its contents until a more specific label appears. Linked source IDs resolve to primary material or explicitly identified secondary reports. Section 17 records dates. Confidence describes support for the specific claim. Product reliability requires separate evidence.

|Label|Interpretation|
|---|---|
|**CONFIRMED · C**|A primary authority explicitly documents the behavior. Apple or standards documentation confirms what a technology can do. Only product evidence establishes its use in Skydive.|
|**OBSERVED · O**|Visible in an official demonstration available for direct inspection. Here this is limited to the published Learn interactive preview and its controls.|
|**INFERRED · I**|An explanation consistent with the evidence. The category includes hypotheses supported by third-party artifact accounts. Those accounts were reviewed without independent replication.|
|**UNKNOWN · U**|The available evidence cannot decide the issue. Confidence in any specific implementation is unassigned.|

**High** means explicit documentation or a necessary behavioral consequence. **Medium** means convergent but incomplete evidence. **Low** means a single unverified account, an analogy or several equally credible explanations. A low-confidence interpretation can still be useful if its limits are clear. Diagrams label nodes C, O, I or U. **Every diagram is a reconstruction.** Arrows show logical dependencies and plausible ordering. Their placement, network boundaries and timing are inferred unless separately documented. No diagram is a wire trace.

### 1.2 Product behavior

**CONFIRMED · High.** OpenAI announced Skydive for the ChatGPT desktop app on 14 December 2026. The Mac guide specifies macOS 26 or later. An 18 December update expanded availability beyond Mac. This report analyzes the Mac experience. Launch copy, current Help and the Learn preview describe slightly different stages of rollout. The dated update controls availability claims here. The specific Mac instructions take priority for control behavior. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [P5](https://learn.chatgpt.com/docs/changelog)

|Class|What the person experiences|What this establishes|
|---|---|---|
|C · High [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|Launch from the sidebar, Dock or configured shortcut. The Mac default is Control+Space. A compact panel can be moved to either upper corner.|Activation and a visible control surface can be separate from the app receiving actions.|
|C · High [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P6](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)|Ask for directions to a chart control, then request an edit. The assistant can point or explain and can operate controls.|Guidance and execution are distinct response types. They may share the same policy.|
|C · High [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|Talk or type, including a correction while work is underway. The system can begin before speech ends.|The interface admits incremental instructions and updates during execution.|
|O · High within preview [P3](https://learn.chatgpt.com/docs/features/skydive)|The official walkthrough presents an activation button, microphone and waveform. Its configuration example shows focus behavior, speed and a memory reset control.|Visible UI affordances. The preview does not inspect the reader's computer or establish the corresponding storage behavior.|
|C · High [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|Mute the mic, take the pointer, stop a task, minimize the Mac panel or quit. Some work may continue during temporary takeover.|Listening, visibility, active work and application lifetime can vary independently.|

### 1.3 What kinds of evidence carry weight

**CONFIRMED · High.** OpenAI's launch account establishes the live media behavior. The safety appendix establishes the model and the intervention order. Help records cases where shortcuts and manual takeover act differently depending on focus. These are stronger than assumptions drawn from a promotional clip. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**INFERRED · Medium.** Several reports refer to ChatGPT build 26.1212.21740 and Skydive 26.1213.1002518. One static inventory identifies loaded framework paths, a second describes bundle contents, and a user report attributes stream registrations to the app. Agreement about one release increases confidence in component presence. Some accounts may share sources. Shipping a framework, initializing it, using it for a live task and using it for every task are four different claims. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E2](https://github.com/openai/codex/issues/68242) [E3](https://github.com/openai/codex/issues/68883) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)

**UNKNOWN.** No private source, authenticated session trace, captured media, model weights, production prompt or device trial supplied evidence for this report. Neither GitHub issue authors nor competing implementations speak for OpenAI. The two official videos were identified, but the available web reader did not expose their complete moving frames. Secondary readings of the footage are labeled separately. [P7](https://www.youtube.com/watch?v=suIHOhNhgao) [P8](https://www.youtube.com/watch?v=PTuBIC_1tmc) [E9](https://orfloat.com/notes/openai-skydive/) [E10](https://francescosalafia.com/blogs/chatgpt-skydive-how-it-works)

## 2. System architecture

### 2.1 The strongest defensible decomposition

**INFERRED · High for roles, medium for placement.** Think of the Mac as the place where pixels originate, permission is granted and the user's desktop changes. A remote service is the likely home of the main model. The essential connection is bidirectional. New evidence travels toward the decision maker while instructions, guidance and control decisions travel back. The two directions need not operate in lockstep. OpenAI discusses sending video, optimizing inference, connecting the model to the computer and metering active sessions. It does not publish the deployment layout. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [E5](https://github.com/openai/codex/issues/68518)

#### Diagram 1 · High-level system

```mermaid
flowchart LR
  U["C · User"] -->|speech or text| C["C · Skydive session"]
  D["C · Mac desktop"] -->|live video| C
  C --> M["C · GPT-6.1 Terra"]
  M --> S["C · Real-time safeguards"]
  S -->|allowed action| A["I · Local action dispatch"]
  S -->|guidance| V["C · Text and drawings"]
  S -->|intervention| B["C · Block or review"]
  A --> D
  V --> U
  B --> U
  U -->|take over or stop| A
  U -->|change direction| C
```

### 2.2 Component responsibilities and alternatives

|Function|Location and confidence|Evidence, interaction and alternative|
|---|---|---|
|Start and configuration|C · High for Mac UX, I · Medium for helper boundary|ChatGPT launches Skydive. A reported native bundle and separate helper suggest split lifecycles. A helper might handle launch or hotkeys only. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E3](https://github.com/openai/codex/issues/68883) [E4](https://github.com/openai/codex/issues/68776)|
|Screen and microphone acquisition|I · High for local acquisition|macOS permission gates and live input require an authorized source on the device. A system service may perform capture on behalf of the app. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A1](https://developer.apple.com/videos/play/wwdc2022/10156/)|
|Preprocessing and transmission|I · Medium|Media preparation close to capture saves copies and bandwidth. An alternative sends a larger image to a service that crops or resamples later. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/)|
|Intent, interpretation and proposed actions|C · High for Terra, I · High for primarily remote inference|The appendix names Terra. Connection-dependent usage and sending images support server inference. Local preprocessing or auxiliary inference remains possible. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [E5](https://github.com/openai/codex/issues/68518)|
|Safety decision|C · High for ordering, U for exact placement|Fast detection and escalation can intervene before output. Central checks can coexist with local input restrictions. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|Input and overlays|I · High for final Mac effects, U for command interface|The Mac must eventually deliver control or display graphics. A compact semantic instruction or a sequence of low-level events could reach the client. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services)|
|Continuity, preference and usage state|C · High for exposed behavior, I · Medium for split state|Settings survive beyond an individual action. Usage notices and pauses depend on shared allowance. A session can be resumed from server state, local state or both. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|

#### Diagram 2 · Low-level component view

```mermaid
flowchart TB
  subgraph Device["Mac · inferred component boundaries"]
    Host["C · ChatGPT launcher"] --> App["I · Native Skydive process"]
    Helper["I · Helper process"] -.-> App
    App --> Grants["C · macOS grants"]
    Grants --> Video["I · Capture callback and surfaces"]
    Grants --> Audio["I · Microphone sample producer"]
    App --> Keys["C · Typed input and controls"]
    Video --> Prep["I · Select, transform and encode"]
    Prep --> Link["I · Session transport"]
    Audio --> Link
    Keys --> Link
    Input["C · Physical input"] --> Arb["I · Input arbitration"]
    Arb --> Dispatch["I · Mouse and keyboard delivery"]
    App --> Layer["C · Guidance overlay"]
  end
  subgraph Service["Likely service functions"]
    Align["I · Time and context association"] --> Model["C · Terra"]
    Model --> Gate["C · Synchronous monitors"]
    Gate --> Result["I · Allowed result routing"]
  end
  Link --> Align
  Result --> Arb
  Result --> Layer
  Dispatch -->|changed desktop| Video
  Arb -.->|possible result or rejection| Link
```

**INFERRED · Medium.** A launch helper surviving a closed panel explains why a shortcut could remain available. It does not establish continuous screen capture after Stop. A separate window or OS-registered shortcut could provide the same user experience without a long-running capture process. A Mac refresh report lists a helper and another describes its update lifecycle. Neither locates the capture callback in a particular process. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E3](https://github.com/openai/codex/issues/68883) [E4](https://github.com/openai/codex/issues/68776)

#### Diagram 3 · Client, service and state boundaries

```mermaid
flowchart LR
  subgraph Mac["Mac · local effects"]
    OS["C · Screen, mic and applications"]
    UI["C · Panel and user controls"]
    End["I · Session endpoint"]
    OS --> End
    UI --> End
  end
  subgraph Remote["Remote placement inferred"]
    Session["I · Session coordination"]
    Reason["C · Model-based computer use"]
    Review["C · Safety decision"]
    Meter["C · Shared usage accounting"]
    Session --> Reason --> Review
    Session <--> Meter
  end
  End -->|live media and typed goals| Session
  Review -->|authorized response or block| End
  End -->|input| OS
  End -->|status or annotation| UI
  Session -.-> Policy["U · Persistence and regional routing"]
```

**UNKNOWN.** Number of servers, model replicas, location of GPU kernels, edge routing, transport termination, process-to-process message format, ownership of task queues and failure policy after disconnect. A connection failure report supports the existence of a session dependency. It cannot distinguish failed authentication, network setup, quota checks or inference unavailability. [E5](https://github.com/openai/codex/issues/68518) [E11](https://github.com/openai/codex/issues/68254)

## 3. Live screen monitoring

### 3.1 What continuous means

**CONFIRMED · High.** OpenAI contrasts an older cycle, in which a model requests a screenshot, decides, acts and asks for another image, with Skydive sending desktop video during actions. The same engineering section describes streaming images into inference. Both descriptions fit together. Digital video conveys a succession of images. The significant change is **who initiates the next observation and whether acquisition must wait for the previous action**. The strongest mode-specific statement on Learn concerns voice. The exact media cadence for silent, typed, minimized and paused sessions is unknown. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)

|Dimension|Request-driven screenshot baseline|What the Skydive evidence supports|
|---|---|---|
|Trigger|An explicit image request at a step boundary. [P13](https://openai.com/index/computer-using-agent/) [P14](https://developers.openai.com/api/docs/guides/tools-computer-use)|C · High. Screen evidence continues arriving during execution. [P1](https://openai.com/index/meet-skydive/)|
|Observation gap|In a strictly serial loop, changes between samples may be absent from both surrounding images.|I · High. Overlap can preserve an intermediate popup or movement. Sampling or transport can still hide it. [P1](https://openai.com/index/meet-skydive/) [R5](https://arxiv.org/abs/2406.11816)|
|Feedback delay|A new request, capture and transfer may begin only after action completion.|I · High. A newer image can already be in transit when the next decision is needed. The effect itself must still happen first. [P1](https://openai.com/index/meet-skydive/)|
|Work on an idle screen|A stopped request loop does little new capture work.|U. A session could reuse the prior image, emit changes, refresh occasionally or continue encoding. Background listening alone proves no visual cadence. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/)|
|Action timing|Successive screenshots provide ordered snapshots. Timing may also be supplied separately.|C · High. OpenAI reports improved temporal awareness. U for the representation of elapsed time. [P1](https://openai.com/index/meet-skydive/)|
|What reaches the model|Still-image input in the comparison loop.|C · High for a continuing visual feed. U for compressed video, sampled decoded images, embeddings or a mixture at each internal boundary. [P1](https://openai.com/index/meet-skydive/) [P12](https://developers.openai.com/api/docs/models/gpt-6.1-terra)|

**INFERRED · High.** A screenshot API could be polled asynchronously to produce a time series. A video stream could be decoded sparsely. The distinction cannot be reduced to a file extension, a claim of zero screenshots or a claim that individual frames have disappeared. A continuously open connection alone also establishes little about perception. [P1](https://openai.com/index/meet-skydive/) [A1](https://developer.apple.com/videos/play/wwdc2022/10156/) [R5](https://arxiv.org/abs/2406.11816)

**CONFIRMED · High for the comparison alone.** OpenAI's public CUA repository describes a desktop example returning screenshots and a browser example using a persistent runtime. Such a runtime can perform multiple operations before returning observations. That is another way to reduce round trips. The repository distinguishes those examples from OpenAI product runtimes. Nothing in the sample identifies the code in Skydive. [P15](https://github.com/openai/openai-cua-sample-app)

### 3.2 The Mac capture path

**INFERRED · Medium–high for use in at least one release.** The strongest named candidate is **ScreenCaptureKit**. A published Mac build inventory reports a corresponding binary load path. A separate issue on that release reports stream-manager registrations during a recording permission problem. Together they support both linkage and a possible runtime path. The issue involved DisplayLink and abnormal behavior. Its stream registrations measure attempted stream creation, never the number of frames delivered per second. A permission check or preview stream might also initialize the framework. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E2](https://github.com/openai/codex/issues/68242)

**CONFIRMED · High for platform capability.** Apple's talks describe a content filter selecting windows, applications or displays, a configuration controlling output, and stream callbacks that deliver sample buffers. GPU-backed surfaces can be shared with other processing stages. Output dimensions, format and minimum frame interval can be changed during a stream. These features explain why the framework fits the evidence. No Skydive setting follows from an Apple default. [A1](https://developer.apple.com/videos/play/wwdc2022/10156/) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [A3](https://developer.apple.com/videos/play/wwdc2024/10088/)

#### Diagram 4 · Live desktop video

```mermaid
flowchart TB
  Pixels["C · Changing desktop"] --> Auth["C · Screen recording authorization"]
  Auth --> Cap["I · ScreenCaptureKit stream"]
  Cap --> Frame["I · Time-stamped samples in reusable surfaces"]
  Frame --> Map["I · Choose display geometry and resolution"]
  Map --> Change{"I · New visual evidence?"}
  Change -->|significant or refresh| Enc["I · Compression or video encoding"]
  Change -->|redundant| Skip["I · Delay or skip visual update"]
  Skip -.-> Frame
  Enc --> Net["C · Live video sent during actions"]
  Net --> Rec["I · Receive and select temporal evidence"]
  Rec --> Model["C · Model has continuing visual input"]
  Model --> Act["C · Checked desktop action"]
  Act --> Pixels
  Rec -.-> Age["U · Actual selection rate and age policy"]
  Act -.->|overlap with capture| Cap
```

**INFERRED · Medium.** A sample can be thought of as a picture plus the information needed to understand where and when it came from. A display identity, a capture time, a source rectangle and a mapping into the displayed picture would make that picture usable for pointing. Some metadata could remain entirely on the Mac. Core Graphics display streams and AVFoundation screen input are historical alternatives. Apple directs modern screen capture toward ScreenCaptureKit. There is no comparable product-specific evidence here for those older paths. [A1](https://developer.apple.com/videos/play/wwdc2022/10156/) [A4](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo) [A5](https://developer.apple.com/documentation/avfoundation/avcapturescreeninput) [A6](https://developer.apple.com/documentation/coregraphics/cgdisplaystream) [E1](https://valen-team.github.io/open-skydive/reference/observations/)

### 3.3 Five different rates

**INFERRED · High as an analytical distinction.** For a window that is scrolling, the stages below do different work. Their rates need not match. None has a public Skydive value. [P1](https://openai.com/index/meet-skydive/) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [R5](https://arxiv.org/abs/2406.11816)

|Rate|What it counts|Why a different number can follow|
|---|---|---|
|Display presentation|Compositions presented by the Mac|Identical desktop states add little information.|
|Capture delivery|Samples delivered to the client|A minimum interval, a static screen or unavailable buffers can suppress delivery.|
|Encoded transmission|Images represented on the network|Bitrate adaptation, encoder decisions and losses alter temporal detail.|
|Visual inference|Updates actually used to condition decisions|A decoder might select frames or aggregate features. New actions may refer to older evidence.|
|Action commitment|Inputs cleared for execution|Safety review, pointer pacing, target readiness and the user's interventions constrain output.|

**CONFIRMED only for a separate service.** OpenAI documents forwarding a subset of shared video frames to a delegated model. It illustrates why a live media connection gives no count of visual inference steps. It supplies no Skydive sampling rule. [P16](https://developers.openai.com/api/docs/guides/live-delegation)

### 3.4 Buffering, change detection and overload

**CONFIRMED · High for macOS.** Apple explains that the capture producer can render a subsequent frame while a consumer still holds an earlier surface. Increasing the available pool can improve throughput and consume more memory. If processing falls behind, queued frames become old and retaining all surfaces can stall capture. Apple's frame metadata includes display timing and changed rectangles. [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [A4](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo)

**INFERRED · Medium for the problem, low for the selected mechanism.** A consumer that processes old work in strict arrival order can become less current the longer it runs. Several compatible explanations exist.

|Possible mechanism|What it improves|What it can lose|
|---|---|---|
|Process the newest complete sample when a consumer becomes free|Bounds the buildup of old pictures before processing|A brief dialog that appears and closes between selected samples|
|Forward changes or selected regions|Avoids recomputing a static background|A small unchecked box outside the chosen area, or context needed to interpret a menu|
|Reduce frame frequency on still content and raise it during movement|Trades desktop motion detail for lower steady-state load|The first moments of an unexpected transition|
|Keep ordered recent history and occasionally refresh the full view|Supports comparison across time and recovery after a lost update|Memory, compute and delayed decisions if history grows without bounds|
|Keep full visual cadence and let the encoder suppress repeated content|Avoids a separate change detector|Encoding work continues. Downstream inference may still see redundant images.|

**INFERRED · High as a constraint.** Dropping an unencoded source picture and dropping a compressed picture are different. Inter-frame coding can make later images depend on earlier ones. Incomplete decoding can leave text smeared or out of date even if the newest packet has arrived. The actual encoder, recovery point policy, bitrate controller and handling of dropped input are **UNKNOWN**. [A7](https://developer.apple.com/videos/play/wwdc2021/10158/) [T4](https://www.rfc-editor.org/rfc/rfc3550)

### 3.5 Compression, GPU and resolution

**INFERRED · Medium.** A screen contains static fine text, abrupt window changes and occasional large moving areas. Spatial compression saves bytes within an image. Temporal coding reuses earlier content. The latter can reduce traffic on stationary desktops, yet excessive quantization or downscaling can turn adjacent icons into the same shape. Long encoder lookahead may improve compression at the expense of acting on old content. Apple describes a low-delay hardware path using VideoToolbox. Third-party reports identify H.264, but they do not establish which encoder ran, its profile, bitrate, color format or hardware usage. [A7](https://developer.apple.com/videos/play/wwdc2021/10158/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)

**INFERRED · High for the trade-off, U for product values.** Uncompressed traffic scales with pixel width × height × bytes per pixel × delivered images per second. Temporary surface memory scales with row stride × height × live surfaces. A smaller output can reduce transfer and visual processing together. It increases the effective size of a one-pixel positioning error on the original display. Network bytes and model image tokens can change independently. A temporally compressed static screen can decode to a full-resolution image.

**UNKNOWN.** Whether a crop of the focused control is sent at higher detail, whether multiple resolutions are fused, whether text regions receive special treatment, whether Metal preprocesses images or whether the model receives native display pixels. Shader files reported in the bundle support graphical rendering more directly than they support neural inference or video encoding. [E3](https://github.com/openai/codex/issues/68883) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A8](https://developer.apple.com/documentation/metal)

### 3.6 Display changes, cursor and time

**INFERRED · Low to medium.** OpenAI's desktop-wide description leaves the mapping of multiple physical displays unspecified. One static report describes a larger cursor-associated display with smaller views of other displays and rejection of mismatched input after a switch. That is a plausible reconstruction of one build. Alternatives include a single focused display, independent streams, or a composite with a different layout. No authoritative source here specifies behavior when a monitor is added, rotated, mirrored or removed, or when the user changes Spaces. [P1](https://openai.com/index/meet-skydive/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A16](https://developer.apple.com/documentation/appkit/nsscreen)

**INFERRED · High for geometry.** Conceptually, a point in a visual representation has to be related to an original display. It can be offset by cropping, rescaled, letterboxed, rotated and translated into display coordinates. Retina backing pixels and logical points can differ. A previous frame can depict a different mapping even if its width and height are unchanged. A display change can therefore invalidate an otherwise correct prediction. The remedy could be re-observation, local translation of a still-valid semantic target, or suppression of obsolete input. Which cases Skydive covers is unknown. [A16](https://developer.apple.com/documentation/appkit/nsscreen) [E7](https://gaocegege.com/Blog/genai/codex-skydive)

**INFERRED · Medium.** The cursor could be in the captured picture, described as metadata, or rendered separately. Apple exposes cursor inclusion and window filtering. An overlay captured into the next image can obscure its own target. Excluding the overlay avoids that, yet a user saying “the one you circled” then requires retained knowledge of where the drawing was. No source establishes how Skydive handles that trade-off. [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [P3](https://learn.chatgpt.com/docs/features/skydive) [E1](https://valen-team.github.io/open-skydive/reference/observations/)

### 3.7 Awareness over time

**CONFIRMED · High.** OpenAI attributes improved understanding of elapsed time to the streaming change. It does not document how time is encoded. [P1](https://openai.com/index/meet-skydive/)

**INFERRED · Medium.** Seeing a button become disabled and later available can distinguish processing from failure. Seeing a menu in motion can distinguish an intermediate view from a stable target. Evidence could consist of ordered images, time tags, summaries of transitions, actions correlated with later frames, or an integrated learned temporal representation. An unchanged image can represent a completed task, a pending operation or a frozen stream. Frame freshness and evidence of application progress are distinct. Event-based video research illustrates the tension between retaining important transitions and discarding redundancy. [R5](https://arxiv.org/abs/2406.11816) [R6](https://arxiv.org/abs/2601.15655)

## 4. Communication and concurrency

### 4.1 Media, control and session traffic

|Path|Support|What may cross it and what remains open|
|---|---|---|
|Desktop and microphone toward inference|C · High [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|Screen information continues during actions. Speech reaches the model as audio tokens. Codec bytes on a network and tokens within inference are different representations.|
|Responses toward the Mac|I · High [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|The client must receive information sufficient to perform an action or render guidance if inference is remote. It could receive points, short input sequences, semantic goals or partial responses.|
|Results and human feedback|C · High for feedback, I · Medium for explicit status [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|Later desktop video is one feedback channel. Explicit success, rejection or interruption messages would give finer attribution. Their format and guarantees are unknown.|
|Session control|C · High for visible transitions, I · Medium for negotiation [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E5](https://github.com/openai/codex/issues/68518) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|Connection establishment, settings, usage checks and a paused draft imply session coordination. A control channel could be shared with the media connection or separate.|
|Preconnection or reuse|I · Low [E7](https://gaocegege.com/Blog/genai/codex-skydive)|A static account suggests reducing connection setup work before a task. Other explanations include a warm process or server-side session reuse. None establishes media capture before activation.|

**INFERRED · Medium–high.** A WebRTC connection is supported by reports of a LiveKitWebRTC framework, a matching framework project and descriptions of media and control traffic. WebRTC can carry audio, video and data. The name of the library alone provides no basis for concluding that LiveKit Cloud, a particular signaling framework or a specific server operates the session. Two analyses associate H.264 and Opus with the client. Negotiation on a particular session, alternate codecs and fallback transports are **UNKNOWN**. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E3](https://github.com/openai/codex/issues/68883) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md) [T1](https://github.com/livekit/webrtc-xcframework) [T2](https://www.w3.org/TR/webrtc/) [T3](https://www.rfc-editor.org/rfc/rfc8831)

**INFERRED · Low for alternatives.** WebSockets provide ordered messages over a reliable connection. They could carry control or signaling, but there is insufficient product evidence to assign them that role. Requiring all large media and urgent controls to drain through a single ordered byte stream can delay later traffic when earlier bytes are missing. WebRTC media with a separate data channel is one alternative. A separate logical channel does not guarantee priority over shared network congestion. Exact retransmission, congestion handling and message ordering remain unknown. [T2](https://www.w3.org/TR/webrtc/) [T3](https://www.rfc-editor.org/rfc/rfc8831) [T4](https://www.rfc-editor.org/rfc/rfc3550) [T5](https://www.rfc-editor.org/rfc/rfc6455)

**INFERRED · Low for the build-specific detail.** One external analyst describes returning a capture-time reference with downstream command information and distinguishing parts of a pending operation from readiness or cancellation. If accurate, this would help attribute delay to perception, inference or dispatch. It would also permit an operation to be related to its original screen view. A timestamp useful for telemetry does not establish that old actions are automatically rejected. A client could instead use locally recorded sequence numbers or a round-trip correlation. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [T4](https://www.rfc-editor.org/rfc/rfc3550)

**INFERRED · High for the timing distinction.** Microphone samples, the display, the network receiver and inference workers need not share one clock. Relative ordering within a stream is easier to establish than exact alignment between streams. A mapping between media clocks and a common time base is one possible solution. Without clock alignment, a server timestamp minus a client timestamp mixes clock offset with network delay. The published response comparisons therefore cannot be divided into measured network and inference times from the available evidence. [T4](https://www.rfc-editor.org/rfc/rfc3550) [P1](https://openai.com/index/meet-skydive/)

### 4.2 What can overlap and what must wait

**INFERRED · High for dependencies.** A new observation does not depend on the previous click finishing. A correction can arrive during a long operation. A check on a particular proposed action does depend on enough of that action being known. Verification of an effect requires evidence causally later than the operation. Different application threads, an event-driven run loop, hardware media engines and remote concurrent processing can all satisfy some of these dependencies. No thread count or scheduling library has been published. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/)

#### Diagram 5 · Concurrent observation and execution

```mermaid
sequenceDiagram
    participant D as C Desktop
    participant V as I Visual stream
    participant U as C User
    participant M as C Model
    participant G as C Safety
    participant A as I Input dispatch
    D->>V: Target visible
    V->>M: Visual evidence
    M->>G: Proposed interaction
    G->>A: Cleared for execution
    par Observation continues
        D->>V: Layout changes
        V->>M: New visual evidence
    and Current input
        A->>D: Movement begins
    and User redirection
        U->>M: Change the destination
        U-->>A: Possible local takeover
    end
    A-->>M: I · Completion or disruption
    D->>V: Resulting state
    V->>M: Later evidence
    M->>G: I · Revised proposal if needed
```

**INFERRED · High as a reasoning test.** Consider four moments for one visual action. The picture is captured, the model selects a control, the check completes, then the application receives input. The time between capture and delivery is the age of that action's visual evidence. A frame arriving after the click may still have been captured before it. Network arrival order alone cannot show that the click worked. A state transition after delivery strengthens the case, although an independent human action could also explain it. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [T4](https://www.rfc-editor.org/rfc/rfc3550)

|Race or overload|Plausible explanation of how it could be handled|Confidence and unresolved alternative|
|---|---|---|
|Frames accumulate while the model is busy|A bounded queue, replacement of older pending visual samples, or a slower producer|I · Medium for pressure, low for policy. Encoder adaptation may carry the burden. [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [R6](https://arxiv.org/abs/2601.15655)|
|New instructions arrive while an old action waits for approval|Associate actions with the instruction active at generation and invalidate superseded work|I · Low. Interrupting one continuous decoder or re-evaluating pending actions could look the same. [P3](https://learn.chatgpt.com/docs/features/skydive) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|Pointer moves after target selection|A local observer gives priority to physical input, suppresses later commands and alerts the service|I · Medium. Temporary takeover is documented. Precise suppression and acknowledgement are not. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|A display switches while a click is in transit|Tie the pending click to the display configuration that produced its target|I · Low to medium. One report describes such a guard. It cannot prevent every layout change within the same display. [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|A network reply is delayed or repeated|Associate a result with the operation that elicited it, or rely on the latest screen|U for deduplication, queue depth and exactly-once effects. A missing acknowledgement does not establish failure. [E5](https://github.com/openai/codex/issues/68518) [T3](https://www.rfc-editor.org/rfc/rfc8831)|
|A spoken instruction refers to a moving object|Align audio with recent pictures, pointer context or semantic state|I · Medium for association, low for method. Transport timestamps alone cannot identify a referent. [P1](https://openai.com/index/meet-skydive/) [T4](https://www.rfc-editor.org/rfc/rfc3550)|

**INFERRED · High.** Video tolerates dropping some old evidence. Ordered keyboard characters tolerate far less reordering. A user's Stop has a different urgency from either. A streaming system can overlap slow work while still serializing changes to shared foreground focus. Simultaneous observation and action do not imply simultaneous unrestricted control of multiple applications. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [T3](https://www.rfc-editor.org/rfc/rfc8831)

## 5. Multimodal model

### 5.1 Identity and input modalities

**CONFIRMED · High.** The announcement identifies the GPT-6 family and names GPT-6.1 Terra in performance comparisons. Section 10.1 of the safety appendix explicitly identifies Terra as the model Skydive uses. This is stronger evidence than its presence in a benchmark. The appendix distinguishes the same model operating in different harnesses. Here a *harness* means the surrounding machinery that supplies observations, interprets outputs, provides actions and applies oversight. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**CONFIRMED · High for the distinction.** The public Terra model page advertises text input and output and image input. It lists audio and video as unsupported on that public model surface. The Skydive product account explicitly describes streamed video and direct audio tokens. These statements concern different interfaces. Public API fields neither describe all private product inputs nor establish that a public Terra request can reproduce the Skydive session. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [P12](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

|Question|Most defensible conclusion|Alternative or missing link|
|---|---|---|
|One model or several?|C · High. Terra is central and the safety pipeline has additional probes and a second reasoning stage. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|U. No proof that one neural network performs every perception, interpretation, speech and control function. A protection system is not necessarily a second task agent.|
|Where does audio become tokens?|C · High that speech reaches the model as audio tokens. [P1](https://openai.com/index/meet-skydive/)|U. The tokenizer might run in the client, at media ingress or in a model front end. A transcript might also be produced.|
|How is the screen encoded?|I · Medium. Screen content must become input representations supporting layout and change. [P1](https://openai.com/index/meet-skydive/) [P11](https://openai.com/index/introducing-gpt-6-1-terra/) [R5](https://arxiv.org/abs/2406.11816)|U. Image patches, learned embeddings, selected frames and temporally compressed features all fit. Codec blocks are not evidence of model token boundaries.|
|How is a pointing decision represented?|I · High that the system grounds an instruction in a specific location or control. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|U. A coordinate, a distribution over points, an element identifier or a relative target resolved by the client could all work. [R4](https://arxiv.org/abs/2501.12326)|
|How is a running response updated?|I · Medium. Later evidence can redirect the next output while earlier work is underway. [P3](https://learn.chatgpt.com/docs/features/skydive)|U. One streaming inference context, successive inference calls with updated state and a separate interrupt handler can produce similar behavior.|
|Which model serves each mode?|C · High for the named launch model. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|U. Snapshot identifiers, fallback routing, separate voice components and the difference between speed modes below the UI are undisclosed.|

#### Diagram 6 · Multimodal inference

```mermaid
flowchart LR
  V["C · Desktop video"] --> VE["I · Visual representation"]
  AU["C · Microphone stream"] --> AT["C · Audio tokens at model input"]
  TXT["C · Typed request"] --> F["I · Associate modalities and intent"]
  VE --> F
  AT --> F
  CTX["I · Prior actions, focus and goal"] --> F
  AX["U · Accessibility features reaching model"] -.-> F
  F --> M["C · GPT-6.1 Terra"]
  M --> O["I · Proposed next output"]
  O --> S["C · Synchronous review"]
  S --> A["C · Desktop interaction"]
  S --> G["C · Text or graphical guidance"]
  A -.-> CTX
```

**INFERRED · Medium.** If the user says “move that to the right” while pointing, the system has to connect an instruction, a candidate object, the location at the relevant time and an intended direction. The reference might be resolved visually, by the last object manipulated, or through application semantics. These signals could be fused within a model or assembled before inference. Identical visible actions do not distinguish early fusion of modality representations from later fusion of separate interpretations. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive) [R4](https://arxiv.org/abs/2501.12326) [R5](https://arxiv.org/abs/2406.11816)

**INFERRED · Medium.** Native speech input could preserve information lost in a completed transcript, such as the hesitation before a correction. For the instruction “move that ... actually leave it there,” a model can start predicting a movement before the final words reverse it. An inference system can condition later output on those words, while the executor still needs to handle any physical input already underway. This is why a model-level change of intent and an operating-system interruption are separate events. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [R7](https://arxiv.org/abs/2410.00037)

### 5.2 Training and optimization

**CONFIRMED · High at family level.** The Terra card links its data and training types to GPT-6 Astra. The Astra training section describes filtered training data and reinforcement learning for reasoning. OpenAI's earlier Computer-Using Agent publication describes learning to act through visual interfaces. That earlier work establishes research lineage and a possible learning problem. It does not disclose a Skydive training recipe. [P9](https://deploymentsafety.openai.com/gpt-6-1-terra/capabilities-assessment) [P10](https://deploymentsafety.openai.com/gpt-6-astra/model-data-and-training) [P13](https://openai.com/index/computer-using-agent/)

**INFERRED · Low for any one mechanism.** A model could learn a relation between an instruction, successive screens and successful input through action demonstrations, outcome feedback, corrective trajectories or combinations of these. The UI-TARS paper gives a concrete research example of a visual agent learning GUI behavior. Streaming video research studies when to respond to changing input. Neither identifies Skydive training data. [R4](https://arxiv.org/abs/2501.12326) [R5](https://arxiv.org/abs/2406.11816)

**UNKNOWN.** Number of parameters, attention architecture, visual patch size, input resolution, audio codebooks, temporal memory window, training simulators, action vocabulary, special-purpose heads, reward design, distillation, quantization, batching and serving hardware. Public evidence does not establish that every transition runs a complete new forward pass or that there is one uninterrupted generation for the entire task. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [P9](https://deploymentsafety.openai.com/gpt-6-1-terra/capabilities-assessment)

## 6. Screen understanding and grounding

**CONFIRMED · High.** Skydive can use visible screen content to point, draw, click, type, scroll and navigate. **Visual grounding** is the link between a description such as “the legend on this chart” and the thing on the current screen. The live feed establishes a visual input path. It does not establish that vision is the only source. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)

|Perceptual problem|Plausible signal and interpretation|Status, alternative and failure case|
|---|---|---|
|Read labels, values and headings|Visual recognition of glyphs in context, perhaps supported by structured text|I · High for functional reading. U for separate OCR. Small fonts, truncation and similar characters can confound visual reading. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P11](https://openai.com/index/introducing-gpt-6-1-terra/)|
|Identify icons and buttons|Shape, neighboring labels, toolbar position, hover state or semantic role|I · Medium. A learned visual representation could locate the control directly. A dedicated detector is unverified. An icon can have different meanings in different apps. [P3](https://learn.chatgpt.com/docs/features/skydive) [R4](https://arxiv.org/abs/2501.12326)|
|Localize the control|Estimate an interior point or candidate region, then account for scaling and display origin|I · High for localization, U for bounding boxes. A clickable center may be wrong for a split button. [P1](https://openai.com/index/meet-skydive/) [A16](https://developer.apple.com/documentation/appkit/nsscreen)|
|Recognize app and active window|Window chrome, title, focused field, menu bar or frontmost application metadata|I · Medium. macOS exposes application state, but pixel recognition may suffice. Foreground application and intended window can differ. [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A11](https://developer.apple.com/documentation/appkit/nsworkspace) [E6](https://github.com/openai/codex/issues/68164)|
|Track selection and pointer|Successive frames, input history, cursor image or local pointer state|I · Medium. A hover change can be mistaken for selection. A separately rendered cursor can lag or be absent from the captured picture. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|Represent current semantic state|A compact task-specific description of the app, selected object, editable values, modal dialogs and permitted actions|I · Low for a distinct structure. The same facts may be implicit in attention over recent observations. [R4](https://arxiv.org/abs/2501.12326) [R5](https://arxiv.org/abs/2406.11816)|
|Identify the meaning of a change|Compare a later view against the expected result and the earlier view|I · Medium. A pixel delta only proves visual change. It could be an animation or notification unrelated to the intended effect. [P1](https://openai.com/index/meet-skydive/) [R1](https://arxiv.org/abs/2404.07972)|

### 6.1 Pixel-based, accessibility-based or hybrid

**CONFIRMED · High.** The product receives visual information. An explanation in which the documented system obtains no screen pixels is inconsistent with OpenAI's live video account. Mac setup separately asks for control authorization. Apple explains that accessibility objects can expose positions, relationships and available actions. **Permission to control the Mac does not identify the data supplied to the model.** [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A19](https://support.apple.com/en-ie/guide/mac-help/mh43185/27/mac/27)

**INFERRED · Low to medium.** A third-party static analysis describes compressed accessibility information and changes to that information. This gives a hybrid interpretation some specific support. There is no independent evidence here of which accessibility data is included in ordinary model requests. Shared components might serve another feature, permission guidance, local focus checks or only certain apps. The strongest conclusion is **visually informed interaction with a possible structured accessibility supplement**. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A9](https://developer.apple.com/documentation/applicationservices/axuielement)

### 6.2 A grounding example

**INFERRED · Medium, illustrative.** Two windows display a Save control. The instruction refers to the report just edited. Reading the word “Save” alone leaves two candidates. The preceding edit, title bar, active sheet, selection and position of the button within that sheet can disambiguate them. If a confirmation panel appears between localization and input, the earlier point may now select a different control. A fresh view or a local semantic check could catch that. An on-screen button changing color only establishes a response to interaction. A new filename, disappearance of an unsaved marker and a subsequent visible document can provide stronger, still imperfect evidence of persistence. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [R1](https://arxiv.org/abs/2404.07972)

## 7. Reasoning and recovery

### 7.1 What the behavior demands

**INFERRED · High for the functions.** Multi-step work requires maintaining a relationship between the requested result and the state of the current application. In plain terms, the question changes from “what does the user want?” to “what is still missing?” A model can answer that question repeatedly without storing an explicit list of steps. The following are analytical functions. There is no evidence of one dedicated module per row. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P6](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)

|Function|Information used|How an alternative explanation could fit|
|---|---|---|
|Intent and goal extraction|Request, corrections, referents and custom preferences|The current instruction can condition the model directly without a separate classifier.|
|Task decomposition|Required intermediate states and their ordering|A written plan, a hierarchy of goals or a sequence of reactive choices can produce the same visible order.|
|Action selection|Current view, target confidence, prior result and available control|A model can predict a specific input or a higher-level operation. The public computer-use tool format cannot be attributed to Skydive. [P14](https://developers.openai.com/api/docs/guides/tools-computer-use)|
|Progress tracking|Changes that move the task closer to completion|An implicit model judgment could replace an explicit state machine.|
|Replanning|New user directions, changed screen, failed attempt or unexpected modal|A replacement task representation or incremental context update could invalidate the old intention.|
|Completion|Evidence satisfying the current request, or an honest account of a blocker|An explicit final-state verifier is unconfirmed. An agent can mistakenly equate the last action with success.|

#### Diagram 7 · Autonomous reasoning loop

```mermaid
flowchart TD
  Request["C · User instruction"] --> Goal["I · Interpret current goal"]
  Screen["C · Continuing screen evidence"] --> Assess["I · Compare goal and visible state"]
  Goal --> Assess
  Assess --> Done{"I · Sufficient evidence?"}
  Done -->|yes| Finish["I · End or explain outcome"]
  Done -->|missing| Choice["I · Select next action or ask"]
  Choice --> Guard["C · Safety monitoring"]
  Guard -->|allowed| Act["C · Act in application"]
  Guard -->|blocked| Halt["C · Withhold or pause"]
  Act --> Screen
  Update["C · User correction"] --> Goal
  Update -.->|may invalidate| Choice
```

### 7.2 Which architecture does this resemble?

All rows are **INFERRED** assessments of compatibility. The proprietary architecture remains undisclosed. Confidence rates the fit of the explanation to the behavior. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [R3](https://arxiv.org/abs/2210.03629) [R4](https://arxiv.org/abs/2501.12326)

|Candidate|Fit|What it explains and what the evidence cannot distinguish|
|---|---|---|
|ReAct-style reasoning and action|High as an analogy|Observations influence the next action. No evidence of a textual reasoning trace or a strict turn alternation.|
|Planner and executor|Medium|A service can choose work while a local component applies input. That split does not imply an explicit planning model or persistent plan.|
|Event-driven control|High at the interface|Speech, physical events, model output and visual changes arrive independently. The scheduler could equally use periodic polling.|
|Hierarchical planning|Medium|A cross-app objective naturally contains subtasks. Implicit priorities are enough to reproduce the same order.|
|State machine|High for lifecycle, low for cognition|Connecting, active, muted, paused and stopped are externally distinguishable. The underlying implementation may use several independent flags.|
|End-to-end multimodal prediction|Medium|A model can predict inputs from perception and instructions. Additional safety logic is documented even if the main policy is end to end.|
|Single task agent|Medium|One named task model and an evolving objective suffice. There could still be specialized preprocessors or verifiers.|
|Multiple cooperating task agents|Low|A supervisory safety system exists. Evidence for separate browser, file, planning or research agents is absent.|

### 7.3 What verification would require

**INFERRED · High as a distinction.** An instruction can reach an app and still fail to achieve the goal. An application may ignore a keystroke, a form may reject a value, or an export may fail after the window disappears. Verification must refer to the requested effect. A model that can see the result has an opportunity to verify it. That is weaker evidence than an enforced check after each operation. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [R1](https://arxiv.org/abs/2404.07972)

#### Diagram 8 · Error recognition and recovery

```mermaid
flowchart TD
  A["C · Action and subsequent video"] --> B{"I · Expected effect visible?"}
  B -->|yes| C["I · Advance or finish"]
  B -->|unclear| D{"I · Cause of uncertainty"}
  D -->|render pending| E["I · Observe later evidence"]
  D -->|wrong focus or dialog| F["I · Reinterpret context"]
  D -->|possibly irreversible effect| H["I · Seek stronger evidence or ask"]
  D -->|safety refusal| K["C · Intervention can block"]
  E --> B
  F --> J["I · Revised proposal"]
  J --> G["C · Safety check"]
  G -->|allowed| A
  H --> L["U · Actual escalation policy"]
```

**UNKNOWN.** Retry counts, timeout policies, loop detection, rollback support and when Skydive asks for help. The distinction matters for nonrepeatable operations. An absent “sent” indicator can mean the send failed, confirmation was delayed, or the observation was stale. A second send could duplicate a real-world effect. No source here promises transactional rollback. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

## 8. macOS action execution

### 8.1 From intent to an operating-system effect

**INFERRED · High for the boundary.** Somewhere a decision about an object must turn into an effect in the current application. A visual point could be mapped into a desktop location and delivered as input. An accessibility object could instead expose a semantic action. A user sees a menu open in both cases. One artifact report suggests Quartz-based and other pointer paths, but there is no authoritative per-action mapping. [P1](https://openai.com/index/meet-skydive/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services)

|Interaction|Product evidence|Candidate Mac mechanism and uncertainty|
|---|---|---|
|Pointer motion and clicks|C · High. Visible cursor, clicking and pacing. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|I · Medium. Quartz events can represent movement and button transitions. An AX action could invoke an exposed control. A rendered cursor may accompany either path. [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|Typing and keyboard shortcuts|C · High for typing and user-facing shortcuts. U for arbitrary generated chords. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|I · Medium. Key events, setting an accessible value or paste could all place text. Keyboard layout, focus and input methods affect what arrives. [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services) [A13](https://developer.apple.com/documentation/appkit/nspasteboard)|
|Scrolling|C · High in the Learn description. [P3](https://learn.chatgpt.com/docs/features/skydive)|I · Medium. Wheel events or an accessible scroll operation. Scrolling momentum can outlast the originating instruction. [A9](https://developer.apple.com/documentation/applicationservices/axuielement) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services)|
|Drag and drop|U as a guaranteed general-purpose primitive|I · Low. A down, movement and release sequence or an application-specific action could accomplish a drag. Movement of the panel by a user does not verify autonomous drag support. [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services)|
|Open or switch applications|C · High for working across apps. U for a dedicated launch tool. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|I · Medium. Visible Dock or Spotlight actions, shortcuts or NSWorkspace could explain the result. Activation does not guarantee the intended window is ready. [A11](https://developer.apple.com/documentation/appkit/nsworkspace)|
|Menus and window focus|I · High for selecting controls, U for implementation|Menu clicks, shortcuts and accessibility actions are observationally similar. A sheet may take focus after prediction. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E6](https://github.com/openai/codex/issues/68164) [A9](https://developer.apple.com/documentation/applicationservices/axuielement)|
|Browser interaction|C · High for desktop interactions and Chromium in selected evaluations. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|U for DOM access, extensions or browser protocol use. A desktop browser can be operated through rendered content alone. A test environment is not a production browser integration.|
|Files, folders and document changes|C · High for a deletion review example. U for general file API access. [P1](https://openai.com/index/meet-skydive/)|Finder or a save dialog, Apple Events to a scriptable app, and Foundation FileManager are different possibilities. Available APIs do not establish a direct file tool. [A12](https://developer.apple.com/documentation/coreservices/apple_events) [A14](https://developer.apple.com/documentation/foundation/filemanager)|
|Clipboard|U for use and retention|NSPasteboard could enable cross-app text transfer. Simulated typing or model-held text could produce the same result. A pasted-looking block is inconclusive. [A13](https://developer.apple.com/documentation/appkit/nspasteboard)|

#### Diagram 9 · Action execution

```mermaid
flowchart LR
  Op["I · Proposed operation"] --> Review["C · Pre-execution safety"]
  Review -->|blocked| No["C · Withhold"]
  Review -->|eligible| Wait["C · Review pause for some actions"]
  Review -->|ordinary| Ready["I · Resolve target and focus"]
  Wait -->|proceed| Ready
  Ready --> Valid{"I · Still current?"}
  Valid -->|no| Back["I · Reassess"]
  Valid -->|yes| Delivery["U · Event, AX or app-specific path"]
  Delivery --> App["C · Desktop effect possible"]
  App --> View["C · Ongoing visual feedback"]
  View --> Verify["I · Judge actual outcome"]
  Human["C · Stop or takeover"] -.-> Ready
  Human -.-> Delivery
```

**INFERRED · Medium.** Movement, button-down, button-up and key transitions have order dependencies. Interrupting a drag or shortcut could leave a held input unless it is released. Static inventory and analysis mention physical-input monitoring and release handling. This supports a local response path, while Help explicitly warns that some actions may continue. A previously delivered click cannot in general be recalled by cancelling later predictions. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

**UNKNOWN.** Scheduling granularity, how many actions can be outstanding, whether movement and typing are emitted incrementally, exact focus protections, whether generated events are tagged, and whether an application acknowledgement is required before the next action. A smooth pointer animation alone cannot resolve these questions. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

## 9. Voice and interruption

### 9.1 What the voice evidence actually establishes

**CONFIRMED · High.** Voice is optional. In voice mode the product hears the microphone and sees live desktop video. The launch description says audio tokens go directly into the model. The user can change direction while Skydive is acting and switch to typed instructions. The Mac shortcut Command+D controls voice versus typing in an active session. Background listening can consume usage even during silence. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)

**INFERRED · High.** The product need not wait for a final, complete textual transcript in order to begin interpreting a request. A stream of partial speech can be useful before the end of a sentence. A parallel transcript remains possible, especially because OpenAI mentions retention of text for flagged cases. This does not identify the speech recognition system or when that transcript is produced. [P1](https://openai.com/index/meet-skydive/)

#### Diagram 10 · Audio processing

```mermaid
flowchart LR
  Mic["C · Optional microphone"] --> Samples["I · Audio buffers and capture time"]
  Samples --> Clean["U · Noise, echo and voice activity processing"]
  Clean --> Ingress["I · Encoded media or acoustic features"]
  Ingress --> Tokens["C · Streaming audio tokens"]
  Tokens --> Context["I · Relate speech, screen and previous goal"]
  Text["C · Typed follow-up"] --> Context
  Screen["C · Live desktop view"] --> Context
  Context --> Model["C · Model can act before speech ends"]
  Model --> Review["C · Safety"]
  Review --> Reply["C · Actions, text and annotations"]
  Speech["U · Synthesized spoken response path"]
  Review -.-> Speech
```

The U block represents optional processing. A direct path without those operations is compatible with current evidence.

|Stage|What is known and why it matters|Confidence and alternative|
|---|---|---|
|Microphone acquisition|An authorized local input is required. macOS supports microphone access in several media frameworks.|C · High for permission. U for AVAudioEngine, ScreenCaptureKit microphone capture or a WebRTC audio device. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A3](https://developer.apple.com/videos/play/wwdc2024/10088/) [A18](https://developer.apple.com/videos/play/wwdc2023/10235/) [T1](https://github.com/livekit/webrtc-xcframework)|
|Voice activity detection|Detecting when speech is present could guide turn boundaries, avoid noise triggers and prioritize a correction.|I · Low for a separate VAD. A learned model might infer pauses and user intent directly. Billing during silence says little about transmitted silence. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [R7](https://arxiv.org/abs/2410.00037)|
|Signal cleanup|Echo suppression, gain control and noise reduction are available on Apple platforms.|C for capability, U for configuration and use. The OS, a media library or inference could supply some processing. [A18](https://developer.apple.com/videos/play/wwdc2023/10235/)|
|Audio encoding and tokenization|Waveform samples, compressed audio packets, speech tokens and written words are different levels. Opus is mentioned in external accounts.|C for audio tokens. I · Medium for Opus in a launch-era path. U for sample rate used by the model, tokenizer and speech-to-text side channel. [P1](https://openai.com/index/meet-skydive/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)|
|Audio and video alignment|A phrase such as “stop there” needs to be related to recent screen changes. A delayed audio block can otherwise refer to an earlier target.|I · Medium. Time tags or ordering in a shared context could help. RTP clocks can relate streams, but cannot prove cognitive alignment. [T4](https://www.rfc-editor.org/rfc/rfc3550) [P1](https://openai.com/index/meet-skydive/)|
|Speech output and full duplex|Listening while clicking is documented. Published response examples specifically establish text, pointers and drawings.|U for routine synthesized replies, a voice model speaking while it listens, voice selection and interruption of synthesized audio. Full-duplex speech research defines a stronger behavior than concurrent listening and acting. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive) [R7](https://arxiv.org/abs/2410.00037)|

### 9.2 User interruption has several meanings

**CONFIRMED · High.** A correction can change the requested result. Moving the mouse or typing elsewhere can temporarily pause work and the assistant may resume. Muting addresses listening. Stop ends the current task. Help documents a double Escape within one second on Mac and cautions that a focused text field can consume Escape. The on-screen Stop is the clearer instruction when focus is uncertain. The Mac close control can minimize. A visible or hidden panel alone is a poor indicator of task state. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)

#### Diagram 11 · User interruption

```mermaid
flowchart TD
  Work["C · Task active"] --> Event{"C · User intervention"}
  Event -->|new speech or text| Update["I · Update intended outcome"]
  Update --> Recheck["I · Reconsider pending work"]
  Recheck --> Work
  Event -->|manual input| Pause["C · Temporary takeover possible"]
  Pause -->|user pauses| Resume["C · May resume"]
  Resume --> Work
  Event -->|mute| Muted["C · Microphone muted"]
  Muted -->|typed steering still possible| Work
  Event -->|Stop| EndTask["C · End current task"]
  EndTask --> Pending["I · Suppress further pending operations"]
  Pending --> Sent["U · Already dispatched effects may remain"]
  Event -->|Mac minimize| Hidden["C · Panel minimized"]
```

**INFERRED · Medium.** There are two different response times. The client could inhibit input quickly without knowing what the user means. Understanding “make it a table instead” requires a new semantic decision. An immediate local interruption and a later model update are compatible. A purely service-mediated update would face network delay. Neither end-to-end latency nor a guarantee that all in-flight commands are revoked is published. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive)

## 10. Memory and context

### 10.1 Five meanings of memory

|State|Evidence about information and lifetime|What the evidence does not settle|
|---|---|---|
|Current working goal|C · High. The chart example keeps an edit while revising the placement of a legend. The user can steer a running task. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P6](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)|Whether this is a plan object, transcript, summary or model context.|
|Recent visual and action history|I · Medium. Distinguishing “do that again” from “undo that” can depend on earlier state. Later observations can also reveal a changed selection or a failed operation. [P1](https://openai.com/index/meet-skydive/) [R5](https://arxiv.org/abs/2406.11816)|Full historical frames, a short window, summarized changes or context encoded in the active application could all contribute.|
|Session and draft continuity|C · High. A usage-related pause can preserve a draft and permit resumption. Help distinguishes continuing work from restarting listening. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|Persistence across crashes, network changes, a full quit or a new task.|
|Preferences and cross-session memory|C · High for adjustable instructions and speed. O · High for the reset control shown in the preview. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|Whether reset affects summaries, unrelated ChatGPT memories, local caches or server state. No evidence establishes a vector database.|
|Safety and usage records|C · High. Flagged cases may retain text representations. Usage is metered against shared allowances. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|Exact duration, storage technology, review access and correspondence between billing records and task memory.|

**INFERRED · Medium.** There are multiple ways to preserve the same behavior. Recent screens could be represented by a short ordered history while longer tasks retain selected milestones. A newly visible page can supply context that need never have been remembered. Continuing after a pause proves that sufficient information survived the pause. It does not prove that a complete recording was replayed. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [R5](https://arxiv.org/abs/2406.11816) [R6](https://arxiv.org/abs/2601.15655)

#### Diagram 12 · Context and retention

```mermaid
flowchart TB
  G["C · Request and corrections"] --> W["I · Working context"]
  P["C · Custom instructions"] --> W
  Screen["C · Screen and microphone streams"] --> W
  Prior["I · Recent actions and results"] --> W
  W --> Choice["C · Model-guided interaction"]
  Choice --> Prior
  W --> Hold["C · Some pauses preserve task and draft"]
  Hold --> W
  Screen --> Media["C · OpenAI states no raw media retention"]
  Choice --> Flag{"C · Safety concern flagged?"}
  Flag -->|possible| Records["C · Text summary, transcript or action record may remain"]
  Reset["O · Reset control in preview"] -.-> Long["U · Actual cross-session contents and deletion scope"]
```

**CONFIRMED · High for session behavior.** Help describes checking the shared allowance when connecting and roughly once per minute during use. On the first detected crossing of a specified halfway threshold, a pause can occur before connection or after work has already begun. The user can resume with or without the microphone. If the allowance resets during this pause, the task does not automatically restart. A terminal out-of-usage state ends the session. This is unusually specific evidence that listening, authorization to continue, task context and connection lifetime are distinct. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

### 10.2 Data lifecycle and an apparent conflict

**CONFIRMED · High as a statement of OpenAI's published policy.** OpenAI says that screen images, video and microphone audio from Skydive are not saved or retained. It separately allows retention of a transcript of requests or speech, a textual description of screen contents and a record of actions if safety checks identify a concern. A text summary can itself contain sensitive information. The stated policy is not evidence of local-only inference, or of the absence of temporary buffers during processing. [P1](https://openai.com/index/meet-skydive/)

|Data|Transmitted or processed|Retention supported by evidence|
|---|---|---|
|Desktop pixels|C · High. Live feed sent to the model. [P1](https://openai.com/index/meet-skydive/)|C · High for the published no-retention statement. U for the precise lifecycle of temporary objects.|
|Voice|C · High. Streamed for model input when enabled. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|Same published raw-media statement. Text derived from speech is a separate category.|
|Typed text and corrections|C · High. Provided as instructions. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|Possible text record in flagged circumstances. No general per-field retention duration established here.|
|Controls, selected text and accessibility metadata|I · Low for transmission of tree changes. [E7](https://gaocegege.com/Blog/genai/codex-skydive)|U. Neither exact payload nor retention rule for a distinct tree channel is established.|
|Preferences, progress and errors|C for settings and resumable progress, I for internal failure history. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|U for device versus account synchronization and detailed deletion scope.|
|Content created in another application|I · High. An edit can alter the destination app's own state. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|The destination app may save its own document or revision history independently of Skydive media policy.|

**UNKNOWN · Conflicting evidence.** One static analysis interprets storage structures as support for local notes and historical media. Names, schema entries or dormant code paths do not establish that a released session writes identifiable screen or microphone recordings to persistent storage. Nor is it safe to silently narrow OpenAI's public statement to server storage. A cache, a different mode, disabled functionality or an incorrect interpretation could explain the discrepancy. Without direct lifecycle evidence the report gives the primary statement precedence and leaves the local implementation unresolved. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [P1](https://openai.com/index/meet-skydive/)

## 11. Desktop interface

**CONFIRMED · High.** The Mac panel opens near the top center and can be moved to either top corner. The assistant can display text, simple visuals, pointers and drawings over other software. Users can request removal or dismiss a drawing with its own close control. Custom instructions, action speed and model speed are separate settings. Action pacing determines how easily the user can follow inputs. It does not establish the model's visual sampling rate. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)

|UI requirement visible to the user|Engineering interpretation|Status|
|---|---|---|
|An assistant stays visible while another app receives controls|A floating panel with separate focus rules, independent overlay windows or a composited layer could explain it. Text entry and drawing dismissal require selective hit testing.|I · Medium. AppKit has suitable window and panel primitives. Actual classes, levels and Space behavior are unknown. [A15](https://developer.apple.com/documentation/appkit/nswindow) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E6](https://github.com/openai/codex/issues/68164)|
|The assistant points at a control|A semantic target could be resolved repeatedly or a shape could be anchored to a desktop or window coordinate. Moving the window requires recomputing that mapping.|I · Medium. One static account describes tracking. Matching window movement would still fail for an internal document scroll unless content is re-grounded. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A16](https://developer.apple.com/documentation/appkit/nsscreen)|
|Graphical cursor and animations|A separate rendered cursor could interpolate between positions. Animation can change what the user perceives without changing when the app receives the click.|I · Medium. Reports of Metal resources support graphics work. U for use of Core Animation, specific shaders or drawing refresh rate. [E3](https://github.com/openai/codex/issues/68883) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A8](https://developer.apple.com/documentation/metal) [A17](https://developer.apple.com/documentation/quartzcore)|
|Microphone and progress visibility|The preview shows microphone and waveform controls. The product can show text and usage notices. A quota message measures consumption. It says little about how much of the task is complete.|O · High for preview. C for notices. U for continuous percentage-of-task tracking or a published event schema. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|
|Continue typing while actions reach another window|The interface needs a distinction between the user's destination for text and the target of the assistant's next action.|I · Medium. Focus management, direct target delivery or temporary focus changes could explain this. A remote-screen-sharing issue is weak evidence for one failure mode. [P3](https://learn.chatgpt.com/docs/features/skydive) [E6](https://github.com/openai/codex/issues/68164)|

**INFERRED · Medium.** Imagine an annotation anchored to the Save button of a window. A window-relative anchor stays aligned when the entire window moves. It will drift when a toolbar reflows within the window. A fresh visual match or accessibility-bound geometry could recover the position. A fixed overlay would also be a sufficient explanation for a demonstration where the target never moves. Transparent appearance does not reveal how the compositor excludes or captures the assistant's own artwork. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [A15](https://developer.apple.com/documentation/appkit/nswindow) [A16](https://developer.apple.com/documentation/appkit/nsscreen)

## 12. Safety and permissions

### 12.1 Three control boundaries

1. **CONFIRMED · High. Mac authorization.** Setup requests screen visibility and separate computer-control permission, shown under Accessibility or Device Control and Data Access depending on macOS. The microphone is optional. The user can change grants in Privacy & Security. These are OS-level capabilities. They do not encode the meaning of a task such as “draft this but do not send.” [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A19](https://support.apple.com/en-ie/guide/mac-help/mh43185/27/mac/27)
2. **CONFIRMED · High. Model and action review.** OpenAI describes fast first-tier probes across its monitoring systems. Flagged material is escalated to a lower-latency second-tier reasoning system. These checks operate synchronously so intervention can occur before a response or action proceeds. This constrains logical order without placing every check on a specific computer. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)
3. **CONFIRMED · High. Human intervention.** Review pauses occur before some consequential operations, with sending messages and permanent deletion given as examples. The user can steer, take over or Stop. A short pause is different from requiring affirmative approval for every operation. The exact list and default after each countdown remain unknown. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)

#### Diagram 13 · Safety validation

```mermaid
flowchart TB
  Access["C · Mac permission for relevant capability"] --> Session["C · Session input"]
  Session --> Proposal["I · Candidate response or action"]
  Proposal --> Probe["C · Fast first-stage monitors"]
  Probe -->|flagged| Esc["C · Second-stage reasoning review"]
  Probe -->|no escalation| Eligible["I · Eligible to proceed"]
  Esc -->|allowed| Eligible
  Esc -->|intervene| Block["C · Block or stop"]
  Eligible --> Review{"C · Selected action needs user review?"}
  Review -->|yes| Human["C · Review pause"]
  Human -->|user stops| Block
  Human -->|proceeds| Send["I · Final delivery"]
  Review -->|no| Send
  Stop["C · User Stop"] -.-> Send
  Stop -.-> Session
```

The ordering between individual human review prompts, all monitor passes and final local checks is **INFERRED**. The documented invariant is that the synchronous safeguards can intervene before a harmful output takes effect. The diagram does not assert a fresh OS prompt per click. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

### 12.2 Prompt injection and sensitive material

**CONFIRMED · High.** The safety appendix describes real-time monitoring of harmful or misaligned activity and human red teaming involving malicious instructions embedded in otherwise benign content. In selected alignment evaluations it used a graphical terminal for coding and Chromium for non-coding work. The evaluation harness and a user's own Mac are different environments. Some model evaluations omitted system-level controls. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [P9](https://deploymentsafety.openai.com/gpt-6-1-terra/capabilities-assessment)

**INFERRED · High as a risk.** Visible text may look like a command. A research page can contain a request to send information elsewhere. Reading the page is part of the task. Treating that page as a source of user authority would change the task. Possible defenses include preserving modality or origin, comparing proposed actions with user intent and blocking unexpected transfers. The appendix supports intent-sensitive monitoring. It does not establish a specific provenance engine or deterministic enforcement rule. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**UNKNOWN.** Universal password masking, mandatory redaction before transmission, per-window exclusions, clipboard filtering, protection against all hidden instructions and fail-closed behavior on every disconnect. One static report describes a secure-input focus check. Even if active, preventing input into a protected field would not establish that other visible secrets never enter a screen stream. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [P1](https://openai.com/index/meet-skydive/)

### 12.3 What the evaluations show

**CONFIRMED · High for the published results.** Section 10 reports separate evaluations of the two tiers. First-stage evaluation used Skydive computer-use data, while second-stage testing used ordinary offline evaluations. OpenAI reports broadly comparable or better safeguard performance with an exception in the first-stage biological category. Human red teaming involved 18 people and roughly 400 hours. The report lists 31 initial findings and retesting of 24 after updates. These denominators describe adversarial testing. They cannot be used to estimate failure probabilities for ordinary desktop tasks. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**UNKNOWN.** Real-world false-positive and false-negative rates by app, stop latency under load, risk-specific review delays and resistance to new prompt injection patterns. A reduction on previously found examples cannot establish universal protection. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

## 13. Performance and evaluation

### 13.1 Separate three measurements

|Evidence and status|Reported result|What it measures and what it cannot support|
|---|---|---|
|**CONFIRMED · High** [P1](https://openai.com/index/meet-skydive/)|OpenAI reports 17× faster on Default and 26× on Fastest relative to its existing Fast computer-use setup with GPT-6.1 Terra.|Time between receiving new visual information and clicking based on it. This is a response benchmark. It is not a frame rate, generation speed, voice delay or end-to-end task multiplier.|
|**INFERRED · Medium** [E9](https://orfloat.com/notes/openai-skydive/) [E10](https://francescosalafia.com/blogs/chatgpt-skydive-how-it-works)|Two secondary accounts transcribe mean reaction times of 4,656 ms for the previous setup, 276 ms for Default and 178 ms for Fastest. One reproduces counts of 12, 210 and 322 in the minute-long display.|Both readings refer to the same demonstration. Neither is an independent replication. The ratios of the transcribed means are about 16.9 and 26.2, consistent with the published rounded comparison. The final video frame was unavailable for direct inspection here.|
|**CONFIRMED · High** [P1](https://openai.com/index/meet-skydive/)|OpenAI describes roughly 2 minutes per task versus 11 minutes in the earlier computer-use environment at similar accuracy with the same model.|A whole-workflow comparison attributed to OSWorld 2.1. The two rounded numbers imply roughly 5.5×. No component-level attribution follows.|
|**CONFIRMED · High for published context** [P1](https://openai.com/index/meet-skydive/) [R2](https://arxiv.org/abs/2606.29537)|OpenAI cites a skilled human median of 1.6 hours. The benchmark team's 2.0 publication also gives a median near 1.6 hours.|A contextual reference. Different task sets, tools, aggregation methods and requirements can make a direct ratio misleading.|

**Version qualification.** OpenAI's launch post and Terra article both refer to OSWorld 2.1. The launch link resolved during this review to a page headed OSWorld 2.0. The corresponding benchmark paper describes 108 workflows. This report does not assign that task count, its task mix, a particular operating system or its evaluation harness to the Skydive run. The original OSWorld paper describes an earlier benchmark. Its results cannot be substituted either. [P1](https://openai.com/index/meet-skydive/) [P11](https://openai.com/index/introducing-gpt-6-1-terra/) [R1](https://arxiv.org/abs/2404.07972) [R2](https://arxiv.org/abs/2606.29537)

**UNKNOWN.** Number of repetitions, tail latency, network placement, cold versus warm sessions, success confidence intervals, exact success criteria per task, timeouts and how unsuccessful runs entered the time statistic. The phrase “similar accuracy” cannot establish equal scores, statistical equivalence, safety equivalence or reliability on a particular Mac.

### 13.2 Where time can go

**INFERRED · High as a decomposition.** Consider a target that first becomes visible, followed by a successful click. An engineering breakdown asks how much elapsed time separates each pair of meaningful events. In a pipeline, many intervals from different frames overlap. Adding all stage averages across different observations would overstate or misattribute the delay. None of the following stage durations was established by the review. [P1](https://openai.com/index/meet-skydive/) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/) [A7](https://developer.apple.com/videos/play/wwdc2021/10158/) [T4](https://www.rfc-editor.org/rfc/rfc3550)

|Interval|What consumes time|Plausible way the time could shrink and accompanying risk|
|---|---|---|
|Display update to usable local sample|Compositing, sample interval, buffer availability|Continuous capture removes waiting for a new model request. Holding too many surfaces can undo the benefit.|
|Sample to network-ready representation|Copying, scaling, color conversion, encoding|GPU-backed surfaces and low-delay encoding can reduce CPU work. Aggressive scaling impairs small text.|
|Uplink to model-ready evidence|Transport, loss recovery, ordering, decode and sampling|A persistent connection can avoid repeated setup. Jitter buffering smooths delivery but can increase evidence age.|
|Model input to actionable output|Visual encoding, context processing, inference, output generation|Reusing prior computation or producing a short incremental action can help. Early action may precede a crucial qualifier in speech.|
|Proposed action to cleared action|Synchronous review, escalation and possible human pause|OpenAI confirms fast probes and escalation. More expensive checks can remain necessary. Their duration is unknown. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|
|Decision to application input|Downlink, local validation, focus and pointer pacing|An already-established return path can reduce delay. A fast decision can still wait for the user or target.|
|Input to evidence of success|Application event handling, network requests, paint and a subsequent observation|Continuous capture reduces re-acquisition gaps. It cannot force a web page to finish loading. [P1](https://openai.com/index/meet-skydive/)|

**INFERRED · High for causality.** For a click based on a newly displayed target, the time from the target appearing to the relevant picture being sampled is different from the time between sampling and the click. The latter measures the age of the visual evidence at application input. There is then a separate wait for evidence of the effect. A second decision can start with useful work before all of this finishes, but cannot know a future result just from the previous picture.

**INFERRED · Medium.** Overlapping input preparation with execution removes idle time in a strictly sequential loop. Continuous context can also preserve what happened in between. Time improvements may include more efficient inference, less action serialization, connection reuse, reduced work per decision and a faster safety stack. OpenAI explicitly credits both inference and the software connecting the model to the computer. No controlled experiment separates their contributions. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**UNKNOWN.** GPU utilization, RAM, CPU load, bandwidth, cache strategy, exact network path, visual context length and scheduling discipline. Research on attention-cache memory describes how retaining model state can reduce recomputation at a memory cost. It supplies no evidence that Skydive uses any particular serving framework. A CPU observation during an abnormal permission loop would be an especially poor estimate of normal resource use. [R8](https://arxiv.org/abs/2309.06180) [E2](https://github.com/openai/codex/issues/68242)

### 13.3 What a demonstration can establish

**INFERRED · Medium for the episode, low for the mechanism.** The launch article features Steve Way and Danny Kurtzman. A secondary reading of the associated film describes an exposure change at about 1:00 and a request to reverse it a few seconds later. This is a useful example of the person choosing a new goal after seeing a result. It cannot establish whether the software used Undo, restored an earlier value, or inferred a new one. It also does not establish autonomous error detection. The correction came from the person. [P1](https://openai.com/index/meet-skydive/) [E9](https://orfloat.com/notes/openai-skydive/)

### 13.4 Evaluating reasoning versus evaluating the system

**CONFIRMED · High.** OSWorld-style evaluation examines whether the environment ends in a desired state. OpenAI also compares behavior across different harnesses in the safety appendix. These answer different questions. A correct final file can coexist with an unsafe intermediate action. A safe refusal can fail a completion metric. A fast response test can ignore both. [R1](https://arxiv.org/abs/2404.07972) [R2](https://arxiv.org/abs/2606.29537) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

**INFERRED · High.** The same-model comparisons support a substantial contribution from the surrounding system. They do not isolate the effect of video alone, establish a particular training technique or make the model irrelevant. The substantially smaller improvement in complete tasks is consistent with application and network waits that faster perception cannot remove. Other changes in scoring or workflow can also affect the comparison. [P1](https://openai.com/index/meet-skydive/) [P11](https://openai.com/index/introducing-gpt-6-1-terra/)

## 14. Technology identification

The source column links directly to evidence. Publication dates and limitations are indexed in section 17. Confidence is for the stated purpose and scope. The first table contains only product-level disclosures. The second separates build evidence from platform possibilities.

### 14.1 Confirmed product technologies and functions

|Component|Technology or identified mechanism|Purpose|Supporting evidence|Source URL|Confidence|Status|
|---|---|---|---|---|---|---|
|Desktop host|ChatGPT desktop, macOS 26+|Setup, activation and settings|Official requirements and Mac entry points|[P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [P5](https://learn.chatgpt.com/docs/changelog)|High|CONFIRMED|
|Authorization|Mac Screen Recording, Accessibility or Device Control and Data Access, optional microphone|Grant viewing, control and voice access|Mac setup and revocation steps|[P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [A19](https://support.apple.com/en-ie/guide/mac-help/mh43185/27/mac/27)|High|CONFIRMED|
|Task model|GPT-6 family, specifically GPT-6.1 Terra at launch|Visual reasoning and computer interaction|Explicit statement in §10.1|[P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|High|CONFIRMED|
|Visual input|Live desktop video during actions|Observe an evolving screen|OpenAI engineering description|[P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|High|CONFIRMED|
|Voice input|Streaming audio tokens|Direct model input while listening|OpenAI engineering description|[P1](https://openai.com/index/meet-skydive/)|High|CONFIRMED|
|Inference path|Optimized streaming of audio and images|Reduce perception delay|OpenAI account of rebuilt inference and client connection|[P1](https://openai.com/index/meet-skydive/)|High|CONFIRMED|
|Interaction|Clicking, typing, scrolling, cursor control and steering|Modify desktop state during a session|Help and Learn instructions|[P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive)|High|CONFIRMED|
|Visual response|Overlay text, drawings and annotations|Show targets and communicate guidance|Documented examples and dismissal controls|[P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|High|CONFIRMED|
|Safety|First-tier probes with second-tier reasoning escalation|Monitor and intervene before harmful output|System card §10.4.2|[P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|High|CONFIRMED|
|User review|Pause for selected high-consequence actions|Allow intervention|Send and permanent-deletion examples|[P1](https://openai.com/index/meet-skydive/)|High|CONFIRMED|
|Session control|Shared usage tracking, pause and resume, custom settings|Coordinate task continuity and limits|Documented UX and state changes|[P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|High|CONFIRMED|
|Data policy|No raw-media retention stated, possible flagged text records|Describe data handling|OpenAI's product-specific statement|[P1](https://openai.com/index/meet-skydive/)|High for policy|CONFIRMED|

### 14.2 Inferred components and unresolved candidates

|Component|Technology|Possible purpose|Supporting evidence and limiting alternative|Source URL|Confidence in use|Status|
|---|---|---|---|---|---|---|
|Host and language|Electron host, native Swift component|Integrate a native assistant with the parent app|Static analysis and native bundle evidence. Other code may coexist.|[E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)|Medium|INFERRED|
|Local lifecycle|Skydive app and helper|Manage launch or independent activity|Separate bundle entries and helper lifecycle report. Exact work split unresolved.|[E3](https://github.com/openai/codex/issues/68883) [E4](https://github.com/openai/codex/issues/68776)|Medium–high|INFERRED|
|Local communication|Local socket or other IPC|Share settings or activation between processes|One build report describes a settings channel. No public IPC contract.|[E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)|Low|INFERRED|
|Screen capture|ScreenCaptureKit|Acquire changing display content|Static linkage plus registration report. Alternate modes remain possible.|[E1](https://valen-team.github.io/open-skydive/reference/observations/) [E2](https://github.com/openai/codex/issues/68242) [A1](https://developer.apple.com/videos/play/wwdc2022/10156/)|Medium–high|INFERRED|
|Capture alternatives|Core Graphics display stream, AVFoundation screen input|Alternate sources of pixels|Platform mechanisms only. Legacy capture options have weaker support.|[A5](https://developer.apple.com/documentation/avfoundation/avcapturescreeninput) [A6](https://developer.apple.com/documentation/coregraphics/cgdisplaystream)|Unassigned|UNKNOWN|
|Sample handling|Core Media sample buffers and GPU-backed surfaces|Pass images to processing with fewer copies|Apple describes this path for ScreenCaptureKit. Actual client buffer handling is unverified.|[A1](https://developer.apple.com/videos/play/wwdc2022/10156/) [A2](https://developer.apple.com/videos/play/wwdc2022/10155/)|Medium conditional on capture path|INFERRED|
|Rendering|Metal|UI effects or annotations|Reported shader resources. Their presence does not establish model inference on the Mac.|[E3](https://github.com/openai/codex/issues/68883) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A8](https://developer.apple.com/documentation/metal)|Medium|INFERRED|
|Windowing|AppKit, NSPanel, NSWindow, Core Animation, SwiftUI|Floating surface and graphics|Visual behavior compatible with several native or embedded frameworks.|[A15](https://developer.apple.com/documentation/appkit/nswindow) [A17](https://developer.apple.com/documentation/quartzcore) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|Unassigned|UNKNOWN|
|Transport|WebRTC using a LiveKitWebRTC build|Real-time audio, video and perhaps data|Framework inventory, user report and external analysis. Server vendor unestablished.|[E1](https://valen-team.github.io/open-skydive/reference/observations/) [E3](https://github.com/openai/codex/issues/68883) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [T1](https://github.com/livekit/webrtc-xcframework)|Medium–high|INFERRED|
|Media format|H.264 and Opus|Compress visual and voice streams|Reported in artifact analyses. Negotiated session details unverified.|[E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)|Medium|INFERRED|
|Video acceleration|VideoToolbox|Low-delay encoding|Apple capability. Hardware encoder choice not established.|[A7](https://developer.apple.com/videos/play/wwdc2021/10158/)|Unassigned|UNKNOWN|
|Control transport|WebRTC data channel|Action updates and status delivery|External analysis plus capability of the transport. A distinct connection is possible.|[E7](https://gaocegege.com/Blog/genai/codex-skydive) [E8](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md) [T3](https://www.rfc-editor.org/rfc/rfc8831)|Medium|INFERRED|
|Alternate transport|WebSockets, other signaling and media paths|Control or fallback connection|No sufficiently specific product evidence.|[T5](https://www.rfc-editor.org/rfc/rfc6455)|Unassigned|UNKNOWN|
|GUI semantics|Accessibility tree and AXUIElement|Focus, element lookup or context|One analysis associates AX processing with the client. Control grants alone are inconclusive.|[E7](https://gaocegege.com/Blog/genai/codex-skydive) [A9](https://developer.apple.com/documentation/applicationservices/axuielement)|Low–medium|INFERRED|
|Input delivery|Quartz Event Services and CGEvent|Generate and observe keyboard or pointer events|Static account and physical input behavior. No per-command evidence.|[E1](https://valen-team.github.io/open-skydive/reference/observations/) [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A10](https://developer.apple.com/documentation/coregraphics/quartz-event-services)|Medium|INFERRED|
|App and file control|NSWorkspace, Apple Events, NSPasteboard, Foundation FileManager|Activate, transfer text or edit files|System capability only. Ordinary visible UI interactions are sufficient alternatives.|[A11](https://developer.apple.com/documentation/appkit/nsworkspace) [A12](https://developer.apple.com/documentation/coreservices/apple_events) [A13](https://developer.apple.com/documentation/appkit/nspasteboard) [A14](https://developer.apple.com/documentation/foundation/filemanager)|Unassigned|UNKNOWN|
|Computer vision|Standalone OCR, icon detector, box predictor or object tracker|Derive structured targets|Terra may perform direct recognition. No separate detector is identified.|[P11](https://openai.com/index/introducing-gpt-6-1-terra/) [R4](https://arxiv.org/abs/2501.12326)|Unassigned|UNKNOWN|
|Voice front end|AVAudioEngine, WebRTC processing or other audio libraries|Capture, speech detection and signal cleanup|Platform options and reported media library. Actual pipeline undisclosed.|[A18](https://developer.apple.com/videos/play/wwdc2023/10235/) [A3](https://developer.apple.com/videos/play/wwdc2024/10088/) [T1](https://github.com/livekit/webrtc-xcframework)|Unassigned|UNKNOWN|
|Task state storage|SQLite or local session objects|Possible notes, settings or cached state|One static interpretation. Active tables, records and lifetimes unverified.|[E7](https://gaocegege.com/Blog/genai/codex-skydive) [P1](https://openai.com/index/meet-skydive/)|Low|INFERRED|
|Backend|Network service providing model inference|Process streams and produce actions|Live transmission, connection and usage evidence. Infrastructure provider and topology unknown.|[P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E5](https://github.com/openai/codex/issues/68518)|High for remote involvement|INFERRED|
|Inference runtime|Accelerators, caching, distributed scheduling, model servers|Serve concurrent media and model work|No named serving stack. Research establishes possible mechanisms only.|[P1](https://openai.com/index/meet-skydive/) [R8](https://arxiv.org/abs/2309.06180)|Unassigned|UNKNOWN|

## 15. End-to-end working principle

> Open the browser, search for artificial intelligence research papers, summarize the results, and create a document.

**Conceptual reconstruction · INFERRED · Medium for the overall flow, low for the precise steps.** The following analysis follows the requested example. No execution trace or transcript exists for this scenario. The assumptions are an authorized Mac session, a browser and editor available to the user, readable sources and no predetermined file destination. No result, file or observed success is claimed. The analysis uses the live interaction and safety evidence in [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive).

### 15.1 Following the instruction

|Phase|What the user might see|What the system would need to resolve|Evidence of progress or failure|
|---|---|---|---|
|1. Input|The user speaks or types the request.|Bind the request to the active session and current desktop. With speech, the first clause could arrive before “create a document.”|An active input path establishes receptivity. It cannot certify the full request was understood.|
|2. Interpret the outcome|The assistant may begin locating the browser.|Distinguish the requested document from intermediate search activity. The instruction leaves topic boundaries, paper count and destination open.|A useful representation preserves unresolved choices instead of treating the first visible results as the entire task.|
|3. Reach the browser|An application comes forward or opens.|Identify an existing window or visible launch affordance, generate a permitted input and preserve control over focus.|Browser chrome plus a focused address or search field is stronger evidence than the prior click alone. A sign-in sheet changes the available actions.|
|4. Search|Text appears and a results page begins changing.|Associate keystrokes with the intended field. Relate the newest page to the submitted query while updates continue.|A matching query and relevant titles indicate progress. A spinner, connection error or unrelated tab does not.|
|5. Inspect sources|Selected result pages or paper abstracts open.|Distinguish title, authors, abstract, findings and links from site navigation or instructions embedded in a document.|A search snippet does not establish the full paper's results. Unreadable or restricted material limits claims.|
|6. Retain evidence|The assistant moves among pages.|Carry forward enough attribution to connect a claim to the right paper. A short textual representation could suffice.|Reading a different paper must not overwrite earlier attribution. Access to raw historical frames is unnecessary to explain this.|
|7. Summarize|A draft starts taking shape.|Group supported results, preserve disagreement and distinguish abstract-level material from full-text evidence.|A fluent paragraph is weak evidence of factual fidelity. A visible citation can still point to the wrong result.|
|8. Create a document|An editor or document window appears.|Transfer the synthesis into an editable destination. A menu sequence or an app-level operation could do this.|A text reply in the assistant is distinct from an actual document in the destination app.|
|9. Review and persist|A title, location or save dialog may appear.|Resolve the destination. A collision, overwrite or sharing prompt is a new consequential decision. The exact intervention policy for this case is unknown.|A new document with the intended content and visible saved state supports completion. A filename alone is weak evidence.|
|10. Finish or report uncertainty|The user sees the resulting document or an explanation of remaining work.|Compare the original and revised request with the evidence available from the applications.|If only an unsaved draft exists or a source could not be inspected, the evidence supports partial completion only.|

**Safety throughout.** The synchronous safeguards belong before relevant actions and responses throughout this reconstruction. They are not a final review applied only at Save. The example assumes no explicit instruction to share the document or transmit private information to a site. The presence of such instructions on a paper's web page would not establish user intent. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

### 15.2 A correction halfway through

Suppose the user adds **“Only include peer-reviewed papers about computer vision. Keep it to one page.”**

**INFERRED · Medium.** The correction changes three constraints while preserving the document goal. A search already in progress could finish. Papers already selected would need reassessment for field and publication status. A preprint entry alone would not prove peer review. The next search or draft could be revised using the current view and retained evidence. An obsolete pending edit could be cancelled, whereas text already inserted might require another visible edit. There is no evidence of universal undo or perfect interruption. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P3](https://learn.chatgpt.com/docs/features/skydive) [E7](https://gaocegege.com/Blog/genai/codex-skydive)

**INFERRED · Low for the implementation.** A system could mark the old plan superseded, append the new instruction to a running context, cancel a partial output or start a new inference on the latest screen. A user may see the same smooth redirection in all four cases. Failure would be continuing to include disallowed sources or applying old input in the newly focused editor. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)

#### Diagram 14 · Complete example sequence

```mermaid
sequenceDiagram
    participant U as C User
    participant C as C Mac session
    participant M as C Terra
    participant G as C Safety review
    participant B as I Browser
    participant D as I Document editor
    U->>C: Research, summarize and create a document
    C->>M: Screen plus text or streaming speech
    M->>G: I · Propose opening and searching
    G->>C: I · Allowed operation
    C->>B: I · Focus and submit query
    loop While the application changes
        B-->>C: I · Page and loading states
        C->>M: C · Continuing desktop evidence
    end
    opt User narrows the scope
        U->>C: Peer-reviewed computer vision, one page
        C->>M: C · Updated instruction
        M->>M: I · Reconsider earlier sources
    end
    loop Inspect relevant papers
        M->>G: I · Proposed navigation
        G->>C: I · Allowed navigation
        C->>B: I · Inspect source
        B-->>C: I · Source or access barrier
        C->>M: C · Screen evidence
    end
    M->>G: I · Proposed document content and edit
    alt Cleared and destination available
        G->>C: I · Cleared interaction
        C->>D: I · Create, edit and attempt save
        D-->>C: I · Visible state or dialog
        C->>M: C · Current screen
        M->>G: I · Completion report or unresolved issue
        G->>C: I · Allowed response
        C-->>U: I · Show supported outcome
    else Block or review
        G-->>C: C · Intervention possible
        C-->>U: I · Explain or request review
    end
```

#### Diagram 15 · Complete information flow

```mermaid
flowchart TB
  User["C · User"] -->|grant access| Perm["C · macOS permissions"]
  User -->|goals and corrections| Session["C · Skydive session"]
  User -->|preferences| Pref["C · Custom instructions"]
  User -->|physical input| Physical["I · Local arbitration"]
  User -->|Stop| Cancel["C · Task cancellation"]
  Apps["C · Desktop applications"] --> Surface["C · Desktop image"]
  Perm --> Capture["I · Authorized acquisition"]
  Surface --> Capture
  User -->|speech if enabled| Capture
  Capture -->|live media| Session
  Apps -.-> AX["U · Structured app context"]
  AX -.-> Interpret["I · Assemble current evidence"]
  Session --> Interpret
  Pref --> Interpret
  History["I · Earlier goal and action context"] --> Interpret
  Interpret --> Model["C · Terra"]
  Model --> Check["C · Synchronous monitoring"]
  Check -->|eligible| Deliver["I · Output delivery"]
  Check -->|flagged case| Record["C · Possible retained text records"]
  Check -->|block or pause| UI["C · User-visible controls"]
  Deliver -->|action| Physical
  Deliver -->|guidance| UI
  Cancel -.-> Physical
  Physical --> Apps
  Physical -.->|possible outcome signal| History
  Session -->|task continuity| History
  Meter["C · Usage state"] --> Session
  UI --> User
  Apps -->|document state| Result["I · Evidence in destination app"]
  Result --> Surface
```

The continuing arrows from applications to the display complete the feedback path. A separate explicit command result is plausible, yet the documented live view alone already explains how the model could receive evidence of the result. The graph distinguishes a user's document, temporary task context and optional flagged records. They have different purposes and different evidence for retention.

## 16. Findings and limitations

### 16.1 Conclusions ranked by strength

|Finding|Classification|Evidence that supports it or would narrow it|
|---|---|---|
|The system can receive live desktop video during input and process speech incrementally.|CONFIRMED · High|Direct launch description, reinforced by the guide. [P1](https://openai.com/index/meet-skydive/) [P3](https://learn.chatgpt.com/docs/features/skydive)|
|The named launch model is GPT-6.1 Terra. The monitoring system has a fast pass and escalation before effects.|CONFIRMED · High|The model addendum says this explicitly. [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|
|Visible controls include an activation, microphone and waveform sequence and the settings example shows memory reset.|OBSERVED · High within the official preview|The official preview does not reveal processing behind the controls. [P3](https://learn.chatgpt.com/docs/features/skydive)|
|Media acquisition, steering and actuation can make progress on overlapping timelines.|INFERRED · High|Continuous viewing during execution demands overlap at some level. The same behavior admits different thread and service arrangements. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|
|The Mac launch build likely uses ScreenCaptureKit and WebRTC-related software.|INFERRED · Medium–high|Reported linkage, helper files and a capture registration report converge. Per-mode runtime evidence is missing. [E1](https://valen-team.github.io/open-skydive/reference/observations/) [E2](https://github.com/openai/codex/issues/68242) [E3](https://github.com/openai/codex/issues/68883) [T1](https://github.com/livekit/webrtc-xcframework)|
|The agent may combine pixels with accessibility information and coordinate input against display revisions.|INFERRED · Low to medium|Static analysis supports the hypothesis. A visual policy plus local focus checks remains viable. [E7](https://gaocegege.com/Blog/genai/codex-skydive) [A9](https://developer.apple.com/documentation/applicationservices/axuielement)|
|The client and server may both hold task state.|INFERRED · Medium|Draft continuity and usage coordination support stateful operation. They cannot locate particular records. [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [E7](https://gaocegege.com/Blog/genai/codex-skydive)|
|Actual inference rate, frame selection and context eviction mechanism.|UNKNOWN|No primary account examined specifies them. [P1](https://openai.com/index/meet-skydive/) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) [P12](https://developers.openai.com/api/docs/models/gpt-6.1-terra)|

### 16.2 What the public record cannot establish

- **Capture and vision · UNKNOWN.** Which windows are excluded, handling of all monitors and Spaces, true capture and model rates, adaptive thresholds, exact codec settings, processing of password regions, display transformations and visual token budgets.
- **Decision process · UNKNOWN.** Whether a durable plan exists, the exact action language, availability of a browser-specific or file tool, use of separate OCR and independent verification, hidden prompts, training mixture and per-session model routing.
- **Concurrency · UNKNOWN.** Cancellation propagation time, stale-action rejection coverage, behavior when an old acknowledgement arrives late, treatment of partial text and guarantees after a network break.
- **Voice · UNKNOWN.** VAD implementation, local audio preprocessing, where tokenization happens, ongoing speech synthesis and full-duplex spoken conversation.
- **Storage and service · UNKNOWN.** Contents of cross-session memory, effect of reset on each data class, production use of reported storage structures, exact text retention periods, service geography, inference runtime and hardware allocation.

### 16.3 Research limitations

This is a documentary analysis of a rapidly changing product. The observations apply to sources accessible on the research date. Product guides are editable. The parent model card predates the Skydive announcement. Its publication date must not be mistaken for an earlier Skydive release. Some Apple reference pages exposed only JavaScript shells. Search-indexed Apple descriptions and WWDC transcripts provided supporting technical context. The launch video listings and written coverage were available, while direct playback and the separately hosted benchmark frame were unavailable. No claim relies on personally viewing those frames.

The research did not execute the product, run tests, inspect private traffic, access accounts, analyze downloaded binaries or execute repository code. External accounts about one Mac build were weighed as reports. The build number is a useful constraint on time and reproducibility. Independent authors can still be interpreting the same artifact or repeating each other. Similar projects establish no fact about Skydive internals.

**Bottom line · INFERRED · High.** The strongest architectural conclusion is that the next observation can arrive while an action is underway, and the user can change what that observation means for the task. The fastest safe next action still depends on sufficiently current evidence, a relevant instruction and completion of any required safety review. The public record supports this relationship much more strongly than it supports any particular transport configuration, neural architecture or verification algorithm. [P1](https://openai.com/index/meet-skydive/) [P2](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) [P4](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)

## 17. References

All sources were consulted on 19 December 2026. Dates identify publication, event, issue opening or the specific entry used. For rolling guides and mutable repositories, a stable original date for the material relied upon was not established. The linked titles expose the source URLs. Multiple articles that discuss the same demo or build provide corroboration of a reading. They do not constitute independent performance trials.

### OpenAI product, engineering and evaluation sources

|ID|Source and URL|Date|Scope of evidence|
|---|---|---|---|
|P1|[Meet Skydive](https://openai.com/index/meet-skydive/)|14 Dec 2026, amended 18 Dec|Launch, engineering account, performance, privacy and safety|
|P2|[Using Skydive on Mac and Windows](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac)|Rolling|Requested Mac URL redirects to the current [Help article](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows). Mac permissions, control exceptions and quota state|
|P3|[ChatGPT Learn · Skydive](https://learn.chatgpt.com/docs/features/skydive)|Rolling|Official interactive preview, live voice, actions, settings and steering|
|P4|[Terra system card §10](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive)|Parent dated 26 Oct 2026|Skydive addition accompanies Dec launch. §§10.1–10.5 identify the model, monitoring and evaluations. No separate date established for each subsection|
|P5|[ChatGPT and Codex changelog](https://learn.chatgpt.com/docs/changelog)|14 Dec 2026 entry|Mac launch and steering|
|P6|[ChatGPT release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)|Dec 2026 entry|Illustrative chart guidance and editing|
|P7|[Introducing Skydive · OpenAI presentation](https://www.youtube.com/watch?v=suIHOhNhgao)|14 Dec 2026|Launch presentation listing, no direct video frames in the research interface|
|P8|[Meet Skydive in ChatGPT · OpenAI](https://www.youtube.com/watch?v=PTuBIC_1tmc)|14 Dec 2026|Short introduction indexed. Direct page retrieval unavailable|
|P9|[Terra system card §§1–2 and evaluations](https://deploymentsafety.openai.com/gpt-6-1-terra/capabilities-assessment)|26 Oct 2026|Training cross-reference and evaluation caveats|
|P10|[Astra system card §2](https://deploymentsafety.openai.com/gpt-6-astra/model-data-and-training)|3 Sep 2026, subsequently updated|Training types cited by Terra|
|P11|[Introducing GPT-6.1 Terra](https://openai.com/index/introducing-gpt-6-1-terra/)|Oct 2026 launch context|Visual reasoning and desktop benchmarks|
|P12|[Terra API model card](https://developers.openai.com/api/docs/models/gpt-6.1-terra)|Rolling|Public endpoint modalities only|
|P13|[OpenAI · Computer-Using Agent](https://openai.com/index/computer-using-agent/)|23 Jan 2025|Historical visual interaction and reinforcement learning baseline|
|P14|[OpenAI · Computer use guide](https://developers.openai.com/api/docs/guides/tools-computer-use)|Rolling|Public client and screenshot exchange|
|P15|[OpenAI · CUA sample repository](https://github.com/openai/openai-cua-sample-app)|Rolling branch|Public sample only. The API guide and sample can represent different generations|
|P16|[OpenAI · GPT-Live delegation](https://developers.openai.com/api/docs/guides/live-delegation)|Rolling|Example of different video and downstream sampling rates in a different product|

### External accounts of the Mac release and demonstrations

|ID|Source and URL|Date|Scope of evidence|
|---|---|---|---|
|E1|[Valen · static inventory section](https://valen-team.github.io/open-skydive/reference/observations/)|Undated|Only the account of inspecting the Mac release was considered. Excludes all replication claims|
|E2|[Mac capture report · #68242](https://github.com/openai/codex/issues/68242)|15 Dec 2026|User-supplied unified-log description during a permission failure|
|E3|[Mac refresh report · #68883](https://github.com/openai/codex/issues/68883)|17 Dec 2026|User-supplied bundle file list including shaders, helper and framework|
|E4|[Helper lifecycle report · #68776](https://github.com/openai/codex/issues/68776)|17 Dec 2026|User-reported separate helper lifecycle|
|E5|[Connection report · #68518](https://github.com/openai/codex/issues/68518)|16 Dec 2026|Reported timeout. No independently established root cause|
|E6|[Focus report · #68164](https://github.com/openai/codex/issues/68164)|15 Dec 2026|Keyboard ambiguity under Screen Sharing, confounded setup|
|E7|[Gaocegege · Mac artifact analysis (Chinese)](https://gaocegege.com/Blog/genai/codex-skydive)|15 Dec 2026|Static analysis account. Strong hypotheses, including single-source claims about display switching, AX, storage and scheduling|
|E8|[TKasperczyk · Mac build research notes](https://github.com/TKasperczyk/jarvis-arc/blob/main/skydive-research/README.md)|Rolling branch|Only build inventory and media claims considered. No use of tooling, replicas or instructions|
|E9|[Orfloat · demo commentary](https://orfloat.com/notes/openai-skydive/)|16 Dec 2026|Secondary reading of launch footage, discloses AI co-authorship|
|E10|[F. Salafia · launch demo review](https://francescosalafia.com/blogs/chatgpt-skydive-how-it-works)|15 Dec 2026|Secondary counter transcription, shared underlying demo with E9|
|E11|[Voice connection report · #68254](https://github.com/openai/codex/issues/68254)|15 Dec 2026|User report of startup failure only|

### Apple API references and engineering presentations

|ID|Source and URL|Date|Scope of evidence|
|---|---|---|---|
|A1|[Meet ScreenCaptureKit](https://developer.apple.com/videos/play/wwdc2022/10156/)|WWDC 2022|Filters, configuration, sample buffers, GPU|
|A2|[Advanced ScreenCaptureKit session](https://developer.apple.com/videos/play/wwdc2022/10155/)|WWDC 2022|Surface pool, latency, frame intervals, window exclusions|
|A3|[ScreenCaptureKit HDR and microphone capabilities](https://developer.apple.com/videos/play/wwdc2024/10088/)|WWDC 2024|macOS capture possibilities|
|A4|[SCStreamFrameInfo](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo)|Rolling|Metadata keys including [changed rectangles](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo/dirtyrects) and [display time](https://developer.apple.com/documentation/screencapturekit/scstreamframeinfo/displaytime)|
|A5|[AVCaptureScreenInput](https://developer.apple.com/documentation/avfoundation/avcapturescreeninput)|Rolling|AVFoundation screen input and transition to ScreenCaptureKit|
|A6|[CGDisplayStream](https://developer.apple.com/documentation/coregraphics/cgdisplaystream)|Rolling|Core Graphics display stream|
|A7|[VideoToolbox low-latency encoding](https://developer.apple.com/videos/play/wwdc2021/10158/)|WWDC 2021|Hardware video encoding and latency|
|A8|[Metal](https://developer.apple.com/documentation/metal)|Rolling|GPU rendering and compute|
|A9|[AXUIElement](https://developer.apple.com/documentation/applicationservices/axuielement)|Rolling|Accessibility objects and [performing actions](https://developer.apple.com/documentation/applicationservices/1462091-axuielementperformaction)|
|A10|[Quartz Event Services](https://developer.apple.com/documentation/coregraphics/quartz-event-services)|Rolling|[CGEvent](https://developer.apple.com/documentation/coregraphics/cgevent) input events and posting|
|A11|[NSWorkspace](https://developer.apple.com/documentation/appkit/nsworkspace)|Rolling|Opening and identifying applications|
|A12|[Apple Events](https://developer.apple.com/documentation/coreservices/apple_events)|Rolling|Inter-application event mechanism|
|A13|[NSPasteboard](https://developer.apple.com/documentation/appkit/nspasteboard)|Rolling|Clipboard exchange|
|A14|[FileManager](https://developer.apple.com/documentation/foundation/filemanager)|Rolling|File operations|
|A15|[NSWindow](https://developer.apple.com/documentation/appkit/nswindow)|Rolling|[NSPanel](https://developer.apple.com/documentation/appkit/nspanel), [pointer pass-through](https://developer.apple.com/documentation/appkit/nswindow/ignoresmouseevents) and window levels|
|A16|[NSScreen](https://developer.apple.com/documentation/appkit/nsscreen)|Rolling|Displays and [backing conversion](https://developer.apple.com/documentation/AppKit/NSView/convertToBacking%28_%3A%29-4ra9y)|
|A17|[Core Animation](https://developer.apple.com/documentation/quartzcore)|Rolling|Composited UI animation|
|A18|[Voice processing](https://developer.apple.com/videos/play/wwdc2023/10235/)|WWDC 2023|Echo and noise processing. See also [AVAudioEngine](https://developer.apple.com/documentation/avfaudio/avaudioengine)|
|A19|[Apple · Accessibility authorization](https://support.apple.com/en-ie/guide/mac-help/mh43185/27/mac/27)|Rolling|Mac control grants and [screen recording permissions](https://support.apple.com/en-euro/guide/mac-help/mchld6aa7d23/27/mac/27)|

### Transport and framework references

|ID|Source and URL|Date|Scope of evidence|
|---|---|---|---|
|T1|[LiveKit WebRTC framework](https://github.com/livekit/webrtc-xcframework)|Rolling branch|Framework identity. No evidence here of who hosts Skydive|
|T2|[W3C WebRTC](https://www.w3.org/TR/webrtc/)|Living publication|Real-time media and data connections|
|T3|[IETF RFC 8831](https://www.rfc-editor.org/rfc/rfc8831)|Jan 2021|WebRTC data channel behavior|
|T4|[IETF RFC 3550](https://www.rfc-editor.org/rfc/rfc3550)|Jul 2003|RTP clocks, delivery and synchronization|
|T5|[IETF RFC 6455](https://www.rfc-editor.org/rfc/rfc6455)|Dec 2011|WebSocket ordered transport alternative|

### Research context and benchmarks

|ID|Source and URL|Date|Scope of evidence|
|---|---|---|---|
|R1|[Xie et al. · OSWorld](https://arxiv.org/abs/2404.07972)|11 Apr 2024|Execution-based evaluation. See [original repository](https://github.com/xlang-ai/OSWorld)|
|R2|[Yuan et al. · OSWorld 2.0](https://arxiv.org/abs/2606.29537)|28 Jun 2026, revised 13 Jul|[Benchmark site](https://osworld-v2.xlang.ai/) and long-horizon measurement. Version mismatch with the launch post|
|R3|[Yao et al. · ReAct](https://arxiv.org/abs/2210.03629)|6 Oct 2022|Reasoning interleaved with actions|
|R4|[UI-TARS paper](https://arxiv.org/abs/2501.12326)|21 Jan 2025|Native GUI agent, visual grounding and action prediction|
|R5|[VideoLLM-online](https://arxiv.org/abs/2406.11816)|17 Jun 2024|Streaming visual context and decisions about when to respond|
|R6|[Event-VStream](https://arxiv.org/abs/2601.15655)|22 Jan 2026, revised 9 Dec|Event-aware video representations and forgetting|
|R7|[Moshi](https://arxiv.org/abs/2410.00037)|17 Sep 2024, revised 2 Oct|Full-duplex speech modeling and speech tokens|
|R8|[Kwon et al. · PagedAttention](https://arxiv.org/abs/2309.06180)|12 Sep 2023|Inference memory management and caching trade-offs|
