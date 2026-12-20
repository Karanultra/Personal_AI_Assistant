# Architecture decisions

All decisions are proposed for future implementation. The [weighted evaluation](docs/planning/07_WINDOWS_TECH_STACK.md#evaluation-method) provides the selection criteria. The preserved baseline remains valid except for explicitly recorded extensions and effort estimates.

|ID|Decision and reason|Alternatives considered|Revisit condition|
|---|---|---|---|
|ADR-01|Continue existing Python/PySide6 shell to retain useful UI/adapters.|Full WPF, WinUI, Electron or Tauri rewrite.|Measured UI/platform blocker that cannot be isolated.|
|ADR-02|Separate native capture, UIA ownership and local input revocation from model work.|Single Python loop, one blocking GUI worker.|X1/X5 show the proposed boundaries are insufficient.|
|ADR-03|WGC/D3D11 for selected-window continuous observation.|Desktop Duplication, MSS, DXcam, D3D12.|Source compatibility or measured performance gap. Never widen scope silently.|
|ADR-04|C++/WinRT native helpers with strict resource ownership.|Rust/windows-rs or managed C# helper.|Rust materially lowers verified build/maintenance effort. Freefall provides source evidence.|
|ADR-05|One async state owner and one serialized mutation gate.|Independent competing agents or legacy fallback executor.|Read-only parallelism may expand, authority remains singular.|
|ADR-06|UIA/managed browser semantics before physical coordinates.|Pixel-only automation.|Actual app semantics unavailable, then visual grounding must pass X2.|
|ADR-07|Gemini request baseline, Live as separately validated mode, optional local Ollama.|OpenAI, Claude, OpenRouter, custom/local VLM.|Equal-workload outcome, cost and privacy evidence favors another provider.|
|ADR-08|Strict proposals and locally stamped authority, independent verification.|Free-form tool execution and success from API receipt.|No relaxation for unsupported apps. Add explicit contracts instead.|
|ADR-09|Independent Stop, explicit Resume, scope and consequential review.|Model-controlled cancellation or permission.|Only improve usability while preserving required control semantics.|
|ADR-10|RAM task state, opt-in protected preferences and short redacted history.|Persistent full media/context or vector database.|A demonstrated retrieval need with explicit retention design.|
|ADR-11|Portable Windows 11 x64 first, separate Windows 10 compatibility.|Installer first or simultaneous architectures.|Packaging trial and user demand support additional targets.|
|ADR-12|Extend documentation with 20 Windows diagrams and task-level plans.|Rewrite the original research and roadmap.|Reconcile diagram naming when the promised master prompt arrives.|

The current extension adds alternate-provider tasks, conceptual action schemas, queue capacities, retention policy, release design and experiment protocols. It records the 305-hour expanded estimate. It does not implement any decision.


## ADR-13 Mandatory ongoing live understanding

Updated 20 December 2026 in response to the user's explicit planning amendment. Qualify C1–C6 separately and require G01–G07 before claiming a live product. The earlier image-request and periodic-JPEG paths are non-compliant fallbacks. Keep them available only with explicit mode disclosure and user choice.

Investigate native Gemini Live 1 streaming first, subject to provider/account evidence and observed in-flight visual awareness. GPT-Live-1.2 and local duplex inference are alternatives with their own unresolved integration limits. No complete route is currently qualified. Keep release blocked instead of weakening the requirement.

Pull capability and read-only streaming work forward. The revised checklist has 64 unchecked tasks totaling 350 estimated hours. Preserve the original research and record the main plan's amendment as authorized by the user's request. No development or testing has begun.
