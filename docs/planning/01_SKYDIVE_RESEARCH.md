# Skydive evidence and Windows scope

## Preserved research

The detailed [Skydive architecture analysis](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md) remains the primary research document. Its source-by-source findings, fifteen diagrams, evidence qualifications and limitations are preserved. This file provides navigation and a Windows planning addendum, avoiding a second copy of the research.

|Topic|Exact preserved section|
|---|---|
|Product and evidence categories|[Product and evidence](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#1-product-and-evidence)|
|Conceptual components|[System architecture](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#2-system-architecture)|
|Video and capture rates|[Live monitoring](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#3-live-screen-monitoring)|
|Transport and concurrency|[Communication](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#4-communication-and-concurrency)|
|Model identity and limits|[Multimodal model](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#5-multimodal-model)|
|Grounding and planning|[Screen understanding](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#6-screen-understanding-and-grounding), [recovery](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#7-reasoning-and-recovery)|
|Mac execution, voice and memory|[Execution](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#8-macos-action-execution), [voice](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#9-voice-and-interruption), [memory](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#10-memory-and-context)|
|UX, safety and evaluation|[Interface](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#11-desktop-interface), [safety](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#12-safety-and-permissions), [performance](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#13-performance-and-evaluation)|
|Unknowns and dated references|[Limitations](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#16-findings-and-limitations), [sources](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#17-references)|

## Evidence update

Checked on 2026-12-19. The [launch article](https://openai.com/index/meet-skydive/), published 14 December and updated 18 December 2026, explicitly adds Windows availability. The original objective's Mac-only premise is therefore outdated. It also describes live video during interaction. These are **CONFIRMED published product claims**. They do not establish access to its private runtime.

[ChatGPT Learn](https://learn.chatgpt.com/docs/features/skydive) documents voice and text, cross-app operation, annotations and actions that can begin while speech continues. The rolling [Help article](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows) documents guidance and action modes with user controls. These sources establish intended behavior. They do not measure this repository's performance.

**OBSERVED** is reserved for directly examined demonstrations or reproducible behavior. This extension adds no independent video-frame observations or desktop trials. **INFERRED** describes plausible private mechanisms with explicit uncertainty. **PROPOSED** describes our Windows design. **UNKNOWN** covers undisclosed model sampling, prompts, native runtime internals, full safety configuration and exact performance on the user's laptop.

## Engineering conclusion

Continue this repository's useful Python/Qt shell while replacing the fragile execution paths behind a new controller. The [baseline source findings](../../WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#2-where-the-existing-project-stands) identify current limitations. The [Freefall audit](FREEFALL_SOURCE_ANALYSIS.md) supplies a separate public source comparison. Neither openSkydive nor Freefall is evidence of OpenAI's private implementation.

The achievable objective is comparable selected workflows and interaction patterns, measured on real Windows apps. Exact equivalence, unrestricted app coverage and proprietary latency remain unestablished. The [feature plan](02_FEATURE_ANALYSIS.md) and [experiments](14_TESTING_STRATEGY.md) define what would support narrower claims.
