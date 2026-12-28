"""Provider evidence and read-only sampled Guide. No device or client on import."""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from enum import Enum
from threading import Event
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from automation.models import SnapshotResult
    from perception.fusion import Grounder
    from perception.privacy import DisclosureGrant, Filtered
    from providers.settings import ProviderProfile
    from runtime.contracts import ActionEnvelope, PendingRequest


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


SAMPLED_LABEL = "Sampled AI mode - live AI monitoring unavailable"
SAMPLED_ROUTE = "gemini-jpeg"
LOCAL_RECIPIENT = "local-inspection"


class GuideStatus(str, Enum):
    DISABLED = "Sampled Guide not selected"
    DECLINED = "Cloud sharing declined"
    CANCELLED = "Request cancelled"
    WITHHELD = "Sample withheld"
    UNAVAILABLE = "Cloud guidance unavailable"
    INVALID = "Response rejected"
    GUIDANCE = "Read-only proposal"


@dataclass(frozen=True, slots=True)
class GuideResult:
    status: GuideStatus
    source_ns: int | None = None
    proposal: ActionEnvelope | None = field(default=None, repr=False)
    label: str = field(default=SAMPLED_LABEL, init=False)


@dataclass(frozen=True, slots=True, repr=False)
class GuideView:
    """Controller-owned local evidence. Never serialize this object."""

    request: PendingRequest
    snapshot: SnapshotResult
    grounder: Grounder
    current: Callable[[], DisclosureGrant | None]


class ProviderSession:
    """One opted-in, read-only sample at a time. Run off the GUI thread.

    No authentication, client construction or dispatch. A local preview
    grant can never be promoted to permission to share with a provider.
    """

    def __init__(self, profile: ProviderProfile, *,
                 responses: Callable[[Filtered, str, str], Iterable[dict]] | None = None):
        self._profile = profile
        self._responses = responses

    def propose(self, *, view: Callable[[], GuideView | None], epoch: int, cancelled: Event,
                sampled: bool = False, cloud_consent: bool | None = None) -> GuideResult:
        # Declining must not open a source, request a credential or read pixels.
        if cancelled.is_set():
            return GuideResult(GuideStatus.CANCELLED)
        if sampled is not True or self._profile.route != SAMPLED_ROUTE:
            return GuideResult(GuideStatus.DISABLED)
        if cloud_consent is False:
            return GuideResult(GuideStatus.DECLINED)
        if cloud_consent is not None and cloud_consent is not True:
            return GuideResult(GuideStatus.WITHHELD)

        from perception.privacy import Disclosure
        from providers.gemini import GeminiAdapter

        local = view()
        if cancelled.is_set():
            return GuideResult(GuideStatus.CANCELLED)
        if local is None or local.request.current() is not True:
            return GuideResult(GuideStatus.WITHHELD)
        grant = local.current()
        recipient = SAMPLED_ROUTE if cloud_consent is True else LOCAL_RECIPIENT
        if (grant is None or grant.observation_id != local.request.observation_id
                or grant.recipient != recipient or grant.epoch != epoch or grant.revoked.is_set()):
            return GuideResult(GuideStatus.WITHHELD)

        def active():
            return (not cancelled.is_set() and not grant.revoked.is_set()
                    and local.current() is grant and local.request.current() is True)

        filtered = Disclosure.filter(
            grant.image, local.snapshot, grounder=local.grounder,
            current=lambda: grant if active() else None, recipient=recipient,
            epoch=epoch, cancelled=cancelled,
        )
        if cancelled.is_set():
            return GuideResult(GuideStatus.CANCELLED)
        if filtered is None or not active():
            return GuideResult(GuideStatus.WITHHELD)
        stamp = filtered.frame.source_ns
        if (cloud_consent is not True or not Disclosure.export_allowed()
                or self._profile.cloud_enabled is not True
                or self._profile.credential_available is not True or self._responses is None):
            return GuideResult(GuideStatus.UNAVAILABLE, stamp)
        # Keep the original target, owner and source time for the entire
        # decision. A newer capture cannot refresh the pending request.
        observation = local.grounder.bind(local.snapshot, grant.image.view, cancelled)

        def pending():
            return (active() and observation is not None
                    and local.grounder.current(observation, stamp, grant.control_id))

        if not pending():
            return GuideResult(GuideStatus.CANCELLED)
        # No client is installed by the offline runtime. Only masked evidence
        # and opaque references are eligible for an approved transport.
        try:
            parts = self._responses(filtered, local.request.observation_id, local.request.goal_id)
        except (ConnectionError, TimeoutError):
            return GuideResult(GuideStatus.UNAVAILABLE if pending() else GuideStatus.CANCELLED)
        return GeminiAdapter.stream(parts, request=local.request, source_ns=stamp, current=pending)
