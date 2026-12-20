# Technology selection

## Evaluation method

These scores are **PROPOSED engineering judgments**, tailored to this existing Python/Qt project and an individual student. A score of five is strongest for this role. Performance scores express expected suitability, with no benchmark measurements. Apply mandatory scope, permission and API-capability constraints before numerical ranking.

Weights are Windows/task fit 30%, expected performance 20%, reuse in this repository 20%, learning and implementation ease 15%, and distribution or operating cost 15%. Compute the sum of each score multiplied by its weight. Compare candidates within one role only. A model's reasoning quality is still unknown until X2. The model comparison gives equal performance scores to cloud candidates because no task-matched measurements exist.

### Coordinator language

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|Python|5|3|5|5|4|4.45|Keep existing adapters and Qt integration, isolate heavy work.|
|C++|5|5|2|2|4|3.80|Use only native owners to contain implementation burden.|
|C#|5|4|3|4|4|4.10|Strong Windows alternative, larger rewrite here.|
|Rust|5|5|2|3|4|3.95|Ownership benefits, Freefall provides a source reference.|
|TypeScript|3|3|3|4|4|3.30|Needs native helper and interface migration.|

### Desktop framework

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|PySide6|5|4|5|4|4|4.50|Reuse shell, comply with Qt distribution terms.|
|PyQt6|5|4|3|4|2|3.80|Similar technical fit, GPL/commercial terms affect choice.|
|Electron|3|2|2|4|4|2.90|Web UX skills and ecosystem, larger runtime.|
|Tauri|4|4|2|3|4|3.45|Small shell, new Rust/web ownership and IPC.|
|WPF|5|4|2|4|4|3.90|Mature native UI, C# migration required.|
|WinUI 3|5|4|2|3|4|3.75|Modern native UI, deployment and interop work.|

### Capture source

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|WGC with D3D11|5|5|4|3|4|4.35|Window scope and native surface lifecycle.|
|Desktop Duplication|3|5|4|3|4|3.75|Useful display path, narrower scope requires other capture.|
|DXcam|3|4|4|4|4|3.70|Convenient comparator, verify backend and memory ownership.|
|MSS|2|2|4|5|4|3.15|Simple diagnostic, more CPU copying in proposed loop.|

### Native graphics owner

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|C++ and D3D11|5|5|4|3|4|4.35|Direct WGC interop and official SDK examples.|
|Rust and D3D11|5|5|3|3|4|4.15|Strong fallback if supported bindings simplify maintenance.|
|C# and D3D11|5|4|3|4|4|4.10|Possible managed helper, interop/lifetime review needed.|
|C++ and D3D12|4|5|2|1|4|3.35|No measured need for extra synchronization complexity.|

### Primary desktop grounding

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|UIA plus visual fallback|5|4|4|3|4|4.15|Identity and supported patterns with visible evidence.|
|Coordinates only|2|3|4|5|4|3.35|Easy delivery, weak identity and motion handling.|
|Managed browser locator|3|5|4|4|4|3.90|Strong inside owned browser, incomplete desktop coverage.|

### First cloud decision provider

|Candidate|Fit 30%|Performance 20%|Reuse 20%|Learning 15%|Distribution or cost 15%|Weighted / 5|Decision basis|
|---|---:|---:|---:|---:|---:|---:|---|
|Gemini Flash-Lite|4|3|4|4|5|3.95|User preference, low-cost sampled development.|
|OpenAI Terra|4|3|4|4|3|3.65|Documented computer use, compare verified task cost.|
|Claude Sonnet|4|3|4|4|2|3.50|Documented computer tools, more expensive example basket.|
|Local Qwen via Ollama|3|2|3|3|5|3.10|Privacy and no API fees, laptop latency unknown.|

## Interpretation

