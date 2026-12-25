"""Provider evidence interfaces. These records never start a device or network client."""
from dataclasses import dataclass, field
from enum import Enum


class VisualInput(str, Enum):
    LOCAL_CAPTURE = "Local capture only"
    NATIVE_TRACK = "Native video track"
    LOCAL_DUPLEX = "Local duplex research"
    PERIODIC = "Periodic images"
    REQUEST = "Request images"
    UNKNOWN = "Unknown"


class Evidence(str, Enum):
    UNKNOWN = "Unknown"
    DOCUMENTED = "Documented"
    UNSUPPORTED = "Unsupported"
    OBSERVED = "User evidence available"


CAPABILITIES = (
    "C1 Continuous local capture",
    "C2 Ongoing model input",
    "C3 Model awareness during reasoning and action",
    "C4 Concurrent voice and typed changes",
    "C5 Fresh action basis",
    "C6 Local revocation",
)
GATES = frozenset(f"G{i:02d}" for i in range(1, 8))


@dataclass(frozen=True, slots=True)
class Capabilities:
    route: str
    model: str
    endpoint: str
    visual: VisualInput
    audio: str
    text: str
    interruption: str
    reasoning: str
    limits: str
    acknowledgement: str
    sources: tuple[str, ...]
    # A WebRTC endpoint can carry either a native track or sampled images.
    transport: str = field(kw_only=True)
    checked: str = "2026-12-21"
    entitlement: Evidence = Evidence.UNKNOWN
    # Only local routes have no provider region to verify.
    region_access: Evidence | None = field(default=Evidence.UNKNOWN, kw_only=True)
    integration_reviewed: bool = False
    # No local evidence is inferred from API documentation.
    demonstrated: frozenset[str] = frozenset()
    passed_gates: frozenset[str] = frozenset()

    def evidence(self) -> dict[str, Evidence]:
        fields = dict.fromkeys(CAPABILITIES, Evidence.UNKNOWN)
        if self.visual == VisualInput.NATIVE_TRACK:
            fields[CAPABILITIES[1]] = Evidence.DOCUMENTED
        elif self.visual in (VisualInput.PERIODIC, VisualInput.REQUEST, VisualInput.LOCAL_CAPTURE):
            fields[CAPABILITIES[1]] = Evidence.UNSUPPORTED
        if self.text == "Unsupported":
            fields[CAPABILITIES[3]] = Evidence.UNSUPPORTED
        for field in self.demonstrated:
            if field in fields and fields[field] != Evidence.UNSUPPORTED:
                fields[field] = Evidence.OBSERVED
        return fields


@dataclass(frozen=True, slots=True)
class Qualification:
    route: str
    eligible: bool
    blockers: tuple[str, ...]
