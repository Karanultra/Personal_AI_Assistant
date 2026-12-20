# Reference register

## Scope and dates

Sources were consulted on 19 December 2026. Publication dates are stated where established. Rolling documentation and branch links may change. A source's availability does not prove account entitlement, local compatibility or operational performance. Exact Freefall provenance is pinned in its report. No downloaded repository code was run.

Detailed claims carry adjacent links in their owning documents. This register groups the main primary sources without duplicating all claims or attributing private implementation details to public APIs.

|Group|Primary sources|Date and evidence use|
|---|---|---|
|Skydive product|[Launch and engineering account](https://openai.com/index/meet-skydive/), [Learn guide](https://learn.chatgpt.com/docs/features/skydive), [Help controls](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows)|Launch 14 Dec 2026, Windows update 18 Dec. Guides rolling. Documented product behavior.|
|Skydive safety and model|[Safety appendix](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive), [preserved dated bibliography](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#17-references)|Parent card 26 Oct 2026, later product additions. Private details remain unknown.|
|Windows capture|[WGC](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture), [Desktop Duplication](https://learn.microsoft.com/en-us/windows/win32/direct3ddxgi/desktop-dup-api), [D3D12](https://learn.microsoft.com/en-us/windows/win32/direct3d12/directx-12-programming-guide)|Rolling platform documentation, public API capability.|
|Windows control|[UIA threading](https://learn.microsoft.com/en-us/windows/win32/winauto/uiauto-threading), [SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput), [foreground rules](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setforegroundwindow), [DPI](https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows)|Rolling, thread/focus/security constraints.|
|Local IPC and keys|[Pipe security](https://learn.microsoft.com/en-us/windows/win32/ipc/named-pipe-security-and-access-rights), [shared memory](https://learn.microsoft.com/en-us/windows/win32/memory/sharing-files-and-memory), [DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata)|Rolling, established implementation interfaces.|
|Gemini|[Model catalog](https://ai.google.dev/gemini-api/docs/models), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [Live Interactions](https://ai.google.dev/gemini-api/docs/live-api/live-interactions), [limits](https://ai.google.dev/gemini-api/docs/rate-limits), [terms](https://ai.google.dev/gemini-api/terms)|Rolling. Exact model cards and current examples in the provider plan.|
|OpenAI API|[Terra model](https://developers.openai.com/api/docs/models/gpt-6.1-terra), [computer use](https://developers.openai.com/api/docs/guides/tools-computer-use), [Live delegation](https://developers.openai.com/api/docs/guides/live-delegation)|Rolling API capabilities, separate from Skydive's private runtime.|
|Claude|[Models](https://platform.claude.com/docs/en/about-claude/models/overview), [computer use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool), [limits](https://platform.claude.com/docs/en/api/rate-limits)|Rolling, tool/version compatibility and account limits.|
|OpenRouter|[API](https://openrouter.ai/docs/api/reference/overview), [routing](https://openrouter.ai/docs/guides/routing/provider-selection), [privacy](https://openrouter.ai/docs/guides/privacy/logging)|Rolling, broker-specific capability and data-recipient controls.|
|Local inference|[Ollama chat](https://docs.ollama.com/api/chat), [structured output](https://docs.ollama.com/capabilities/structured-outputs), [Qwen3.5 4B](https://huggingface.co/Qwen/Qwen3.5-4B), [MiniCPM-o](https://huggingface.co/openbmb/MiniCPM-o-4_5/blob/main/README.md)|Rolling model/runtime artifacts, exact weights and licenses must be pinned.|
|Freefall|[Pinned commit](https://github.com/walidboulanouar/freefall/commit/67d375713405aab12cea4bc5eadab121d822af71), [full source audit](FREEFALL_SOURCE_ANALYSIS.md#revision-and-method)|Commit authored 18 Dec 2026 07:10:24 UTC, inspected 19 Dec.|
|Other public agents|[Repository/source comparison](08_OPEN_SOURCE_RESEARCH.md#repository-comparisons)|Links identify source samples, license and maintenance limits. Most branch samples are unpinned.|
|Planning research|[ReAct](https://arxiv.org/abs/2210.03629), [OSWorld](https://github.com/xlang-ai/OSWorld), [GUI-Actor](https://github.com/microsoft/GUI-Actor)|ReAct 2022, OSWorld 2024, GUI-Actor 2025 research context. No benchmark reproduced here.|
|Technology libraries|[Complete catalog](07_WINDOWS_TECH_STACK.md#technology-catalog)|Upstream references for languages, frameworks, CV, audio, transport and storage.|
|Licensing|[Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0), [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html), [Qt distribution obligations](https://www.qt.io/development/open-source-lgpl-obligations)|Current published terms, applied to proposed release decisions.|
|Build and distribution|[GitHub secure workflows](https://docs.github.com/en/actions/reference/security/secure-use), [MSIX](https://learn.microsoft.com/en-us/windows/msix/overview), [Windows 10 lifecycle](https://learn.microsoft.com/en-us/lifecycle/products/windows-10-home-and-pro)|Rolling guidance and published lifecycle dates.|
|USD/INR conversion|[NSE reference-rate statistics](https://www.nseindia.in/report-detail/rbi-reference-rate-statistics)|18 Dec 2026 example used in cost plan, rolling page. Not a live bank quote.|

## Limitations

The original research records unavailable direct video retrieval and secondary artifact reports. This extension preserves those limits. Open Interpreter's selected source fetches failed and are documented in [retrieval limits](08_OPEN_SOURCE_RESEARCH.md#retrieval-limits). Provider availability means an official listing was accessible, with no authenticated probe. Hardware timing, accuracy, cancellation latency and spend remain unmeasured. The separate master prompt promised by the user remains pending.


## Mandatory live amendment sources

The [official provider matrix](05_AI_MODEL_COMPARISON.md#official-provider-evidence) records the model, endpoint, input form, correction behavior and source for every proposed route. Sources were checked on 19 December 2026. The 20 December planning audit adds no authenticated API or runtime result. Canonical Google thinking and OpenAI WebRTC pages resolved the two initially inaccessible legacy/guessed URLs. Model awareness remains a behavioral acceptance requirement, independently of documented transport support.
