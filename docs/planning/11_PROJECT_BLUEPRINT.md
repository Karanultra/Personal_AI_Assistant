# Proposed repository and interfaces

## Layout

This is the proposed complete authored file set for the first release. Paths in the table are relative to the repository root and are proposals unless already present. Directory prefixes define ownership. Use Python namespace packages with explicit package discovery, or add empty package markers during packaging. Build outputs, local media, secrets and generated SDK files are excluded. Milestone and task IDs join to the [checklist](../../IMPLEMENTATION_CHECKLIST.md). The [contract catalog](06_AGENT_INTELLIGENCE.md) defines typed records. Repeated files have more than one responsibility or delivery stage.

```text
  .github/workflows/checks.yml
  .github/workflows/release.yml
  .gitignore
  CONTRIBUTING.md
  LICENSE
  README.md
  SECURITY.md
  THIRD_PARTY_NOTICES.md
  agent_engine.py
  audio/output.py
  audio/session.py
  audio/transcribe.py
  audio/vad.py
  config.py
  desktop_ui/approval.py
  desktop_ui/onboarding.py
  desktop_ui/overlay.py
  desktop_ui/panel.py
  desktop_ui/preview.py
  desktop_ui/review.py
  desktop_ui/settings.py
  desktop_ui/tray.py
  desktop_ui/watchdog.py
  docs/manual-validation.md
  docs/privacy.md
  docs/support.md
  docs/user-guide.md
  guardrails.py
  main.py
  native/automation_host/CMakeLists.txt
  native/automation_host/control.cpp
  native/automation_host/events.cpp
  native/automation_host/held.cpp
  native/automation_host/input.cpp
  native/automation_host/main.cpp
  native/automation_host/tree.cpp
  native/capture_host/CMakeLists.txt
  native/capture_host/frames.cpp
  native/capture_host/main.cpp
  native/capture_host/stream.cpp
  native/common/channel.hpp
  packaging/AppxManifest.xml
  packaging/dependencies.lock
  packaging/portable.spec
  packaging/updates.md
  perception/affordances.py
  perception/frames.py
  perception/fusion.py
  perception/geometry.py
  perception/ocr.py
  perception/privacy.py
  perception/sampling.py
  providers/anthropic.py
  providers/base.py
  providers/catalog.py
  providers/custom.py
  providers/gemini.py
  providers/gemini_live.py
  providers/live_transport.py
  providers/local_vlm.py
  providers/manager.py
  providers/ollama.py
  providers/openai.py
  providers/openrouter.py
  providers/usage.py
  requirements.txt
  runtime/browser.py
  runtime/clipboard.py
  runtime/commerce.py
  runtime/communication.py
  runtime/context.py
  runtime/contracts.py
  runtime/dispatch.py
  runtime/document.py
  runtime/events.py
  runtime/evidence.py
  runtime/files.py
  runtime/generate.py
  runtime/goals.py
  runtime/grants.py
  runtime/handoff.py
  runtime/integrations.py
  runtime/interrupt.py
  runtime/ipc.py
  runtime/launch.py
  runtime/lifecycle.py
  runtime/limits.py
  runtime/metrics.py
  runtime/planner.py
  runtime/policy.py
  runtime/recovery.py
  runtime/references.py
  runtime/scheduler.py
  runtime/selection.py
  runtime/session.py
  runtime/system_controls.py
  runtime/tabs.py
  runtime/transfers.py
  runtime/verify.py
  runtime/windows.py
  storage/pending.py
  storage/preferences.py
  storage/secrets.py
  tool_registry.py
  tools/app_lifecycle.py
  tools/web_playwright.py
  voice_engine.py
```

## File contracts

For documentation and manifest rows the named artifact replaces a class. Each responsibility refers to the relevant operation as a whole. Module dependencies indicate collaborators, not a requirement to import every library in each file.

