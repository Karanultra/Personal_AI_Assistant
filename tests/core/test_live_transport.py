"""Offline parsing, timing and consent boundaries. No simulated Windows sources or model."""

import json
from threading import Event
from time import perf_counter_ns

import pytest

from perception.privacy import Disclosure
from providers.gemini_live import (
    answer_error, candidate_foundations, decode_event, key_hint, session_config, turn_input,
)
from providers.live_transport import (
    Blocked, CHANGE_DELAY, Grant, LiveTransport, MAX_AGE, RECIPIENT, Turn, p95, report,
)
from providers.settings import ProviderSettings
from storage.secrets import SecretVault


def test_fixed_public_prompt_and_no_implicit_authority(tmp_path):
    config = session_config()
    assert config["model"] == "gemini-live-1" and config["store"] is False
    assert set(config) == {"model", "store", "system_instruction", "generation_config"}
    assert set(config["generation_config"]) == {"thinking_level", "speech_config"}
    turn = json.loads(turn_input())
    assert set(turn) == {"event_type", "content"} and turn["event_type"] == "input"
    assert len(turn["content"]) == 1
    fragment = turn["content"][0]
    assert set(fragment) == {"type", "text"} and fragment["type"] == "text"
    assert "two words" in fragment["text"] and "{" not in fragment["text"]
    profile = ProviderSettings("gemini-rtc").resolve(SecretVault(tmp_path))
    assert not profile.credential_available and not profile.cloud_enabled
    assert not Disclosure.export_allowed()


@pytest.mark.parametrize("value", ["", "  ", "short", "a" * 4097, "x" * 22 + "...",
                                  "multiple words pasted here", "x" * 25 + "\x00",
                                  "x" * 20 + "\u2026", "x" * 20 + "\ny"])
def test_paste_warning_never_echoes_input(value):
    warning = key_hint(value)
    assert warning
    if value.strip():
        assert value.strip() not in warning


def test_paste_validation_trims_only_outer_whitespace():
    for length in (20, 40, 4096):
        assert key_hint("  " + "x" * length + "\r\n") == ""


def test_answer_diagnostics_discard_remote_values():
    assert answer_error(ValueError("RTCP mux is not enabled")) == "RTCP mux is not enabled"
    assert answer_error(ValueError("Invalid candidate attribute: private")) == "Invalid candidate attribute"
    assert answer_error(ValueError("RTCP mux is not enabled: private")) == "ValueError"


def test_empty_ice_foundation_preserves_endpoints_and_preference():
    prefix = "a=ice-options:trickle\r\na=candidate:trial1 1 UDP 99 192.0.2.1 3478 typ host\r\n"
    empty = "a=candidate: 1 udp 999 192.0.2.2 3478 typ host\r\n"
    suffix = "a=end-of-candidates\r\n"
    output, count = candidate_foundations(prefix + empty * 2 + suffix)
    assert output == prefix + empty.replace("candidate:", "candidate:trial2") * 2 + suffix
    assert count == 2
    assert candidate_foundations(output) == (output, 0)
    complete = empty.replace("candidate:", "candidate: abc")
    assert candidate_foundations(complete) == (complete, 0)


@pytest.mark.parametrize("transport", ["udp", "tcp", "ssltcp"])
def test_empty_label_preserves_transport(transport):
    candidate = f" 1 {transport} 999 2001:db8::1 443 typ host generation 0\r\n"
    output, count = candidate_foundations("a=candidate:" + candidate)
    assert output == "a=candidate:trial1" + candidate and count == 1


@pytest.mark.parametrize("line", ["1", "0 UDP 1", "1 UDP", "1 UDP 2 junk", "1 unknown 1"])
def test_invalid_ice_fields_stay_blocked(line):
    with pytest.raises(Blocked):
        candidate_foundations(f"a=candidate: {line} 192.0.2.1 3478 typ host\r\n")


def forbidden(*args):
    pytest.fail("Policy must reject before looking at any window or pixels")


@pytest.mark.parametrize("recipient,free,consent", [
    (RECIPIENT, False, True), (RECIPIENT, True, False),
    (RECIPIENT, 1, True), (RECIPIENT, True, 1), ("gemini-jpeg", True, True),
])
def test_no_consent_no_source_access(recipient, free, consent):
    # Deliberately no Windows owner. No HWND, generated capture or provider client.
    grant = Grant(None, 1, recipient, free, consent, Event())
    live = LiveTransport(grant, foreground=forbidden, match=forbidden)
    with pytest.raises(Blocked):
        live.open()


def test_stop_before_open_is_terminal():
    grant = Grant(None, 1, RECIPIENT, True, True, Event())
    live = LiveTransport(grant, foreground=forbidden, match=forbidden)
    live.stop()
    live.stop()
    assert grant.revoked.is_set()
    for operation in (live.open, live.take, live.begin):
        with pytest.raises(Blocked):
            operation()
    assert not live.handoffs and not live.turns


@pytest.mark.parametrize("data", [
    b"", b"\xff", "[]", "null", "{}", '{"event_type":3}', b"x" * 65537,
])
def test_invalid_or_excessive_events_are_blocked(data):
    with pytest.raises(Blocked):
        decode_event(data)


def test_percentile_is_upper_nearest_rank():
    assert p95([]) is None
    assert p95(range(30)) == 28
    assert p95([3000, 20]) == 3000


def test_prior_or_pre_handoff_words_do_not_count_as_an_update():
    turn = Turn(perf_counter_ns(), words="visible value")
    turn.changed = turn.start + 1
    turn.delivered = turn.changed + 1
    turn.observe("visible value, previous value", turn.delivered + 1,
                 previous="previous value", eligible="previous value")
    assert turn.replies == 1 and turn.previous_seen
    assert not turn.identified


def test_assisted_change_requires_pending_interval_and_recent_paint():
    # Arithmetic boundaries only. No capture or provider evidence is generated.
    start = perf_counter_ns()
    due = start + CHANGE_DELAY
    turn = Turn(start)
    assert not turn.assisted_change_due(due)
    turn.paints.append((due - 2, due - 1))
    assert not turn.assisted_change_due(due - 1)
    assert turn.assisted_change_due(due)
    assert not turn.assisted_change_due(due + MAX_AGE)
    turn.changed = due
    assert not turn.assisted_change_due(due + 1)
    turn.changed = 0
    turn.end = due
    assert not turn.assisted_change_due(due + 1)


def test_no_pending_interval_or_absent_media_cannot_pass():
    assert not report([])[0]
    turn = Turn(perf_counter_ns(), words="public panel")
    turn.observe("public panel", perf_counter_ns())
    assert not turn.identified
    turn.changed = perf_counter_ns()
    turn.observe("public panel", perf_counter_ns())
    assert not turn.identified
    turn.delivered = perf_counter_ns()
    turn.observe("public panels", perf_counter_ns())
    assert not turn.identified
    turn.end = perf_counter_ns()
    turn.observe("public panel", perf_counter_ns())
    assert not turn.identified
    assert not report([turn])[0]
