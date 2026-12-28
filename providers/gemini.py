"""Read-only sampled Gemini response handling. No SDK or network on import."""

from __future__ import annotations

from collections.abc import Callable, Iterable

from providers.base import GuideResult, GuideStatus
from runtime.contracts import MAX_PROPOSAL_BYTES, PendingRequest, ProposalBuffer

# Inert proposals only. No completion, confirmation or desktop authority.
_GUIDE = frozenset({"point", "clarify", "inspect_screen", "find_element", "wait", "verify", "stop"})
_MAX_CHUNKS = 512


def _chunk(record: dict) -> tuple[bytes, bool]:
    """Accept one text-only GenerateContent candidate in JSON field names."""
    if type(record) is not dict or record.get("promptFeedback"):
        raise ValueError("Blocked or missing response")
    candidates = record.get("candidates")
    if type(candidates) is not list or len(candidates) != 1:
        raise ValueError("Expected one candidate")
    candidate = candidates[0]
    if (type(candidate) is not dict or type(candidate.get("index", 0)) is not int
            or candidate.get("index", 0) != 0):
        raise ValueError("Unexpected candidate")
    reason = candidate.get("finishReason")
    if reason not in (None, "STOP"):
        raise ValueError("Incomplete generation")
    content = candidate.get("content", {})
    if (type(content) is not dict or content.keys() - {"role", "parts"}
            or content.get("role", "model") != "model"):
        raise ValueError("Expected model text")
    parts = content.get("parts", [])
    if type(parts) is not list or len(parts) > 64 or (not parts and reason is None):
        raise ValueError("Missing response parts")
    data = bytearray()
    for part in parts:
        if type(part) is not dict or part.keys() != {"text"} or type(part["text"]) is not str:
            raise ValueError("Non-text content")
        if len(part["text"]) > MAX_PROPOSAL_BYTES - len(data):
            raise ValueError("Response too large")
        data.extend(part["text"].encode("utf-8"))
        if len(data) > MAX_PROPOSAL_BYTES:
            raise ValueError("Response too large")
    return bytes(data), reason == "STOP"


class GeminiAdapter:
    """Consume bounded, already-decoded response events on the request worker.

    A transport must supply its own interruptible reads and deadline. A STOP
    candidate and clean stream exhaustion are both required. Nothing from
    this path may be interpreted as a controller verdict or input command.
    """

    @staticmethod
    def stream(chunks: Iterable[dict], *, request: PendingRequest, source_ns: int,
               current: Callable[[], bool]) -> GuideResult:
        buffer = ProposalBuffer(request, version=2)
        terminal = False

        def active():
            return current() is True and request.current() is True

        try:
            if not active():
                return GuideResult(GuideStatus.CANCELLED)
            if type(source_ns) is not int or source_ns <= 0:
                return GuideResult(GuideStatus.INVALID)
            for count, chunk in enumerate(chunks, 1):
                if not active():
                    return GuideResult(GuideStatus.CANCELLED)
                if terminal or count > _MAX_CHUNKS:
                    return GuideResult(GuideStatus.INVALID)
                data, terminal = _chunk(chunk)
                buffer.feed(data, complete=False)
                if not active():
                    return GuideResult(GuideStatus.CANCELLED)
            if not active():
                return GuideResult(GuideStatus.CANCELLED)
            if not terminal:
                return GuideResult(GuideStatus.INVALID)
            proposal = buffer.feed(b"", complete=True)
            if proposal is None or proposal.kind not in _GUIDE:
                return GuideResult(GuideStatus.INVALID)
            if not active():
                return GuideResult(GuideStatus.CANCELLED)
            return GuideResult(GuideStatus.GUIDANCE, source_ns, proposal)
        except ValueError:
            return GuideResult(GuideStatus.INVALID if active() else GuideStatus.CANCELLED)
        except (ConnectionError, TimeoutError):
            return GuideResult(GuideStatus.UNAVAILABLE if active() else GuideStatus.CANCELLED)
        finally:
            buffer.cancel()