Retain Python for orchestration and PySide6 for the interface because existing code and user workflow materially reduce migration work. Use a small native C++/WinRT/D3D11 helper for acquisition and isolated UIA ownership. Rust is a credible alternative supported by the [Freefall source audit](FREEFALL_SOURCE_ANALYSIS.md), especially if C++ lifetime management delays X1. Select using the same acceptance gates, build complexity and maintenance effort. Language choice alone cannot prove lower latency.

WGC wins the capture role because the first demonstration requires a selected window. Desktop Duplication remains relevant for explicitly permitted displays. A browser locator can outperform generic grounding inside its limited domain, so use it as a scoped adapter. It cannot replace desktop observation.

Gemini is the first cloud development choice, reflecting the user's preference and the current low-cost offering. The [cost table](10_PERFORMANCE_AND_COST.md#cost-model) also identifies cheaper token baskets from another provider. No claim of cheapest or best task completion is made. Reconsider after equal-workload X2 and X3 trials. Doubling performance weight and halving reuse weight would favor native implementations more strongly, but would still leave scope and measured safety as mandatory gates.

## Technology catalog

License descriptions are planning summaries. Languages themselves do not have a distribution license for user-authored programs. Runtime, compiler, library, model weights and packaged binaries have separate terms. Linked upstream sources were reviewed on 2026-12-19. “Available” means the upstream documentation or repository was accessible. It is not a maintenance guarantee or a package compatibility test. Pin and recheck selected releases during P01 and P15.