|File|Proposed classes, methods or artifact|Responsibility|Depends on|Input → output|Milestone and task|
|---|---|---|---|---|---|
|`.github/workflows/checks.yml`|Dependency resolution and CI gates|Reconcile clean source inventory and lock platform groups|Toolchain pins, SBOM|Reviewed sources and manifests → versioned release candidate|P15-T01|
|`.github/workflows/release.yml`|Release workflow and update policy|Separate build and approval. Require signed update metadata or use manual releases only|Protected environment, signed artifacts|Reviewed sources and manifests → versioned release candidate|P15-T03|
|`.gitignore`|Release inventory and dependency groups (documentation)|Map imports and optional packages. Exclude databases, recordings and keys|workspace + Git index|Launch settings → idle status or reason|P01-T01|
|`CONTRIBUTING.md`|Publication review and user guide|Document permissions, offline limits, provider costs and uninstall|Ownership review and manual evidence|Reviewed sources and manifests → versioned release candidate|P15-T04|
|`LICENSE`|Publication review and user guide|Document permissions, offline limits, provider costs and uninstall|Ownership review and manual evidence|Reviewed sources and manifests → versioned release candidate|P15-T04|
|`README.md`|Release inventory and dependency groups (documentation)|Map imports and optional packages. Exclude databases, recordings and keys|workspace + Git index|Launch settings → idle status or reason|P01-T01|
|`README.md`|Publication review and user guide|Document permissions, offline limits, provider costs and uninstall|Ownership review and manual evidence|Reviewed sources and manifests → versioned release candidate|P15-T04|
|`SECURITY.md`|Policy.assess, GrantStore.consume|Trace every mutating path and preserve a denial record|Threat model and reviewed action list|Policy and real evidence → release decision|P14-T01|
|`THIRD_PARTY_NOTICES.md`|Publication review and user guide|Document permissions, offline limits, provider costs and uninstall|Ownership review and manual evidence|Reviewed sources and manifests → versioned release candidate|P15-T04|
|`agent_engine.py`|AgentEngine.process_query|Close legacy bypasses and deny unknown effects including shortcut equivalents|Effect taxonomy|Effect and scope → ephemeral grant or denial|P05-T01|
|`audio/output.py`|VoiceOutput.stop|Cancel speech playback and old grants at correction onset|Optional faster-whisper, local TTS|Audio, frames and corrections → live events or cancellation|P08-T03|
|`audio/session.py`|AudioSession.capture|Require explicit device grant. Bound PCM, detect gaps and discard revoked audio|PyAudio, energy detection|Audio, frames and corrections → live events or cancellation|P08-T01|
|`audio/transcribe.py`|Transcriber.partial|Cancel speech playback and old grants at correction onset|Optional faster-whisper, local TTS|Audio, frames and corrections → live events or cancellation|P08-T03|
|`audio/vad.py`|VoiceDetector.update|Require explicit device grant. Bound PCM, detect gaps and discard revoked audio|PyAudio, energy detection|Audio, frames and corrections → live events or cancellation|P08-T01|
|`config.py`|ProviderSettings.resolve|Complete before P04-T02 and P04-T04. Keep handles only in settings|User DPAPI, configuration validation|settings + secret handle → validated provider profile|P05-T04|
|`desktop_ui/approval.py`|ReviewDialog.present|Bind the exact effect and destination, invalidate on changes|Local UI, monotonic expiry|Effect and scope → ephemeral grant or denial|P05-T02|
|`desktop_ui/onboarding.py`|Onboarding.choose|Offer Guide first, source selection, accessible controls and keyboard shortcuts|PySide6, RegisterHotKey|UI event and state → view or user intent|P09-T01|
|`desktop_ui/overlay.py`|GuideOverlay.mark, GuideOverlay.clear|Show only a current region. Disable mutation at dispatcher boundary|PySide6, geometry|Filtered view and goal → guidance or refusal|P04-T03|
|`desktop_ui/overlay.py`|GuideOverlay.follow, GuideOverlay.dismiss|Align marks and pointer with live geometry, remove invalid marks, keep badge|DPI mapping|UI event and state → view or user intent|P09-T03|
|`desktop_ui/panel.py`|Panel.steer|Separate capture, listening, current effect, risk, progress and usage|Session state, provider catalog|UI event and state → view or user intent|P09-T02|
|`desktop_ui/preview.py`|Preview.present|Display the newest copy and distinct acquisition and display counters|Qt queued signals, QPC|Source grant → timed frame or capture error|P02-T04|
|`desktop_ui/settings.py`|Settings.apply|Separate capture, listening, current effect, risk, progress and usage|Session state, provider catalog|UI event and state → view or user intent|P09-T02|
|`desktop_ui/tray.py`|Tray.activate|Offer Guide first, source selection, accessible controls and keyboard shortcuts|PySide6, RegisterHotKey|UI event and state → view or user intent|P09-T01|
|`desktop_ui/watchdog.py`|UiWatchdog.expire|Revoke first, recover controls on deadline, ignore late replies|Qt timers|deadline → recovered controls and cancellation|P01-T03|
|`docs/manual-validation.md`|Support matrix and evidence register|Track OS, model, input mode and failure mode separately|Signed-off user observations|Policy and real evidence → release decision|P14-T04|
|`docs/privacy.md`|SecretVault.clear, MemoryManager.expire|Review persisted fields, exports and reset boundaries|Storage and egress inventory|Policy and real evidence → release decision|P14-T03|
|`docs/support.md`|Support matrix and evidence register|Track OS, model, input mode and failure mode separately|Signed-off user observations|Policy and real evidence → release decision|P14-T04|
|`docs/user-guide.md`|Publication review and user guide|Document permissions, offline limits, provider costs and uninstall|Ownership review and manual evidence|Reviewed sources and manifests → versioned release candidate|P15-T04|
|`guardrails.py`|GuardrailManager.check_and_authorize|Close legacy bypasses and deny unknown effects including shortcut equivalents|Effect taxonomy|Effect and scope → ephemeral grant or denial|P05-T01|
|`main.py`|AssistantMainWindow.start|Construct only the idle coordinator. Defer legacy imports and hardware access|PySide6|Launch settings → idle status or reason|P01-T02|
|`native/automation_host/CMakeLists.txt`|AutomationHost.start, UiaReader.read|Isolate a windowless worker. Return bounded, plain descriptors and focus identity|Win32 UIA, COM MTA|Frame and native controls → target or abstention|P03-T01|
|`native/automation_host/control.cpp`|StopGate.revoke|Separate stop listener from UIA and inference. Distinguish own and physical input|Win32 hotkey, interlocked state|key or takeover → stop latch and revision|P05-T03|
|`native/automation_host/control.cpp`|StopGate.revoke|Check cancellation during delayed and segmented operations|Current release build|key or takeover → stop latch and revision|P14-T02|
|`native/automation_host/events.cpp`|UiaEvents.subscribe|Watch focus, layout, structure, close and password state. Remove handlers on owner|WinEvent, UIA|Frame and native controls → target or abstention|P03-T02|
|`native/automation_host/held.cpp`|HeldInput.release_owned, HeldInput.step|Track modifiers and mouse ownership per interruptible segment|Win32 input|Grant and current target → receipt and readback|P06-T02|
|`native/automation_host/input.cpp`|InputPort.apply|Re-read target, check occlusion, integrity and cancellation at last responsible moment|UIA, SendInput, local grant|Grant and current target → receipt and readback|P06-T01|
|`native/automation_host/input.cpp`|InputPort.drag|Check drag path, endpoints, keyboard chords and post-scroll target|Scroll patterns and interruptible pointer events|Permitted page and path → evidence or blocked edit|P11-T02|
|`native/automation_host/main.cpp`|AutomationHost.start, UiaReader.read|Isolate a windowless worker. Return bounded, plain descriptors and focus identity|Win32 UIA, COM MTA|Frame and native controls → target or abstention|P03-T01|
|`native/automation_host/tree.cpp`|AutomationHost.start, UiaReader.read|Isolate a windowless worker. Return bounded, plain descriptors and focus identity|Win32 UIA, COM MTA|Frame and native controls → target or abstention|P03-T01|
|`native/capture_host/CMakeLists.txt`|CaptureHost.start|Validate feature support, user picker and one explicitly selected surface|Windows SDK, C++/WinRT, MSVC|Source grant → timed frame or capture error|P02-T01|
|`native/capture_host/frames.cpp`|FramePool.publish|Timestamp valid content, publish generations and reference-count three slots|WGC, D3D11, mapping|Source grant → timed frame or capture error|P02-T02|
|`native/capture_host/main.cpp`|CaptureHost.stop|Validate feature support, user picker and one explicitly selected surface|Windows SDK, C++/WinRT, MSVC|Source grant → timed frame or capture error|P02-T01|
|`native/common/channel.hpp`|Channel.validate|Bind one peer to the session, bound lengths and reject wrong versions|Windows ACL, named pipes|session envelope → checked reader/writer|P02-T03|
|`packaging/AppxManifest.xml`|Portable folder and signed MSIX definitions|Package helpers with matching protocol and explicit x64 requirements|Windows SDK and approved signer|Reviewed sources and manifests → versioned release candidate|P15-T02|
|`packaging/dependencies.lock`|Dependency resolution and CI gates|Reconcile clean source inventory and lock platform groups|Toolchain pins, SBOM|Reviewed sources and manifests → versioned release candidate|P15-T01|
|`packaging/portable.spec`|Portable folder and signed MSIX definitions|Package helpers with matching protocol and explicit x64 requirements|Windows SDK and approved signer|Reviewed sources and manifests → versioned release candidate|P15-T02|
|`packaging/updates.md`|Release workflow and update policy|Separate build and approval. Require signed update metadata or use manual releases only|Protected environment, signed artifacts|Reviewed sources and manifests → versioned release candidate|P15-T03|
|`perception/frames.py`|FrameReader.latest|Timestamp valid content, publish generations and reference-count three slots|WGC, D3D11, mapping|Source grant → timed frame or capture error|P02-T02|
|`perception/fusion.py`|Grounder.resolve|Rank current unique semantics, then local visible text regions. Preserve uncertainty|UIA, optional Tesseract|Frame and native controls → target or abstention|P03-T04|
|`perception/geometry.py`|DisplayMap.to_desktop, DisplayMap.invalidate|Invert crop, scaling, letterboxing and virtual desktop origin|Per-monitor DPI, Win32|Frame and native controls → target or abstention|P03-T03|
|`perception/ocr.py`|OcrReader.regions|Rank current unique semantics, then local visible text regions. Preserve uncertainty|UIA, optional Tesseract|Frame and native controls → target or abstention|P03-T04|
|`perception/privacy.py`|Disclosure.filter|Define schema version and gate both pixels and text before export|Pydantic, UIA|sensitive regions → exportable subset or local-only|P04-T01|
|`perception/privacy.py`|Disclosure.inspect|Prevent visible page instructions granting action rights|Origin labels and destination binding|sensitive regions → exportable subset or local-only|P11-T04|
|`perception/sampling.py`|Sampler.select|Reduce optional OCR and sampled fallback load only. Preserve native input and awareness gates|Frame changes, focus and budget|Timing and usage events → aggregate or load limit|P13-T02|
|`providers/anthropic.py`|ClaudeAdapter.propose|Normalize Messages content blocks and tool result IDs. Apply common policy and account usage|Provider manager and per-route policies|Task history or provider input → summary or typed response|P12-T05|
|`providers/base.py`|ProviderSession.propose|Require P05-T04 before authentication. Use optional sampled Guide only and buffer complete output|google-genai, credential vault|Filtered view and goal → guidance or refusal|P04-T02|
|`providers/catalog.py`|ModelCatalog.resolve|Close streams and reset revision before any approved change|Capability metadata, session ID|Audio, frames and corrections → live events or cancellation|P08-T04|
|`providers/custom.py`|CustomAdapter.propose|Normalize declared schema and endpoint trust policy. Apply common policy and account usage|Provider manager and per-route policies|Task history or provider input → summary or typed response|P12-T07|
|`providers/gemini.py`|GeminiAdapter.stream|Require P05-T04 before authentication. Use optional sampled Guide only and buffer complete output|google-genai, credential vault|Filtered view and goal → guidance or refusal|P04-T02|
|`providers/gemini_live.py`|GeminiLiveAdapter.open|Bind an approved native video track to a candidate session. Never promote periodic JPEG submission.|LiveTransport, candidate WebRTC SDK and route qualification|Bounded approved video and corrections → correlated events or revocation|P04-T04, P08-T02|
|`providers/local_vlm.py`|LocalVision.describe|On-device interpretation with capability and resource checks|Local model manifest, runtime isolation|Task history or provider input → summary or typed response|P12-T03|
|`providers/manager.py`|ProviderManager.switch|Close streams and reset revision before any approved change|Capability metadata, session ID|Audio, frames and corrections → live events or cancellation|P08-T04|
|`providers/ollama.py`|OllamaAdapter.propose|On-device interpretation with capability and resource checks|Local model manifest, runtime isolation|Task history or provider input → summary or typed response|P12-T03|
|`providers/openai.py`|ResponsesAdapter.propose|Normalize Responses function arguments by call ID. Apply common policy and account usage|Provider manager and per-route policies|Task history or provider input → summary or typed response|P12-T04|
|`providers/openrouter.py`|RouterAdapter.propose|Normalize approved upstream IDs and routing restrictions. Apply common policy and account usage|Provider manager and per-route policies|Task history or provider input → summary or typed response|P12-T06|
|`providers/usage.py`|UsageLedger.reserve|Reserve streaming media duration and reasoning usage before sending. Pause on quota loss.|Native session usage, account limits|Usage events → reconciled spend or budget pause|P08-T02|
|`providers/usage.py`|UsageLedger.reconcile|Measure capture, age, model, dispatch, outcome and cost separately|Monotonic timestamps and returned usage|provider usage → reconciled spend or budget pause|P13-T01|
|`requirements.txt`|Release inventory and dependency groups (documentation)|Map imports and optional packages. Exclude databases, recordings and keys|workspace + Git index|Launch settings → idle status or reason|P01-T01|
|`runtime/browser.py`|BrowserPort.resolve|Limit origins and frame identity, require approval on redirects|Playwright, managed profile|Permitted page and path → evidence or blocked edit|P11-T01|
|`runtime/context.py`|ContextManager.compact|Keep essential evidence references and opt-in preferences, expire the rest|Local SQLite, DPAPI|evidence and budget → bounded context|P12-T01|
|`runtime/contracts.py`|ActionEnvelope.parse|Define schema version and gate both pixels and text before export|Pydantic, UIA|proposal bytes → parsed union or rejection|P04-T01|
|`runtime/dispatch.py`|Dispatcher.commit|Re-read target, check occlusion, integrity and cancellation at last responsible moment|UIA, SendInput, local grant|Grant and current target → receipt and readback|P06-T01|
|`runtime/dispatch.py`|Dispatcher.scroll|Check drag path, endpoints, keyboard chords and post-scroll target|Scroll patterns and interruptible pointer events|Permitted page and path → evidence or blocked edit|P11-T02|
|`runtime/document.py`|DocumentWorkflow.save, DocumentWorkflow.verify|Use the requested editor and verify the saved file. Deny overwrite by default|Approved path, editor, evidence|Permitted page and path → evidence or blocked edit|P11-T03|
|`runtime/events.py`|EventManager.publish|Order by revision and priority, reject late work and reserve control capacity|asyncio, single state owner|versioned event → coalesced queue item|P07-T02|
|`runtime/evidence.py`|EvidenceLedger.record|Compare expected content and active document after delivery|Fresh UIA or independent readback|Grant and current target → receipt and readback|P06-T03|
|`runtime/generate.py`|ActionGenerator.next|Decompose constraints into independently verifiable outcomes. Propose one eligible step|Current goal, provider|Goal and evidence → next proposal or terminal status|P07-T01|
|`runtime/grants.py`|GrantStore.consume|Bind the exact effect and destination, invalidate on changes|Local UI, monotonic expiry|effect digest → one-use decision|P05-T02|
|`runtime/grants.py`|Policy.assess, GrantStore.consume|Trace every mutating path and preserve a denial record|Threat model and reviewed action list|effect digest → one-use decision|P14-T01|
|`runtime/handoff.py`|AppHandoff.transfer|Bind real calculator result and a new destination grant, avoiding clipboard by default|Identity, scope and ledger|Source evidence and target grant → verified transfer or partial|P10-T02|
|`runtime/handoff.py`|AppHandoff.block|Retain first app evidence when second scope is denied|Outcome predicates|Source evidence and target grant → verified transfer or partial|P10-T03|
|`runtime/interrupt.py`|InterruptManager.pause|Separate stop listener from UIA and inference. Distinguish own and physical input|Win32 hotkey, interlocked state|physical or voice event → revoked epoch|P05-T03|
|`runtime/interrupt.py`|InterruptManager.correct|Retain completed conditions still relevant and revoke superseded grants|Revisions and evidence|physical or voice event → revoked epoch|P12-T02|
|`runtime/interrupt.py`|InterruptManager.pause|Check cancellation during delayed and segmented operations|Current release build|physical or voice event → revoked epoch|P14-T02|
|`runtime/ipc.py`|LocalChannel.connect|Bind one peer to the session, bound lengths and reject wrong versions|Windows ACL, named pipes|validated peer and bytes → scoped message or disconnect|P02-T03|
|`runtime/launch.py`|Launcher.open|Enforce one five-second deadline and revoke on expiry|Win32 direct process or approved UWP URI|Source evidence and target grant → verified transfer or partial|P10-T01|
|`runtime/lifecycle.py`|Lifecycle.close|Revoke first, recover controls on deadline, ignore late replies|Qt timers|close intent → released owners|P01-T03|
|`runtime/limits.py`|Limits.admit|Check every predicate, preserve partial progress and cap duration|Time and effect budgets|deadline and counters → admission decision|P07-T04|
|`runtime/limits.py`|Limits.shed_load|Reduce quality before queue growth, pause before safety degradation|Provider and memory counters|deadline and counters → admission decision|P13-T03|
|`runtime/metrics.py`|Timelines.record|Display the newest copy and distinct acquisition and display counters|Qt queued signals, QPC|timestamps → latency percentiles|P02-T04|
|`runtime/metrics.py`|Timelines.percentiles|Measure capture, age, model, dispatch, outcome and cost separately|Monotonic timestamps and returned usage|timestamps → latency percentiles|P13-T01|
|`runtime/planner.py`|TaskPlanner.revise|Decompose constraints into independently verifiable outcomes. Propose one eligible step|Current goal, provider|Goal and evidence → next proposal or terminal status|P07-T01|
|`runtime/planner.py`|TaskPlanner.reconcile|Retain completed conditions still relevant and revoke superseded grants|Revisions and evidence|Task history or provider input → summary or typed response|P12-T02|
|`runtime/policy.py`|Policy.assess|Close legacy bypasses and deny unknown effects including shortcut equivalents|Effect taxonomy|Effect and scope → ephemeral grant or denial|P05-T01|
|`runtime/policy.py`|Policy.check_origin|Prevent visible page instructions granting action rights|Origin labels and destination binding|Permitted page and path → evidence or blocked edit|P11-T04|
|`runtime/policy.py`|Policy.assess, GrantStore.consume|Trace every mutating path and preserve a denial record|Threat model and reviewed action list|Policy and real evidence → release decision|P14-T01|
|`runtime/recovery.py`|RecoveryManager.classify, RecoveryManager.replan|Handle busy UI, popup, stale target, unknown effect and retry limits|Evidence ledger|Goal and evidence → next proposal or terminal status|P07-T03|
|`runtime/scheduler.py`|Scheduler.advance|Order by revision and priority, reject late work and reserve control capacity|asyncio, single state owner|Goal and evidence → next proposal or terminal status|P07-T02|
|`runtime/session.py`|SessionController.create|Construct only the idle coordinator. Defer legacy imports and hardware access|PySide6|Launch settings → idle status or reason|P01-T02|
|`runtime/session.py`|SessionController.finish|Check every predicate, preserve partial progress and cap duration|Time and effect budgets|Goal and evidence → next proposal or terminal status|P07-T04|
|`runtime/verify.py`|Verifier.check|Compare expected content and active document after delivery|Fresh UIA or independent readback|expected effect and fresh state → Verdict|P06-T03|
|`runtime/verify.py`|Verifier.cross_app|Retain first app evidence when second scope is denied|Outcome predicates|expected effect and fresh state → Verdict|P10-T03|
|`runtime/windows.py`|WindowIndex.invalidate|Watch focus, layout, structure, close and password state. Remove handlers on owner|WinEvent, UIA|Frame and native controls → target or abstention|P03-T02|
|`storage/preferences.py`|MemoryManager.reset|Keep essential evidence references and opt-in preferences, expire the rest|Local SQLite, DPAPI|user choices → encrypted records or deletion|P12-T01|
|`storage/preferences.py`|SecretVault.clear, MemoryManager.expire|Review persisted fields, exports and reset boundaries|Storage and egress inventory|user choices → encrypted records or deletion|P14-T03|
|`storage/secrets.py`|SecretVault.load|Complete before P04-T02 and P04-T04. Keep handles only in settings|User DPAPI, configuration validation|key reference → protected key or terminal error|P05-T04|
|`storage/secrets.py`|SecretVault.clear, MemoryManager.expire|Review persisted fields, exports and reset boundaries|Storage and egress inventory|key reference → protected key or terminal error|P14-T03|
|`tool_registry.py`|ToolRegistry.execute_tool|Close legacy bypasses and deny unknown effects including shortcut equivalents|Effect taxonomy|Effect and scope → ephemeral grant or denial|P05-T01|
|`tools/app_lifecycle.py`|AppLifecycleTools.find_window|Enforce one five-second deadline and revoke on expiry|Win32 direct process or approved UWP URI|Source evidence and target grant → verified transfer or partial|P10-T01|
|`tools/web_playwright.py`|WebPlaywrightTools.get_page_snapshot|Limit origins and frame identity, require approval on redirects|Playwright, managed profile|Permitted page and path → evidence or blocked edit|P11-T01|
|`voice_engine.py`|VoiceManager.stop_listening|Cancel speech playback and old grants at correction onset|Optional faster-whisper, local TTS|Audio, frames and corrections → live events or cancellation|P08-T03|

