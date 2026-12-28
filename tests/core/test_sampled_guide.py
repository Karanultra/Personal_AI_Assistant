"""Local policy and wire contracts. No UI state, provider, credentials or network."""

import json
from threading import Event
from time import perf_counter_ns

import pytest

from perception.privacy import Disclosure
from providers.base import GuideStatus, ProviderSession, SAMPLED_LABEL, SAMPLED_ROUTE
from providers.catalog import ModelCatalog
from providers.gemini import GeminiAdapter
from providers.settings import ProviderSettings
from runtime.contracts import MAX_PROPOSAL_BYTES, PendingRequest
from storage.secrets import SecretVault


def no_access(*args):
    pytest.fail("Attempted a source read or provider call")


@pytest.mark.parametrize("route, options, expected", [
    (SAMPLED_ROUTE, {}, GuideStatus.DISABLED),
    (SAMPLED_ROUTE, {"sampled": 1}, GuideStatus.DISABLED),
    ("gemini-rtc", {"sampled": True}, GuideStatus.DISABLED),
    ("openai-rtc", {"sampled": True, "cloud_consent": True}, GuideStatus.DISABLED),
    (SAMPLED_ROUTE, {"sampled": True, "cloud_consent": False}, GuideStatus.DECLINED),
    (SAMPLED_ROUTE, {"sampled": True, "cloud_consent": 1}, GuideStatus.WITHHELD),
])
def test_policy_before_access(tmp_path, route, options, expected):
    profile = ProviderSettings(route).resolve(SecretVault(tmp_path))
    session = ProviderSession(profile, responses=no_access)
    result = session.propose(view=no_access, cancelled=Event(), epoch=1, **options)
    assert result.status is expected and result.label == SAMPLED_LABEL
    assert result.source_ns is None and result.proposal is None
    assert not list(tmp_path.iterdir())


def test_local_stop_and_missing_source_cannot_enable_cloud(tmp_path):
    profile = ProviderSettings(SAMPLED_ROUTE).resolve(SecretVault(tmp_path))
    assert not profile.cloud_enabled and not Disclosure.export_allowed()
    assert not ModelCatalog.qualify(SAMPLED_ROUTE).eligible
    session = ProviderSession(profile, responses=no_access)
    cancelled = Event()
    cancelled.set()
    assert session.propose(view=no_access, epoch=1, sampled=True, cancelled=cancelled,
                           cloud_consent=True).status is GuideStatus.CANCELLED
    assert session.propose(view=lambda: None, epoch=1, sampled=True, cancelled=Event(),
                           cloud_consent=True).status is GuideStatus.WITHHELD

    def withdraw():
        stop.set()
        return None

    stop = Event()
    assert session.propose(view=withdraw, epoch=1, sampled=True,
                           cancelled=stop).status is GuideStatus.CANCELLED


def proposal(kind="stop", **arguments):
    return json.dumps(dict(observation_id="read", goal_id="goal",
                           action=dict(kind=kind, arguments=arguments)), ensure_ascii=False)


def event(text, **fields):
    return {"candidates": [dict(content={"role": "model", "parts": [{"text": text}]}, **fields)]}


def decode(events, *, current=lambda: True, pending=lambda: True, known=lambda *args: False,
           stamp=None):
    request = PendingRequest("operation", "read", "goal", "predicate", known, pending)
    return GeminiAdapter.stream(events, request=request, current=current,
                                source_ns=perf_counter_ns() if stamp is None else stamp)


def test_wait_for_terminal_and_exhaustion_before_resolving_references():
    text = proposal("point", target_id="approved", message="Read the label →")
    stamp = perf_counter_ns()
    ended = Event()

    def chunks():
        yield event(text[:9])
        yield event(text[9:], index=0)
        yield {"candidates": [{"finishReason": "STOP"}]}
        ended.set()

    def resolve(kind, name, ref):
        assert ended.is_set()
        return (kind, name, ref) == ("point", "target_id", "approved")

    result = decode(chunks(), known=resolve, stamp=stamp)
    assert result.status is GuideStatus.GUIDANCE and result.source_ns == stamp
    assert result.proposal.operation_id == "operation"
    assert result.proposal.arguments["message"] == "Read the label →"
    assert "Read the label" not in repr(result)


STOP = proposal(reason="done")


@pytest.mark.parametrize("records", [
    [],
    [event(STOP)],
    [event(STOP[:-1], finishReason="STOP")],
    [event(STOP, finishReason="STOP"), event(" ")],
    [event(STOP, finishReason="MAX_TOKENS")],
    [event(STOP, finishReason="SAFETY")],
    [event(STOP, index=False, finishReason="STOP")],
    [event(STOP, index=1, finishReason="STOP")],
    [event(STOP, finishReason="STOP") | {"promptFeedback": {"blockReason": "SAFETY"}}],
    [{"candidates": event(STOP, finishReason="STOP")["candidates"] * 2}],
    [{"candidates": [{"content": {"parts": [{"text": STOP, "functionCall": {}}]},
                      "finishReason": "STOP"}]}],
    [event(" " * MAX_PROPOSAL_BYTES), event(STOP, finishReason="STOP")],
    [event("→" * (MAX_PROPOSAL_BYTES // 3 + 1), finishReason="STOP")],
    [event(" ")] * 512 + [event(STOP, finishReason="STOP")],
    [event(STOP + STOP, finishReason="STOP")],
    [event(STOP.replace('"read"', '"other"'), finishReason="STOP")],
    [event(proposal("verify", predicate_id="unknown"), finishReason="STOP")],
    [event(proposal("click", target_id="approved"), finishReason="STOP")],
])
def test_bad_or_actionable_output_produces_no_proposal(records):
    result = decode(records, known=lambda kind, field, ref: ref == "approved")
    assert result.status is GuideStatus.INVALID and result.proposal is None


def test_source_timestamp_must_be_present_and_positive():
    for stamp in (True, 0, -1):
        assert decode([event(STOP, finishReason="STOP")], stamp=stamp).status is GuideStatus.INVALID


@pytest.mark.parametrize("guard", ["current", "pending"])
def test_cancel_or_stale_request_even_after_terminal(guard):
    withdrawn = Event()

    def chunks():
        yield event(STOP, finishReason="STOP")
        withdrawn.set()

    result = decode(chunks(), **{guard: lambda: not withdrawn.is_set()})
    assert result.status is GuideStatus.CANCELLED and result.proposal is None


def test_disconnect_after_terminal_cannot_publish_buffered_text():
    def interrupted():
        yield event(STOP, finishReason="STOP")
        raise ConnectionError("incomplete stream")

    result = decode(interrupted())
    assert result.status is GuideStatus.UNAVAILABLE and result.proposal is None