|Technology and source|Purpose, benefit and expected performance|Limit and Windows compatibility|License and maintenance evidence|Learning and necessity|
|---|---|---|---|---|
|[Python](https://www.python.org/downloads/windows/)|Coordinator and SDK ecosystem, rapid integration|CPU-heavy work must leave Qt and avoid GIL contention, choose pinned x64 version|PSF runtime license, official Windows downloads|Low–medium, core|
|[C++/WinRT](https://learn.microsoft.com/en-us/windows/uwp/cpp-and-winrt-apis/intro-to-using-cpp-with-winrt)|Native capture and UIA owners, explicit resource lifetime|COM, graphics and build complexity|Microsoft SDK terms and tool component licenses, official docs|High, small core helper|
|[C#/.NET](https://github.com/dotnet/runtime)|Managed Windows helper or WPF shell|Additional runtime and rewrite, interop still necessary|MIT repository plus component notices, available|Medium, alternative|
|[Rust](https://github.com/microsoft/windows-rs)|Native helper with ownership checks|Bindings and unsafe COM boundaries need expertise|windows-rs MIT/Apache-2.0, available|High, alternative|
|[TypeScript](https://github.com/microsoft/TypeScript)|Web interface and SDK integration|Requires browser shell and native bridge|Apache-2.0 compiler, available|Medium, deferred|
|[PySide6](https://doc.qt.io/qtforpython-6/licenses.html)|Existing native Qt UI and queued signals|Thread affinity and module-specific distribution obligations|LGPLv3/GPL/commercial routes and third-party notices, current docs|Medium, core|
|[PyQt6](https://www.riverbankcomputing.com/software/pyqt/)|Similar Qt capability|Binding migration and different license route|GPLv3/commercial, current vendor docs|Medium, no migration planned|
|[Electron](https://github.com/electron/electron)|Rich web UI and packaging ecosystem|Chromium memory, security patch and IPC burden|MIT shell plus Chromium notices, available|Medium, deferred|
|[Tauri](https://github.com/tauri-apps/tauri)|Web frontend with native Rust host|WebView2 deployment and command permissions|MIT/Apache-2.0, available|Medium–high, alternative|
|[WPF](https://github.com/dotnet/wpf)|Windows XAML UI and accessibility|Windows only, C# rewrite|MIT, available|Medium, alternative|
|[WinUI 3](https://github.com/microsoft/WindowsAppSDK)|Modern Windows shell|Windows App SDK runtime/deployment integration|MIT repository with package notices, available|Medium–high, alternative|
|[UI Automation](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading)|Structured control identity and supported patterns|Cross-process reads can hang, incomplete custom controls, COM isolation|Windows API and SDK terms, official guidance|High, core|
|[pywinauto](https://github.com/pywinauto/pywinauto)|Convenient Python UIA/Win32 adapters|Wrappers cannot cross threads, waiting behavior needs bounds|BSD-3-Clause, upstream available, pin compatibility|Medium, adapt selectively|
|[PyAutoGUI](https://github.com/asweigart/pyautogui)|Simple coordinate input and diagnostics|Weak target identity, cannot supply policy or verify effect|BSD-3-Clause, available|Low, legacy diagnostic only, fail-safe stays enabled|
|[Win32 API](https://learn.microsoft.com/en-us/windows/win32/api/)|Window identity, hooks and process control|Normal-integrity restrictions, focus can be refused|Windows SDK terms, platform docs|High, core subset|
|[SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput)|Physical key and mouse delivery|UIPI, focus races, partial delivery|Windows API, official docs|Medium–high, guarded fallback|
|[Playwright](https://playwright.dev/python/docs/locators)|Scoped semantic browser operations|Managed context/profile required, browser lifecycle overhead|Apache-2.0 code, browser binaries carry separate notices|Medium, P11|
|[Browser accessibility](https://chromedevtools.github.io/devtools-protocol/tot/Accessibility/)|Semantic browser inspection|Debug protocol permissions and version differences, not all pages accessible|Browser and protocol implementation terms, current protocol docs|Medium, browser adapter only|
|[OpenCV](https://opencv.org/license/)|Resize and tile changes, efficient native kernels|Additional binary and codec dependencies|Apache-2.0 for current code, inspect build notices|Medium, optional perception helper|
|[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)|Text regions and multilingual OCR|Heavier runtime and model downloads, Windows wheel compatibility|Apache-2.0 repository, models checked individually|Medium–high, evaluate only if simpler OCR fails|
|[Tesseract](https://github.com/tesseract-ocr/tesseract)|Local text recognition|Small icons and stylized fonts can fail, Windows binary provenance|Apache-2.0 code, trained data terms separately|Medium, optional first OCR|
|[UI detection models](https://github.com/microsoft/OmniParser)|Propose icon/button regions|Region does not establish semantic identity, weights and inference cost|Repository and weight licenses can differ|High, experiment only|
|[ONNX Runtime](https://github.com/microsoft/onnxruntime)|Optional VAD/OCR/detector acceleration|Operator and execution-provider compatibility, GPU builds differ|MIT with dependencies, available|Medium–high, only for selected model|
|[Whisper](https://github.com/openai/whisper)|Local multilingual transcription|Chunking and decode latency, not inherently streaming|MIT code/weights as published, available|Medium, local option|
|[faster-whisper](https://github.com/SYSTRAN/faster-whisper)|CTranslate2 optimized transcription|CUDA/runtime constraints, accuracy and speed depend on configuration|MIT, dependency/model notices separately|Medium, preferred local ASR experiment|
|[WebRTC VAD](https://webrtc.googlesource.com/src/+/refs/heads/main/common_audio/vad/)|Cheap speech activity detection|Frame format/rates fixed, noise and no semantics|WebRTC BSD-style notices, wrapper license separately|Low–medium, alternative|
|[Silero VAD](https://github.com/snakers4/silero-vad)|Local neural speech segmentation|Adds model runtime and threshold calibration|MIT, available|Medium, preferred VAD experiment|
|[Realtime speech APIs](05_AI_MODEL_COMPARISON.md#adapter-implementation-plan)|Cloud full-duplex speech and transcription|Network, privacy, quota, billing and model-specific interruptions|Provider service terms, current docs|Medium, optional P08|
|[Local TTS](https://learn.microsoft.com/en-us/previous-versions/windows/desktop/ms723627(v=vs.85))|Installed Windows speech output without model upload|Voice availability and naturalness differ, older SAPI docs|Windows/voice terms, platform interface available|Low–medium, optional baseline|
|[Piper](https://github.com/OHF-Voice/piper1-gpl)|Local neural TTS option|Additional weights and licensing obligations|Current maintained project identifies GPL-3.0, voice licenses separately|Medium, defer distribution decision|
|[FastAPI](https://github.com/fastapi/fastapi)|Optional externally separated service API|Unneeded local HTTP attack surface for MVP|MIT, available|Medium, not required|
|[WebSockets](https://datatracker.ietf.org/doc/html/rfc6455)|Provider stream transport|Queue bounds and cancellation are application duties|Protocol standard, client implementation license separate|Medium, Live adapter|
|[WebRTC](https://webrtc.org/)|Provider low-latency media transport|Negotiation and network complexity|BSD-style source notices, provider terms separate|High, only supported provider route|
|[asyncio](https://docs.python.org/3/library/asyncio.html)|Coordinator tasks and nonblocking provider I/O|Blocking work still needs isolated owners|Python standard-library terms, official docs|Medium, core|
|[gRPC](https://github.com/grpc/grpc)|Versioned RPC for larger distributed service|Generated stubs and HTTP/2 unnecessary locally|Apache-2.0, available|Medium–high, defer|
|[Named pipes](https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipes)|Private control messages between helpers|Explicit ACL, peer validation and bounded envelopes needed|Windows API, official docs|Medium–high, core|
|[Shared memory](https://learn.microsoft.com/en-us/windows/win32/memory/sharing-files-and-memory)|Bounded pixel transfer without message copies|Ownership, stale references and cleanup races|Windows API, official docs|High, core|
|[SQLite](https://www.sqlite.org/copyright.html)|Optional local preference and summary store|Single writer, journal and backup privacy|Public-domain dedication, official documentation|Low–medium, P12|
|JSON|Versioned config and conceptual contracts|No secrets, strict bounds and validation required|Format has no runtime dependency license, parser terms apply|Low, core|
|[Vector database](https://github.com/chroma-core/chroma)|Semantic history retrieval|Extra model, storage and deletion burden, no MVP need|Chroma Apache-2.0, alternatives vary|Medium, deferred|
|[Local protected storage](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)|DPAPI protection for keys and sensitive values|Same-user compromise and backups remain separate concerns|Windows API, official docs|Medium, core vault before cloud|

The capture-specific WGC, DDA, D3D11/12, DXGI, MSS, DXcam, FFmpeg and hardware-encoding comparisons are in [screen technologies](04_SCREEN_STREAMING.md#technologies-and-transport). Packaging and model-weight licensing remain separate decisions.

## Mandatory capability override

The weighted scores remain engineering comparisons. They cannot override the mandatory live requirement. Sampled Gemini, Responses, Claude and Ollama routes are non-compliant as the primary live observer. Native streaming candidates require qualification under the [provider audit](05_AI_MODEL_COMPARISON.md#mandatory-live-monitoring-capability-audit). A low cost or high reuse score cannot compensate for a missing capability. The earlier MVP below describes an optional non-compliant prototype until the live gates pass.

## Final stack

The MVP uses a pinned x64 Python, PySide6, Pydantic, asyncio, pywin32/comtypes where required, C++/WinRT with D3D11/WGC and isolated UIA, restricted pipes/shared memory, DPAPI, an early native media feasibility slice and optional, explicitly non-compliant sampled Gemini or local Ollama guidance. Start with one window and Guide mode. Add guarded SendInput only after the safety milestone.

The broader release requires a qualified live observer and adds, explicit alternate providers, optional local ASR/VAD/TTS, scoped Playwright, SQLite preferences and a reproducible portable package. Add ONNX or heavier OCR only after a measured accuracy gap. Keep D3D12, FastAPI, gRPC, a vector database and a UI rewrite out of the core dependency set. Production readiness depends on X1–X8 and G01–G07, dependency licensing and real application evidence.