## Live amendment file contracts

These extend the existing authored layout and remain proposed files/symbols.

|File|Classes or functions|Responsibility and dependencies|Input to output|Milestone|
|---|---|---|---|---|
|providers/live_transport.py|LiveTransport.open, publish_media, receive_events, submit_correction, close|Supported SDK/native transport, bounded in-memory media, independent control path|Approved pixels and correction revision to actual transport events or blocked state|P04-T04, P08-T02, P08-T05|
|native/capture_host/stream.cpp|StreamBridge.publish, release|Bridge redacted scoped surfaces to an eligible video transport without disk files. Actual SDK compatibility unresolved.|Leased current source to bounded native media track|P04-T04|
|native/capture_host/frames.cpp, perception/frames.py, perception/privacy.py|FramePool.release, FrameReader.latest, Disclosure.filter|P02-T04 preview, bounded leases and pre-encode privacy checks. Disable file spools, SDK dumps and image caches.|Authorized generation → redacted memory lease or discard, with release on revocation. G06 requires write tracing.|P02-T05|
|providers/catalog.py, providers/base.py|ModelCatalog.qualify, Capabilities|Document/account/implementation/test evidence for C1–C6|Exact route to supported, unsupported or unknown fields|P01-T04|
|runtime/policy.py, runtime/evidence.py|LiveCapabilityGate.admit, EvidenceLedger.record|Separate submitted and observed context, scene/stream/instruction epochs|Current evidence and grant to admit or revoke|P08-T06|
|desktop_ui/panel.py|Panel.show_capability|Visible live status and explicit fallback disclosure|Effective capability to honest mode label|P09-T04|
|runtime/metrics.py, docs/manual-validation.md|Timelines.record, release evidence register|Correlate stage times and user-run G01–G07 results|Real events to redacted measurements and release decision|P14-T05|

