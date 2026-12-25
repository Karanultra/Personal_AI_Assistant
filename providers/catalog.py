"""Offline evidence only. Run python -m providers.catalog --route gemini-rtc."""
from providers.base import Capabilities, Evidence, GATES, Qualification, VisualInput

GOOGLE = "https://aistudio.google.com/docs/live-api/live-interactions"
G_MODEL = "https://aistudio.google.com/docs/models/"
OPENAI = "https://developers.openai.com/api/docs/guides/"
NO_ACK = "No per-frame proof of understanding established"
RTC = "POST https://generativelanguage.googleapis.com/v1beta/interactions/{id}:webrtc"
G_CONNECTED = "interaction.connected confirms session attachment. Per-frame processing is unknown."
G_LIVE_SOURCES = (GOOGLE, G_MODEL + "gemini-live-1")
G_LIVE_CHECKED = "2026-12-24"

_ROUTES = (
    Capabilities(
        "windows-preview", "No model", "WGC / D3D11", VisualInput.LOCAL_CAPTURE,
        "Off", "No model", "Local Stop only", "None", "One user-selected source",
        "Local frame generation only",
        ("https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture",),
        transport="Local shared memory", region_access=None,
    ),
    Capabilities(
        "gemini-rtc", "gemini-live-1", RTC, VisualInput.NATIVE_TRACK,
        "RTP audio alongside video", "Discrete input events", "output.interrupted for speech",
        "Background thinking documented", "Windows filtered track and in-flight steering untested",
        G_CONNECTED, G_LIVE_SOURCES,
        transport="WebRTC native RTP video track", checked=G_LIVE_CHECKED,
    ),
    Capabilities(
        "gemini-rtc-jpeg", "gemini-live-1", RTC, VisualInput.PERIODIC,
        "RTP audio", "Discrete input events", "output.interrupted for speech",
        "Background thinking documented", "Up to 1 JPEG per second per stream, excess frames dropped",
        G_CONNECTED, G_LIVE_SOURCES,
        transport="WebRTC events DataChannel (input.video.append)", checked=G_LIVE_CHECKED,
    ),
    Capabilities(
        "gemini-jpeg", "gemini-live-1", "wss://generativelanguage.googleapis.com/v1beta/interactions/live",
        VisualInput.PERIODIC, "PCM 16 kHz", "Discrete input events", "output.interrupted for speech",
        "Background thinking documented", "Up to 1 JPEG per second per stream, excess frames dropped",
        "interaction.created confirms session creation. Per-frame processing is unknown.", G_LIVE_SOURCES,
        transport="WebSocket (input.video.append)", checked=G_LIVE_CHECKED,
    ),
    Capabilities(
        "gemini-duplex", "gemini-live-duplex-1", RTC, VisualInput.NATIVE_TRACK,
        "Full duplex", "Unsupported", "Barge-in is separate from cancellation of tools",
        "Concurrent conversation", "One FPS vision, no mid-session discrete text",
        NO_ACK, (GOOGLE, G_MODEL + "gemini-live-duplex-1"),
        transport="WebRTC native RTP video track",
    ),
    Capabilities(
        "openai-rtc", "gpt-live-1.2", "POST /v1/live/sessions + WebRTC", VisualInput.NATIVE_TRACK,
        "Full duplex with video", "In-session instructions", "Speech interruption",
        "Delegated work may continue", "Frames sampled and resized. Delegation does not inherit the track",
        "Context delivery is not proof of model use",
        (OPENAI + "voice-webrtc?api=live", OPENAI + "live-conversations",
         OPENAI + "live-delegation", "https://developers.openai.com/api/docs/models/gpt-live-1.2"),
        transport="WebRTC video track",
    ),
    Capabilities(
        "ollama-chat", "Qwen3.5 4B / vision chat", "POST /api/chat", VisualInput.REQUEST,
        "Not established", "Request messages", "Request cancellation only",
        "Response streaming", "Image array per request", NO_ACK,
        ("https://docs.ollama.com/capabilities/vision",),
        transport="Local HTTP request", region_access=None,
    ),
    Capabilities(
        "minicpm-duplex", "openbmb/MiniCPM-o-4_5", "Local model.as_duplex()",
        VisualInput.LOCAL_DUPLEX, "Duplex video/audio example", "Unknown", "Unknown",
        "Concurrent generation research", "Windows runtime, live source and control path untested",
        NO_ACK, ("https://huggingface.co/openbmb/MiniCPM-o-4_5/blob/main/README.md",),
        transport="Local inference", region_access=None,
    ),
)


class ModelCatalog:
    @staticmethod
    def qualify(route: str) -> Qualification:
        profile = next((item for item in _ROUTES if item.route == route), None)
        if profile is None:
            return Qualification(route, False, ("Unknown provider route",))
        missing = []
        if profile.visual not in (VisualInput.NATIVE_TRACK, VisualInput.LOCAL_DUPLEX):
            missing.append("No eligible ongoing video transport")
        if profile.entitlement != Evidence.OBSERVED:
            missing.append("Account or local runtime unverified")
        if profile.region_access is not None and profile.region_access != Evidence.OBSERVED:
            missing.append("Provider region unverified")
        if not profile.integration_reviewed:
            missing.append("No reviewed live integration")
        missing.extend(key for key, evidence in profile.evidence().items() if evidence != Evidence.OBSERVED)
        missing.extend(sorted(GATES - profile.passed_gates))
        return Qualification(route, not missing, tuple(missing))

    @classmethod
    def summary(cls) -> str:
        return "\n".join(f"{p.route} · {p.visual.value} · "
                         f"{'eligible' if cls.qualify(p.route).eligible else 'unqualified'}"
                         for p in _ROUTES)


def main(argv: list[str] | None = None) -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Inspect recorded evidence offline. No account is queried.")
    parser.add_argument("--route", choices=[p.route for p in _ROUTES], help="Show just this route")
    args = parser.parse_args(argv)
    for profile in _ROUTES:
        if args.route and profile.route != args.route:
            continue
        result = ModelCatalog.qualify(profile.route)
        region = profile.region_access
        print(f"{profile.route} ({profile.model}) - {'eligible' if result.eligible else 'unqualified'}")
        print("  Endpoint:", profile.endpoint)
        print("  Transport:", profile.transport)
        print("  Visual input:", profile.visual.value)
        print("  Audio:", profile.audio)
        print("  Text:", profile.text)
        print("  Interruption:", profile.interruption)
        print("  Reasoning:", profile.reasoning)
        print("  Limits:", profile.limits)
        print("  Acknowledgement:", profile.acknowledgement)
        print("  Account or local runtime:", profile.entitlement.value)
        print("  Provider region:", region.value if region is not None else "Not applicable")
        print("  Integration reviewed:", "Yes" if profile.integration_reviewed else "No")
        evidence = profile.evidence()
        for key, value in evidence.items():
            print(f"  {key}: {value.value}")
        if result.blockers:
            print("  Blockers")
            for reason in result.blockers:
                if reason not in evidence and reason not in GATES:
                    print("   ", reason)
            pending = [key.split()[0] for key in evidence if key in result.blockers]
            gates = sorted(GATES.intersection(result.blockers))
            if pending:
                print("    Capabilities awaiting proof:", ", ".join(pending))
            if gates:
                print("    Pending gates:", ", ".join(gates))
        print("  Sources checked", profile.checked)
        for url in profile.sources:
            print("   ", url)
        print()


if __name__ == "__main__":
    main()
