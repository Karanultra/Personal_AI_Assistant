"""Reviewable, offline capability registry. Run python -m providers.catalog to inspect."""
from providers.base import Capabilities, Evidence, GATES, Qualification, VisualInput

GOOGLE = "https://aistudio.google.com/docs/live-api/live-interactions"
G_MODEL = "https://aistudio.google.com/docs/models/"
OPENAI = "https://developers.openai.com/api/docs/guides/"
NO_ACK = "No per-frame proof of understanding established"
RTC = "/v1beta/interactions/{id}:webrtc"

_ROUTES = (
    Capabilities(
        "windows-preview", "No model", "WGC / D3D11", VisualInput.LOCAL_CAPTURE,
        "Off", "No model", "Local Stop only", "None", "One user-selected source",
        "Local frame generation only",
        ("https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture",),
    ),
    Capabilities(
        "gemini-rtc", "gemini-live-1", RTC, VisualInput.NATIVE_TRACK,
        "RTP audio alongside video", "Discrete input events", "Voice interruption events",
        "Background thinking documented", "Windows filtered track and in-flight steering untested",
        NO_ACK, (GOOGLE, G_MODEL + "gemini-live-1"),
    ),
    Capabilities(
        "gemini-jpeg", "gemini-live-1", "wss://generativelanguage.googleapis.com/v1beta/interactions/live",
        VisualInput.PERIODIC, "PCM 16 kHz", "Discrete input events", "Voice interruption events",
        "Background thinking documented", "One JPEG per second, excluded from live eligibility",
        NO_ACK, (GOOGLE,),
    ),
    Capabilities(
        "gemini-duplex", "gemini-live-duplex-1", RTC, VisualInput.NATIVE_TRACK,
        "Full duplex", "Unsupported", "Barge-in is separate from cancellation of tools",
        "Concurrent conversation", "One FPS vision, no mid-session discrete text",
        NO_ACK, (GOOGLE, G_MODEL + "gemini-live-duplex-1"),
    ),
    Capabilities(
        "openai-rtc", "gpt-live-1.2", "POST /v1/live/sessions + WebRTC", VisualInput.NATIVE_TRACK,
        "Full duplex with video", "In-session instructions", "Speech interruption",
        "Delegated work may continue", "Frames sampled and resized. Delegation does not inherit the track",
        "Context delivery is not proof of model use",
        (OPENAI + "voice-webrtc?api=live", OPENAI + "live-conversations",
         OPENAI + "live-delegation", "https://developers.openai.com/api/docs/models/gpt-live-1.2"),
    ),
    Capabilities(
        "ollama-chat", "Qwen3.5 4B / vision chat", "POST /api/chat", VisualInput.REQUEST,
        "Not established", "Request messages", "Request cancellation only",
        "Response streaming", "Image array per request", NO_ACK,
        ("https://docs.ollama.com/capabilities/vision",),
    ),
    Capabilities(
        "minicpm-duplex", "openbmb/MiniCPM-o-4_5", "Local model.as_duplex()",
        VisualInput.LOCAL_DUPLEX, "Duplex video/audio example", "Unknown", "Unknown",
        "Concurrent generation research", "Windows runtime, live source and control path untested",
        NO_ACK, ("https://huggingface.co/openbmb/MiniCPM-o-4_5/blob/main/README.md",),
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


if __name__ == "__main__":
    for profile in _ROUTES:
        print(profile.route, profile.model, profile.endpoint, profile.checked)
        for key, value in profile.evidence().items():
            print(" ", key, value.value)
        print(" ", profile.limits, profile.acknowledgement)
        print(" ", *ModelCatalog.qualify(profile.route).blockers, sep="\n  ")