## General computer use contracts

These are additional responsibilities within the existing owners. The [action catalog](06_AGENT_INTELLIGENCE.md#per-action-enforcement) and [workflow matrix](14_TESTING_STRATEGY.md#workflow-acceptance-matrix) define the common admission and evidence rules. Communication and commerce modules compare consequences and outcomes across applications. They contain no named-site navigation scripts or independent input paths.

|Proposed file|Symbol or artifact|Responsibility and dependency|Input → output|Task|
|---|---|---|---|---|
|`perception/affordances.py`|AffordanceIndex.build|Discover capabilities in unfamiliar apps. UIA, Win32, visual regions|Current scene → bounded, versioned candidate set|P03-T05|
|`runtime/contracts.py`|ActionEnvelope.parse, Verdict.validate|Extend the proposal and verdict schemas. Pydantic, local ID registry|Provider arguments or receipt → validated record or denial|P04-T05|
|`storage/pending.py`|PendingEffects.reserve, reconcile|Protect consequential effects across interruptions. Policy, DPAPI, explicit storage consent|Review fingerprint and opaque nonce → unresolved marker or denial|P05-T05|
|`runtime/selection.py`|SelectionPort.resolve, verify|Control pointer and selection. UIA ranges, geometry, input ownership|Element and range references → position or selection evidence|P06-T04|
|`runtime/clipboard.py`|ClipboardPort.transfer|Constrain clipboard operations. Local clipboard sequence, policy|Approved value and selection → single-use transfer and readback|P06-T05|
|`runtime/goals.py`|GoalGraph.reconcile, choose|Plan by outcomes and evidence. Grounding, task limits, local catalog|Utterance and live facts → goals, next predicate or question|P07-T05|
|`runtime/references.py`|ReferenceSet.record, resolve|Track identity across related requests. Task ledger, scope epochs|Verified changes and follow-up → exact live set or unresolved reference|P07-T06|
|`providers/live_transport.py`|LiveTransport.check_health|Prove native transport failure handling. Native SDK, LiveCapabilityGate|Correlated stream and revision events → eligible session or revoked admission|P08-T07|
|`desktop_ui/review.py`|EffectReview.present|Review ambiguous and consequential requests. Local Qt dialog, accessible controls|Typed effect and verified facts → choice, decline or fresh review|P09-T05|
|`runtime/windows.py`|WindowIndex.discover, manage|Discover and manage windows. Win32, UIA, scoped inventory|Approved app and desired placement → actual window state or unsaved prompt|P10-T04|
|`runtime/system_controls.py`|SystemControls.resolve, read|Expose supported Windows controls. Normal desktop, visible Settings and readback|Device or process identity and desired value → actual value or unsupported|P10-T05|
|`runtime/files.py`|FileScope.resolve, rank|Resolve and organize scoped items. Approved roots, stable item IDs|Root, filters and ordering basis → item IDs or ambiguity|P10-T06|
|`runtime/files.py`|FilePort.apply, inspect|Protect file lifecycle changes. Scoped file port, independent readback|Item and destination capabilities → source and destination proof|P10-T07|
|`runtime/tabs.py`|TabIndex.diff, resolve|Track tabs by identity. Managed browser context or stable UIA identity|Profile and before/after sets → attributable tab changes|P11-T05|
|`runtime/browser.py`|BrowserPort.navigate, inspect|Navigate dynamic sites and forms. Origin checks, scoped locators|Current tab, origin and form → field evidence or blocked transition|P11-T06|
|`runtime/transfers.py`|TransferPort.bind, verify|Gate document transfers. File identities, domain grant, size and type limits|Approved item and endpoint → local artifact or remote receipt|P11-T07|
|`runtime/communication.py`|Conversation.resolve, inspect_draft|Disambiguate recipients and drafts. Grounding and local account identity|Current UI and intended contact → unique recipient and draft comparison|P11-T08|
|`runtime/communication.py`|Conversation.check_effect, reconcile|Guard sends, attachments and calls. Pending effects, reviewed identity and media grants|Reviewed action and thread → new outgoing event or unknown|P11-T09|
|`runtime/commerce.py`|Basket.compare, reconcile|Compare offerings and verify cart changes. Visible item, seller and cart identity|Item constraints and baseline → reviewed delta and live cart proof|P11-T10|
|`runtime/commerce.py`|OrderReview.bind, reconcile|Bind order review and reconciliation. Trusted review, private takeover, approved order history|Exact terms and explicit grant → one permitted effect or blocked order|P11-T11|
|`runtime/document.py`|ArtifactCheck.compare|Verify research and office artifacts. Approved editor, claim and artifact checks|Goal predicates and source references → per-artifact evidence|P11-T12|
|`runtime/document.py`|ArtifactCheck.review_edit|Scope development assistance. Editor UI, user-selected workspace, diff review|Requested change and document revision → verified diff or conflict|P11-T13|
|`runtime/integrations.py`|IntegrationCatalog.admit|Admit extensible integrations. Versioned provider and tool manifests|Reviewed optional adapter manifest → scoped catalog entry or denial|P12-T08|
|`docs/manual-validation.md`|Transfer evidence register|Evaluate unfamiliar apps and redirection. Held-out real apps, X6 evidence|User observations → app and configuration denominators|P14-T06|
|`docs/support.md`|Workflow acceptance register|Audit workflow accuracy and duplicate protection. Workflow matrix and X7 evidence|User-run evidence → eligible or withheld scope|P14-T07|
|`docs/user-guide.md`|First-run and recovery guide|Rehearse nondeveloper installation. Build artifacts, offline guide, two OS tracks|User installation evidence → documented support or withheld package|P15-T05|

## Configuration

Version profiles independently of binaries. Validate schema before loading, migrate a copy and open read-only on unknown versions. Defaults are single selected window, Guide, microphone off, cloud off, recording off, persistence off, one active task, ten-minute deadline, forty mutating actions, one safe retry, 5 s maximum launch and 15 s maximum UI recovery. Cloud budget starts at zero. Per-profile fields include provider/model, endpoint, credential reference, allowed origin, modalities, disclosure, rate limits, expiry, budget and pricing date. Separate device DPI, locale, voice device, preferred speed and hotkey choices from task authority. A profile never persists grants.

## Legacy boundaries

Keep original planning files and research. Treat `platform_tools.py`, `instagram_controller.py` and the monolithic `computer_use_agent.py` as quarantined legacy code. Only reviewed read operations from `tools/system_tools.py`, `tools/file_search.py` or `tools/vision_fallback.py` can later be wrapped. No launch side effects on import. Existing test scripts and reports provide historical context rather than a release gate. Inventory every required module against a clean checkout before distributing. Keep the independent Stop listener operational if another worker hangs.

## Scale

Start with one interactive desktop, one selected surface, one actuator and bounded media. Scale local inference into a separate optional process with its own budget before adding extra providers. Multiple monitors use independent transforms with a shared focus lease. Additional read-only analysis workers cannot grant input. A future MCP adapter must declare finite tool schemas, disclosure and origin, consume the same policy and budget, and close on session end. No generic remote desktop or shell surface.
