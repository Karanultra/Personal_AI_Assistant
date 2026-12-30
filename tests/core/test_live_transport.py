"""Offline parsing, timing and consent boundaries. No simulated Windows sources or model."""

import asyncio
import json
from threading import Event
from time import perf_counter_ns

import pytest

from perception.privacy import Disclosure
from providers import gemini_live
from providers.gemini_live import (
    answer_error, candidate_foundations, decode_event, key_hint, report_ack, session_config, timer_result,
    rejection_hint, request_messages, structured_tools, timer_tools, turn_input,
)
from providers.live_transport import (
    BetweenRequests, Blocked, CHANGE_DELAY, Grant, LIMIT, LiveTransport, MAX_AGE,
    MAX_EXTRA_PER_TURN, MAX_EXTRA_REPORTS, MAX_REPLACEMENTS, MAX_TIMED_STARTS,
    QUIET_NS, RECEIPT_ONLY, RECIPIENT, REPORT_NAME, SECOND,
    REPORT_REVEAL_NS, REUSE_ELAPSED, SHARED_TIMER, TIMER_NAME, TIMER_NS, WITHDRAW_TOOLS, RequestOutput,
    Transcript, TrialStopped, Turn, check_start_budget, p95, report, reported_pair,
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


def test_timer_authorizes_only_elapsed_without_any_media_or_hints():
    config = session_config(timer=True)
    assert config["model"] == RECIPIENT and config["store"] is False
    assert config["generation_config"]["thinking_level"] == "minimal"
    assert config["generation_config"]["proactivity_config"] == {"proactive_video": True}
    assert "tool_choice" not in config["generation_config"]
    assert session_config()["generation_config"]["thinking_level"] == "low"
    tool, = config["tools"]
    assert tool["name"] == TIMER_NAME and tool["type"] == "function"
    assert tool["parameters"] == {"type": "object", "properties": {}}
    assert "tools" not in session_config()
    assert json.loads(turn_input(timer=True))["event_type"] == "input"
    assert json.loads(timer_result("a")) == {
        "event_type": "function_result", "name": TIMER_NAME, "call_id": "a",
        "is_error": False, "result": {"status": "elapsed"}}


def test_structured_mode_is_opt_in_and_does_not_send_an_answer():
    for payload in (session_config, turn_input):
        with pytest.raises(Blocked):
            payload(structured=True)
    first = session_config(timer=True, structured=True)
    timer, = first["tools"]
    assert timer == session_config(timer=True)["tools"][0]
    assert REPORT_NAME not in json.dumps(first)
    tool, = json.loads(structured_tools(after=TIMER_NAME))["tools"]
    assert tool["name"] == REPORT_NAME and tool["type"] == "function"
    assert tool["parameters"]["properties"] == {
        "top": {"type": "string"}, "bottom": {"type": "string"}}
    assert tool["parameters"]["required"] == ["top", "bottom"]
    assert json.loads(report_ack("abc")) == {
        "event_type": "function_result", "name": REPORT_NAME, "call_id": "abc",
        "is_error": False, "result": {"status": "received"}}
    assert REPORT_NAME not in timer_tools(available=False)
    assert REPORT_NAME not in timer_tools(available=True)


def test_pending_report_and_pending_idle_have_distinct_diagnostics():
    turn = Turn(1, timer_started=2, timer_returned=TIMER_NS + 2)
    assert turn.timer_phase(structured=True) == "awaiting two-word report"
    turn.reported = TIMER_NS + 3
    assert turn.timer_phase(structured=True) == "awaiting idle"
    assert turn.timer_phase() == "awaiting finalized speech"


def test_numbered_reports_request_live_video_during_the_same_pending_timer():
    spoken = session_config(timer=True)
    structured = session_config(timer=True, structured=True)
    assert structured["generation_config"] == spoken["generation_config"]
    assert structured["generation_config"]["proactivity_config"] == {"proactive_video": True}
    assert "proactivity_config" not in session_config()["generation_config"]
    assert [tool["name"] for tool in structured["tools"]] == [TIMER_NAME]
    end = json.loads(structured_tools(after=REPORT_NAME))
    assert end["tools"] == [] and "End this turn" in end["system_instruction"]
    assert "generation_config" not in end


def test_queued_receipt_timeout_does_not_close_or_score_the_turn():
    output = RequestOutput(model=6)
    turn = Turn(SECOND, timer_started=SECOND, timer_returned=SECOND + TIMER_NS,
                reported=4 * SECOND, words="private words")
    assert not turn.receipt_wait(5 * SECOND, output)
    turn.receipt_queued = 5 * SECOND
    turn.model_at_receipt = 2
    turn.status_after_receipt = "requires_action"
    diagnostic = turn.receipt_wait(14 * SECOND, output)
    assert "9000 ms since receipt queued" in diagnostic
    assert "requires_action" in diagnostic and "model fragments since receipt=4" in diagnostic
    assert not turn.end and not turn.identified and "private" not in diagnostic
    passed, text = report([turn], timer=True, structured=True)
    assert not passed and "G02: 0/30" in text
    assert "First receipt queued to idle (n=0): p95 unknown" in text
    assert "including misses: n=0" in text


def test_wait_for_idle_is_separate_from_panel_response_time():
    turn = Turn(SECOND, timer_started=SECOND, timer_returned=SECOND + TIMER_NS,
                changed=2 * SECOND, delivered=2 * SECOND + 1, reported=4 * SECOND,
                identified=4 * SECOND, receipt_queued=4 * SECOND + 5_000_000)
    turn.finish(10 * SECOND, timer=True)
    assert not turn.receipt_wait(11 * SECOND, RequestOutput())
    passed, text = report([turn], timer=True, structured=True)
    assert not passed and "G02: 1/30" in text and "update p95 2000.0 ms" in text
    assert "First receipt queued to idle (n=1): p95 5995.0 ms, max 5995.0 ms" in text
    assert "Change to correct report only: n=1, median 2000.0 ms" in text


def test_rate_limit_diagnostics_only_disclose_a_bounded_delay():
    retry = {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "1.015s"}
    payload = json.dumps({"error": {"message": "private", "details": [retry]}}).encode()
    assert "waiting 2 s" in rejection_hint(429, None, payload)
    assert "Retry-After: 8 s" in rejection_hint(429, "8", payload)
    assert "private" not in rejection_hint(429, None, payload)
    fallback = rejection_hint(429, None, b"")
    assert "No automatic retry" in fallback
    for body in (b"private", b"[]", b'{"error":{"details":1}}',
                 payload.replace(b"1.015s", b"private"), payload.replace(b"RetryInfo", b"Other")):
        assert rejection_hint(429, "private", body) == fallback


def test_rejection_diagnostics_do_not_echo_server_text_or_unknown_reasons():
    info = {"@type": "type.googleapis.com/google.rpc.ErrorInfo",
            "reason": "API_KEY_INVALID", "metadata": {"consumer": "private"}}
    payload = json.dumps({"error": {"message": "private", "status": "INVALID_ARGUMENT",
                                    "details": [info]}}).encode()
    assert rejection_hint(400, "private", payload) == " (API_KEY_INVALID)"
    other = payload.replace(b"API_KEY_INVALID", b"private")
    assert rejection_hint(400, None, other) == " (INVALID_ARGUMENT)"
    assert rejection_hint(400, None, other.replace(b"INVALID_ARGUMENT", b"private")) == ""
    assert rejection_hint(401, None, b"private") == ""
    assert rejection_hint(403, "4", b'{"error":{"details":[{},1]}}') == ""
    assert "API_KEY_INVALID" not in rejection_hint(429, None, payload)


def test_numbered_followups_restore_only_the_timer():
    original = session_config(timer=True, structured=True)
    assert "Never speak" in original["system_instruction"]
    assert "Video and setup updates never start a round" in original["system_instruction"]
    assert "Respond in English" in session_config(timer=True)["system_instruction"]
    for n in (1, 2, 4, MAX_TIMED_STARTS):
        messages = request_messages(timer=True, start_number=n, structured=True)
        assert len(messages) == (1 if n == 1 else 2)
        assert all(REPORT_NAME not in message for message in messages)
        if n > 1:
            assert json.loads(messages[0]) == {
                "event_type": "interaction.update", "tools": original["tools"],
                "system_instruction": original["system_instruction"]}
        prompt = json.loads(messages[-1])
        assert prompt["event_type"] == "input"
        assert prompt["content"] == [{"type": "text", "text": f"Round {n}. Call wait_interval now. No speech."}]
    for timer in (False, True):
        assert request_messages(timer=timer, start_number=2, structured=False) == (
            turn_input(timer=timer, start_number=2),)
    for invalid in (0, True, "2", MAX_TIMED_STARTS + 1):
        with pytest.raises(Blocked, match="Invalid trial start number"):
            request_messages(timer=True, start_number=invalid, structured=True)
    with pytest.raises(Blocked, match="require timed mode"):
        request_messages(timer=False, start_number=2, structured=True)


def test_only_timer_call_switches_to_reporting_and_idle_withdraws_all_tools():
    for stage, remaining in ((TIMER_NAME, [REPORT_NAME]), (REPORT_NAME, []),
                             (WITHDRAW_TOOLS, [])):
        update = json.loads(structured_tools(after=stage))
        assert set(update) == {"event_type", "tools", "system_instruction"}
        assert update["event_type"] == "interaction.update"
        assert [tool["name"] for tool in update["tools"]] == remaining
        assert "Respond in English" not in update["system_instruction"]
        assert TIMER_NAME not in update["system_instruction"]
        if stage == TIMER_NAME:
            assert "Wait for the elapsed result" in update["system_instruction"]
        else:
            assert REPORT_NAME not in update["system_instruction"]
    with pytest.raises(Blocked, match="Invalid structured stage"):
        structured_tools(after="prepare")
    with pytest.raises(Blocked, match="Invalid structured stage"):
        structured_tools(after="untrusted")
    with pytest.raises(Blocked, match="Invalid structured stage"):
        structured_tools(after="idle")
    with pytest.raises(Blocked, match="Invalid structured stage"):
        structured_tools(after="begin")


@pytest.mark.parametrize("args", [
    None, [], {}, {"top": "a"}, {"top": "a", "bottom": 1},
    {"top": "two words", "bottom": "word"}, {"top": "A", "bottom": "x" * 25},
    {"top": "a", "bottom": "b", "extra": "c"}, {"top": "a\n", "bottom": "b"},
])
def test_report_parser_rejects_non_word_arguments(args):
    with pytest.raises(Blocked, match="Invalid two-word"):
        reported_pair({"name": REPORT_NAME, "arguments": args})


def test_pre_timer_report_is_rejected_without_receipt_or_score():
    turn = Turn(1)
    seen = set()
    answer = {"name": REPORT_NAME, "call_id": "early",
              "arguments": {"top": "unknown", "bottom": "unknown"}}
    with pytest.raises(Blocked, match="Two-word report before timer start"):
        turn.route_report(answer, 2, "", seen, discarded=0)
    assert not seen and not turn.timer_started and not turn.reported
    assert not turn.extra_reports and not turn.identified and not turn.receipt_queued


def test_only_one_exact_ordered_report_after_elapsed_can_score():
    event = {"name": REPORT_NAME, "call_id": "read",
             "arguments": {"top": "Blue", "bottom": "Sky"}}
    turn = Turn(1, words="blue sky", changed=3, delivered=4)
    with pytest.raises(Blocked):
        turn.accept_report(event, 5, "")
    elapsed = TIMER_NS + 2
    turn.timer_started, turn.timer_id = 2, "wait"
    assert turn.take_elapsed(elapsed) == "wait"
    turn.accept_report(event, elapsed + 1, "")
    assert turn.reported == turn.identified == elapsed + 1
    assert "after elapsed" in turn.report_timing()
    for words, at in (("sky blue", elapsed + 1), ("blue sky", 4),
                      ("blue sky", elapsed - 1), ("blue sky", elapsed)):
        turn = Turn(1, words=words, timer_started=2, timer_id="wait", changed=3, delivered=4)
        if at >= elapsed:
            turn.take_elapsed(elapsed)
        turn.accept_report(event, at, "")
        assert not turn.identified and turn.reported == at
        if at < elapsed:
            turn.take_elapsed(elapsed)
        assert ("excluded" in turn.report_timing()) == (at <= elapsed)
        with pytest.raises(Blocked):
            turn.accept_report(dict(event, call_id="retry"), elapsed + 2, "")
        turn.finish(2 * SECOND + 1, timer=True)
        assert turn.timer_overlap() and not turn.identified
        summary = report([turn], timer=True, structured=True)[1]
        assert "G02: 0/30" in summary
        assert f"at or before elapsed (excluded): {int(at <= elapsed)}." in summary
        assert f"including misses: n={int(at > elapsed)}" in summary


@pytest.mark.parametrize("current", ["blue sky", "grey tree", "tree green"])
def test_previous_pair_has_separate_diagnostics_and_never_scores(current):
    turn = Turn(SECOND, words=current, timer_started=SECOND, timer_id="wait",
                changed=2 * SECOND, revision=1)
    turn.record_handoff(1, 2 * SECOND + 1, 2 * SECOND + 2)
    turn.take_elapsed(SECOND + TIMER_NS)
    answer = {"name": REPORT_NAME, "call_id": "answer",
              "arguments": {"top": "Green", "bottom": "Tree"}}
    turn.accept_report(answer, 4 * SECOND, "green tree")
    assert turn.previous_seen and turn.report_miss == "previous" and not turn.identified
    turn.finish(5 * SECOND, timer=True)
    passed, summary = report([turn], timer=True, structured=True)
    assert not passed and "G02: 0/30" in summary
    assert "including misses: n=1, median 2000.0 ms, p95 2000.0 ms, max 2000.0 ms" in summary
    assert "correct report only: n=0, median unknown" in summary
    assert "matching previous pair: 1" in summary and "previous (1) 1-1" in summary
    assert "reversed: 0, one position correct: 0, other: 0" in summary
    assert "green" not in summary.lower() and "tree" not in summary.lower()


@pytest.mark.parametrize("early,correct", [(True, True), (False, False), (False, True)])
def test_extra_report_cannot_replace_first_answer_or_time(early, correct):
    turn = Turn(1, words="blue sky", timer_started=2, timer_id="wait", changed=3, delivered=4)
    seen = {"wait"}
    elapsed = TIMER_NS + 2
    first = {"name": REPORT_NAME, "call_id": "first",
             "arguments": {"top": "blue" if correct else "grey", "bottom": "sky"}}
    if not early:
        assert turn.take_elapsed(elapsed) == "wait"
    at = elapsed - 1 if early else elapsed + 1
    assert turn.route_report(first, at, "grey sky", seen, discarded=0) == REPORT_NAME
    if early:
        assert turn.take_elapsed(elapsed) == "wait"
    expected = (at, at if correct and not early else 0, not correct)
    assert (turn.reported, turn.identified, turn.previous_seen) == expected
    extra = dict(first, call_id="extra",
                 arguments={"top": "grey" if correct and not early else "blue", "bottom": "sky"})
    miss = turn.report_miss
    for index in range(MAX_EXTRA_PER_TURN):
        call = dict(extra, call_id=f"extra{index}")
        assert turn.route_report(call, elapsed + 2 + index, "grey sky", seen,
                                 discarded=index) == RECEIPT_ONLY
        assert (turn.reported, turn.identified, turn.previous_seen) == expected
        assert turn.report_miss == miss and turn.extra_reports == index + 1
        assert not turn.end and turn.timer_returned == elapsed
    assert seen == {"wait", "first", "extra0", "extra1", "extra2"}
    turn.finish(2 * SECOND + 1, timer=True)
    passed, summary = report([turn], timer=True, structured=True)
    assert not passed and f"G02: {int(correct and not early)}/30" in summary


def test_report_receipt_is_bounded_and_rejects_replays_and_invalid_input():
    turn = Turn(1, timer_started=2, timer_id="wait", changed=3, delivered=4)
    seen = {"wait", "previous"}
    call = {"name": REPORT_NAME, "call_id": "one", "arguments": {"top": "a", "bottom": "b"}}
    assert turn.route_report(call, 5, "", seen, discarded=0) == REPORT_NAME
    for key in ("one", "wait", "previous"):
        with pytest.raises(Blocked, match="Repeated report identifier"):
            turn.route_report(dict(call, call_id=key), 6, "", seen, discarded=0)
    with pytest.raises(Blocked, match="Invalid two-word report"):
        turn.route_report(dict(call, call_id="bad", arguments={}), 6, "", seen, discarded=0)
    assert not turn.extra_reports and "bad" not in seen
    for index, key in enumerate(("two", "three", "four")):
        assert turn.route_report(dict(call, call_id=key), 7 + index, "", seen,
                                 discarded=index) == RECEIPT_ONLY
    with pytest.raises(Blocked, match="Too many"):
        turn.route_report(dict(call, call_id="five"), 10, "", seen, discarded=3)
    assert "five" not in seen and turn.extra_reports == 3
    assert turn.take_elapsed(TIMER_NS + 2) == "wait"
    turn.finish(2 * SECOND + 1, timer=True)
    with pytest.raises(Blocked, match="outside"):
        turn.route_report(dict(call, call_id="late"), 3 * SECOND, "", seen, discarded=3)
    following = Turn(3 * SECOND, timer_started=3 * SECOND + 1, timer_id="next")
    with pytest.raises(Blocked, match="Repeated report identifier"):
        following.route_report(dict(call, call_id="four"), 4 * SECOND, "", seen, discarded=3)


def test_shared_wait_burst_does_not_reopen_tools_or_create_another_result():
    turn = Turn(1)
    seen = set()
    timer = {"name": TIMER_NAME, "call_id": "timer", "arguments": {}}
    assert turn.start_timer(timer, 2, structured=True, seen=seen) == TIMER_NAME
    assert turn.start_timer(dict(timer, call_id="waiter"), 3,
                            structured=True, seen=seen) == SHARED_TIMER
    end = TIMER_NS + 2
    assert turn.elapsed_calls(end) == ("timer", "waiter")
    answer = {"name": REPORT_NAME, "call_id": "first", "arguments": {"top": "a", "bottom": "b"}}
    assert turn.route_report(answer, end + 1, "", seen, discarded=0) == REPORT_NAME
    for i in (0, 1):
        event = dict(answer, call_id=f"more{i}")
        assert turn.route_report(event, end + 2 + i, "", seen, discarded=i) == RECEIPT_ONLY
        assert json.loads(report_ack(event["call_id"]))["result"] == {"status": "received"}
    assert turn.reported == end + 1 and not turn.identified
    assert turn.elapsed_calls(end + 4) == () and turn.timer_returned == end
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(dict(timer, call_id="again"), end + 4, structured=True, seen=seen)
    with pytest.raises(Blocked, match="No changed frame"):
        turn.finish(end + 5, timer=True)


def test_session_cap_stops_only_further_extras_and_preserves_replay_guard():
    assert MAX_EXTRA_REPORTS == LIMIT == 30
    seen = set()
    turn = Turn(1, timer_started=2, timer_id="wait")
    call = {"name": REPORT_NAME, "call_id": "first", "arguments": {"top": "a", "bottom": "b"}}
    assert turn.route_report(call, 3, "", seen, discarded=29) == REPORT_NAME
    last = dict(call, call_id="last")
    assert turn.route_report(last, 4, "", seen, discarded=29) == RECEIPT_ONLY
    with pytest.raises(Blocked, match="limit reached for the trial"):
        turn.route_report(dict(call, call_id="overflow"), 5, "", seen, discarded=30)
    assert turn.extra_reports == 1 and "overflow" not in seen
    following = Turn(6, timer_started=7, timer_id="next")
    with pytest.raises(Blocked, match="Repeated report identifier"):
        following.route_report(last, 8, "", seen, discarded=30)
    assert following.route_report(dict(call, call_id="new"), 9, "", seen, discarded=30) == REPORT_NAME
    with pytest.raises(Blocked, match="limit reached for the trial"):
        following.route_report(dict(call, call_id="again"), 10, "", seen, discarded=30)
    assert following.reported == 9 and not following.extra_reports


def test_summary_rechecks_elapsed_order_even_if_an_early_match_is_marked():
    # A diagnostic timestamp alone cannot establish correct call ordering.
    turn = Turn(1, timer_started=2, changed=3, delivered=4, reported=5,
                identified=5, timer_returned=TIMER_NS + 2, end=2 * SECOND + 1)
    assert turn.timer_overlap()
    passed, summary = report([turn], timer=True, structured=True)
    assert not passed and "G02: 0/30" in summary


def test_round_number_is_the_only_variable_in_a_timed_input():
    first = json.loads(turn_input(timer=True, start_number=1))
    text = first["content"][0]["text"]
    assert text.startswith("Round 1. ")
    for n in range(2, MAX_TIMED_STARTS + 1):
        payload = json.loads(turn_input(timer=True, start_number=n))
        payload["content"][0]["text"] = payload["content"][0]["text"].replace(
            f"Round {n}. ", "Round 1. ", 1)
        assert payload == first
    for invalid in (0, -1, True, 1.5, "2", MAX_TIMED_STARTS + 1):
        with pytest.raises(Blocked, match="start number"):
            turn_input(timer=True, start_number=invalid)


def test_only_skipped_timed_starts_may_extend_the_budget():
    assert (LIMIT, MAX_REPLACEMENTS, MAX_TIMED_STARTS) == (30, 6, 36)
    for n in range(MAX_REPLACEMENTS + 1):
        check_start_budget(29 + n, n, timer=True)
        with pytest.raises(Blocked, match="limit"):
            check_start_budget(30 + n, n, timer=True)
    for starts, skipped in ((7, 7), (0, 1), (36, 6), (36, 7), (15, -1)):
        with pytest.raises(Blocked):
            check_start_budget(starts, skipped, timer=True)
    check_start_budget(29, 0, timer=False)
    with pytest.raises(Blocked):
        check_start_budget(30, 1, timer=False)
    with pytest.raises(Blocked):
        turn_input(timer=False, start_number=31)


@pytest.mark.parametrize("field", [
    "timer_started", "timer_returned", "revision", "changed", "delivered", "identified",
    "reported", "extra_reports", "waiter_id", "end", "first_pair", "previous_seen",
    "pending_handoffs", "words", "timer_id", "replies", "receipt_queued",
])
def test_never_reclassify_a_started_timer_or_visible_challenge_as_empty(field):
    turn = Turn(1)
    assert turn.empty_start()
    setattr(turn, field, 2)
    assert not turn.empty_start()
    assert turn.blank_start_reason(RequestOutput(model=4), structured=True, neutral=True) is None


def test_model_only_blank_start_keeps_one_shared_allowance_and_no_score():
    # The interrupted start had four model deltas attributed to the transcript start.
    speech = RequestOutput(model=4, attributed=4)
    quiet = RequestOutput()
    turn = Turn(1)
    assert turn.blank_start_reason(speech, structured=False, neutral=True) is None
    assert turn.blank_start_reason(speech, structured=True, neutral=False) is None
    assert turn.blank_start_reason(quiet, structured=True, neutral=False) is None
    assert turn.blank_start_reason(quiet, structured=False, neutral=True) == "silent"
    reasons = [turn.blank_start_reason(output, structured=True, neutral=True)
               for output in (quiet, speech) * 3]
    assert reasons == ["silent", "model speech"] * 3
    check_start_budget(29 + len(reasons), len(reasons), timer=True)
    with pytest.raises(Blocked, match="Too many starts"):
        check_start_budget(23 + len(reasons) + 1, len(reasons) + 1, timer=True)
    assert not (turn.end or turn.reported or turn.changed or turn.identified)


@pytest.mark.parametrize("extra", [{"user": 1}, {"other": 1}, {"before_progress": 1},
                                   {"interim": 4}])
def test_uncertain_or_mixed_speech_cannot_replace_a_start(extra):
    output = RequestOutput(model=4, **extra)
    assert Turn(1).blank_start_reason(output, structured=True, neutral=True) is None


def test_model_speech_requires_consistent_attribution_across_the_request():
    output = RequestOutput()
    start = {"event_type": "output.transcript.start", "transcript_id": "one", "source": "model"}
    delta = {"event_type": "output.transcript.delta", "transcript_id": "one", "text": "private"}
    output.note(start, in_progress=True)
    output.note(delta, in_progress=True)
    assert Turn(1).blank_start_reason(output, structured=True, neutral=True) == "model speech"
    output.note(dict(start, source="user", transcript_id="two"), in_progress=True)
    output.note(dict(delta, source="model", transcript_id="two"), in_progress=True)
    output.clear_sources()
    assert output.model == output.other == 1
    assert Turn(1).blank_start_reason(output, structured=True, neutral=True) is None
    assert "private" not in output.summary() + repr(output)


def test_generated_words_or_outstanding_call_cannot_be_ignored():
    assert not Turn(1, words="two words").empty_start()
    assert not Turn(1, timer_id="pending").empty_start()


def test_output_without_a_timer_is_not_an_empty_start():
    turn = Turn(1)
    assert turn.empty_start()
    assert not turn.empty_start(transcript_seen=True)
    turn.observe("No timer", 2)
    assert turn.replies == 1 and not turn.empty_start()
    with pytest.raises(Blocked, match="without calling the timer"):
        turn.finish(3, timer=True)


def test_unlabelled_deltas_use_only_an_active_unambiguous_start():
    output = RequestOutput()
    start = {"event_type": "output.transcript.start", "transcript_id": "private-id", "source": "model"}
    delta = {"event_type": "output.transcript.delta", "transcript_id": "private-id", "text": "private"}
    output.note(start, in_progress=False)
    output.note(dict(start, transcript_id="second", source="user"), in_progress=False)
    assert not output.seen
    output.note(delta, in_progress=True)
    output.note(dict(delta, transcript_id="second"), in_progress=True)
    output.note(dict(delta, source="user"), in_progress=True)
    output.note(dict(delta, source="untrusted"), in_progress=True)
    assert (output.model, output.user, output.other, output.attributed) == (1, 1, 2, 2)
    output.note(dict(start, event_type="output.transcript.stop"), in_progress=True)
    output.note(delta, in_progress=True)
    output.note(dict(start, transcript_id="second"), in_progress=True)
    output.note(dict(delta, transcript_id="second"), in_progress=True)
    output.note(start, in_progress=True)
    output.clear_sources()
    output.note(delta, in_progress=True)
    assert output.other == 5 and output.attributed == 2
    assert "private" not in output.summary() + repr(output)
    assert not Turn(1).empty_start(transcript_seen=output.seen)


def test_transcript_tracking_is_bounded_even_without_stops():
    output = RequestOutput()
    for key in [*(str(n) for n in range(9)), "", "x" * 257, None, []]:
        output.note({"event_type": "output.transcript.start", "transcript_id": key,
                     "source": "model"}, in_progress=True)
        output.note({"event_type": "output.transcript.delta", "transcript_id": key,
                     "text": "nonblank"}, in_progress=True)
    assert output.model == output.attributed == 8
    assert output.other == 5 and output.seen


@pytest.mark.parametrize("source,category", [
    ("model", "model"), ("user", "user"), ("untrusted", "other"), (None, "other"),
])
def test_pre_timer_fragments_block_replacement_without_retaining_text(source, category):
    output = RequestOutput()
    for value in (None, "", " \n"):
        output.note({"text": value}, in_progress=False)
    assert Turn(1).empty_start(transcript_seen=output.seen)
    output.note({"source": source, "text": "private", "transcription_type": "interim"},
                in_progress=False)
    assert not Turn(1).empty_start(transcript_seen=output.seen)
    output.note({"source": source, "text": "private", "transcription_type": "final"},
                in_progress=True)
    assert getattr(output, category) == 2
    assert output.before_progress == output.interim == 1
    assert f"{category}=2" in output.summary()
    assert all(word not in output.summary() + repr(output) for word in ("private", "untrusted"))
    with pytest.raises(Blocked, match="Invalid transcript text"):
        output.note({"text": ["private"]}, in_progress=True)
    assert not RequestOutput().seen


def test_fixed_deadline_has_no_dependency_on_words_or_media():
    turn = Turn(1)
    assert turn.timer_phase() == "awaiting timer call"
    call = {"name": TIMER_NAME, "arguments": {}, "call_id": "a"}
    turn.start_timer(call, 2)
    assert turn.timer_phase() == "timer running"
    assert turn.take_elapsed(TIMER_NS + 1) is None
    assert turn.take_elapsed(TIMER_NS + 2) == "a"
    assert turn.take_elapsed(TIMER_NS + 3) is None
    assert turn.timer_phase() == "awaiting finalized speech"
    assert not turn.timer_overlap()
    assert not turn.start_timer(call, TIMER_NS + 4)
    assert turn.take_elapsed(TIMER_NS + 5) is None
    with pytest.raises(Blocked, match="Second timer call after result"):
        turn.start_timer(dict(call, call_id="b"), TIMER_NS + 6)


def test_two_pending_ids_share_one_deadline_after_handoff():
    turn = Turn(1)
    seen = set()
    call = {"name": TIMER_NAME, "arguments": {}, "call_id": "first"}
    extra = dict(call, call_id="second")
    deadline = 2 + TIMER_NS
    assert turn.start_timer(call, 2, structured=True, seen=seen) == TIMER_NAME
    turn.changed, turn.delivered = 3, 4
    assert turn.start_timer(extra, deadline - 1, structured=True, seen=seen) == SHARED_TIMER
    assert (turn.timer_started, turn.changed, turn.delivered) == (2, 3, 4)
    assert seen == {"first", "second"}
    assert "second" not in repr(turn)
    for item in (call, extra):
        assert turn.start_timer(item, deadline - 1, structured=True, seen=seen) is None
    assert turn.elapsed_calls(deadline - 1) == ()
    ids = turn.elapsed_calls(deadline)
    assert ids == ("first", "second")
    for key in ids:
        receipt = json.loads(timer_result(key))
        assert receipt["call_id"] == key and receipt["result"] == {"status": "elapsed"}
    for item in (call, extra):
        assert turn.start_timer(item, deadline + 1, structured=True, seen=seen) is None
    assert turn.elapsed_calls(deadline + 1) == ()
    assert turn.timer_returned == deadline
    turn.finish(3 * SECOND, timer=True)
    assert turn.timer_overlap() and not turn.timer_id and not turn.waiter_id
    assert not turn.identified
    following = Turn(4 * SECOND)
    with pytest.raises(Blocked, match="Repeated timer identifier"):
        following.start_timer(extra, 4 * SECOND + 1, structured=True, seen=seen)
    assert not following.timer_started


def test_shared_timer_rejects_replay_extra_calls_and_late_or_malformed_requests():
    turn = Turn(1)
    seen = {"old"}
    call = {"name": TIMER_NAME, "arguments": {}, "call_id": "first"}
    assert turn.start_timer(call, 2, structured=True, seen=seen) == TIMER_NAME
    extra = dict(call, call_id="second")
    for bad in (dict(extra, call_id="old"), dict(extra, arguments={"duration": 1}),
                dict(extra, name="other"), dict(extra, call_id="")):
        with pytest.raises(Blocked):
            turn.start_timer(bad, 3, structured=True, seen=seen)
    assert not turn.waiter_id and seen == {"old", "first"}
    turn.start_timer(extra, 4, structured=True, seen=seen)
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(dict(extra, call_id="third"), 5, structured=True, seen=seen)
    with pytest.raises(Blocked, match="Repeated report identifier"):
        turn.route_report(dict(extra, name=REPORT_NAME), 6, "", seen, discarded=0)
    assert not turn.reported and "third" not in seen
    assert turn.elapsed_calls(TIMER_NS + 2) == ("first", "second")


def test_late_timer_request_reuses_elapsed_once_without_changing_scoring():
    turn = Turn(1)
    seen = {"old"}
    call = {"name": TIMER_NAME, "call_id": "first", "arguments": {}}
    assert turn.start_timer(call, 2, structured=True, seen=seen) == TIMER_NAME
    turn.words, turn.changed, turn.delivered = "blue sky", 3, 4
    deadline = 2 + TIMER_NS
    assert turn.elapsed_calls(deadline) == ("first",)
    extra = dict(call, call_id="late")
    for bad in (dict(extra, call_id="old"), dict(extra, arguments={"reset": True}),
                dict(extra, name="other"), dict(extra, call_id="")):
        with pytest.raises(Blocked):
            turn.start_timer(bad, deadline + 1, structured=True, seen=seen)
    assert not turn.waiter_id and seen == {"old", "first"}
    assert turn.start_timer(extra, deadline + 2, structured=True, seen=seen) == REUSE_ELAPSED
    assert turn.start_timer(extra, deadline + 3, structured=True, seen=seen) is None
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(dict(call, call_id="third"), deadline + 4, structured=True, seen=seen)
    assert turn.elapsed_calls(deadline + 5) == ()
    assert (turn.timer_started, turn.timer_returned, turn.changed, turn.delivered) == (2, deadline, 3, 4)
    assert not turn.reported and not turn.identified
    answer = {"name": REPORT_NAME, "call_id": "late", "arguments": {"top": "blue", "bottom": "sky"}}
    with pytest.raises(Blocked, match="Repeated report"):
        turn.route_report(answer, deadline + 6, "", seen, discarded=0)
    assert turn.route_report(dict(answer, call_id="read"), deadline + 7, "", seen, discarded=0) == REPORT_NAME
    assert turn.identified == deadline + 7
    turn.finish(2 * SECOND + 1, timer=True)
    assert turn.timer_overlap() and not turn.waiter_id
    with pytest.raises(Blocked, match="Repeated timer"):
        Turn(3 * SECOND).start_timer(extra, 4 * SECOND, structured=True, seen=seen)


def test_extra_request_at_deadline_waits_for_dispatch_and_uses_the_only_slot():
    turn = Turn(1, timer_started=2, timer_id="first")
    call = {"name": TIMER_NAME, "call_id": "second"}
    deadline = TIMER_NS + 2
    assert turn.start_timer(call, deadline, structured=True) == SHARED_TIMER
    assert not turn.timer_returned
    assert turn.elapsed_calls(deadline + 1) == ("first", "second")
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(dict(call, call_id="third"), deadline + 2, structured=True)
    assert turn.elapsed_calls(deadline + 3) == ()


def test_first_report_closes_extra_timer_slot_even_when_early():
    call = {"name": TIMER_NAME, "call_id": "second"}
    turn = Turn(1, timer_started=2, timer_id="first", reported=3)
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(call, 4, structured=True)
    assert turn.elapsed_calls(TIMER_NS + 2) == ("first",)
    with pytest.raises(Blocked, match="Extra timer call"):
        turn.start_timer(call, TIMER_NS + 3, structured=True)
    assert not turn.waiter_id


@pytest.mark.parametrize("top,bottom,category", [
    ("UNKNOWN", "sky", "unknown"), ("sky", "blue", "reversed"),
    ("grey", "sky", "one position correct"), ("green", "tree", "other"),
])
def test_first_miss_summary_is_aggregate_only(top, bottom, category):
    turn = Turn(1, words="blue sky", timer_started=2, timer_id="wait", changed=3, delivered=4)
    assert turn.take_elapsed(TIMER_NS + 2) == "wait"
    seen = {"wait"}
    event = {"name": REPORT_NAME, "call_id": "read", "arguments": {"top": top, "bottom": bottom}}
    assert turn.route_report(event, TIMER_NS + 3, "", seen, discarded=0) == REPORT_NAME
    correction = dict(event, call_id="again", arguments={"top": "blue", "bottom": "sky"})
    assert turn.route_report(correction, TIMER_NS + 4, "", seen, discarded=0) == RECEIPT_ONLY
    turn.finish(2 * SECOND + 1, timer=True)
    passed, summary = report([turn], timer=True, structured=True)
    assert not passed and "G02: 0/30" in summary and f"{category}: 1" in summary
    assert all(word not in summary for word in ("blue", "sky", "grey", "green", "tree", "UNKNOWN"))
    assert "Recognized updates at or above 3 s: 0." in summary


def test_tool_updates_carry_no_user_input_or_additional_authority():
    for available in (True, False):
        update = json.loads(timer_tools(available=available))
        assert set(update) == {"event_type", "system_instruction", "tools"}
        assert update["event_type"] == "interaction.update"
        config = session_config(timer=True)
        assert update["tools"] == (config["tools"] if available else [])
        if available:
            assert update["system_instruction"] == config["system_instruction"]
        else:
            assert "No more tools" in update["system_instruction"]
            assert TIMER_NAME not in update["system_instruction"]


def test_repeated_delivery_cannot_restart_or_extend_a_timer():
    turn = Turn(1)
    call = {"name": TIMER_NAME, "arguments": {}, "call_id": "a"}
    assert turn.start_timer(call, 2)
    assert not turn.start_timer(call, TIMER_NS)
    with pytest.raises(Blocked, match="distinct timer call"):
        turn.start_timer(dict(call, call_id="b"), TIMER_NS)
    with pytest.raises(Blocked, match="arguments rejected"):
        turn.start_timer(dict(call, arguments={"new": True}), TIMER_NS)
    assert turn.take_elapsed(TIMER_NS + 2) == "a"
    assert turn.take_elapsed(TIMER_NS + 3) is None


@pytest.mark.parametrize("bad", [{"name": "another"}, {"arguments": {"duration": 3}},
                                 {"arguments": []}, {"call_id": ""}, {"call_id": "a\nb"},
                                 {"call_id": 3}, {"call_id": "a" * 257}])
def test_reject_untrusted_calls(bad):
    turn = Turn(1)
    with pytest.raises(Blocked):
        turn.start_timer({"name": TIMER_NAME, "call_id": "a", **bad}, 2)
    assert turn.take_elapsed(TIMER_NS + 3) is None


def test_timer_cannot_finish_after_idle_or_qualify_late_handoff():
    turn = Turn(1)
    turn.start_timer({"name": TIMER_NAME, "call_id": "a"}, 2)
    turn.end = 3
    assert turn.take_elapsed(TIMER_NS + 2) is None
    late = Turn(1, changed=3, delivered=TIMER_NS + 3, end=TIMER_NS + 5,
                timer_started=2, timer_returned=TIMER_NS + 2)
    assert not late.timer_overlap()


def test_quiet_period_restarts_on_activity_and_requires_idle():
    quiet = BetweenRequests()
    assert not quiet.settled(QUIET_NS)
    quiet.activity(1)
    assert not quiet.settled(QUIET_NS)
    assert quiet.settled(QUIET_NS + 1)
    quiet.activity(2 * QUIET_NS, busy=True)
    quiet.activity(3 * QUIET_NS, busy=True)
    assert quiet.excluded == 1 and not quiet.settled(5 * QUIET_NS)
    quiet.activity(6 * QUIET_NS, busy=False)
    quiet.activity(7 * QUIET_NS - 1)
    assert not quiet.settled(7 * QUIET_NS)
    assert quiet.settled(8 * QUIET_NS)


def test_skipped_start_keeps_timer_withdrawn_through_continuous_quiet():
    gap = BetweenRequests()
    idle = 2 * QUIET_NS
    assert gap.close_structured(Turn(1), idle) == WITHDRAW_TOOLS
    assert not gap.settled(idle + QUIET_NS)
    gap.activity(idle + QUIET_NS, busy=True)
    assert not gap.settled(idle + 3 * QUIET_NS)
    with pytest.raises(Blocked, match="Unrequested timer between requests"):
        gap.discard_late({"name": TIMER_NAME}, idle + 3 * QUIET_NS, set())
    gap.activity(idle + 4 * QUIET_NS, busy=False)
    gap.activity(idle + 5 * QUIET_NS)
    assert gap.excluded == 1
    assert not gap.settled(idle + 7 * QUIET_NS - 1)
    assert gap.settled(idle + 7 * QUIET_NS)


def test_after_idle_even_an_exact_report_is_discarded_and_requires_fresh_idle():
    turn = Turn(1, words="blue sky", timer_started=2, timer_id="wait", changed=3, delivered=4)
    assert turn.elapsed_calls(TIMER_NS + 2) == ("wait",)
    end = 2 * SECOND + 1
    turn.finish(end, timer=True)
    original = report([turn], timer=True, structured=True)
    gap = BetweenRequests()
    assert gap.close_structured(turn, end) == WITHDRAW_TOOLS
    seen = {"wait"}
    answer = {"name": REPORT_NAME, "call_id": "late", "arguments": {"top": "blue", "bottom": "sky"}}
    gap.activity(end + 1, busy=True)
    assert gap.discard_late(answer, end + 2, seen) == RECEIPT_ONLY
    assert seen == {"wait", "late"} and gap.late_reports == gap.excluded == 1
    assert gap.receipt_pending_idle and not gap.missing_report
    assert not gap.settled(end + 2 * QUIET_NS)
    assert not turn.identified and not turn.reported and turn.end == end
    assert report([turn], timer=True, structured=True) == original
    assert "G02: 0/30" in original[1]
    idle = end + 3 * QUIET_NS
    gap.activity(idle, busy=False)
    ready = idle + 2 * QUIET_NS
    assert not gap.receipt_pending_idle and not gap.settled(ready - 1)
    assert gap.settled(ready)
    with pytest.raises(Blocked, match="Unexpected report"):
        gap.discard_late(dict(answer, call_id="another"), ready, seen)
    following = Turn(ready)
    with pytest.raises(Blocked, match="Repeated report identifier"):
        following.route_report(answer, following.start + 1, "", seen, discarded=0)


def test_between_requests_never_runs_timers_or_acknowledges_invalid_reports():
    gap = BetweenRequests(missing_report=True)
    seen = {"reused"}
    answer = {"name": REPORT_NAME, "call_id": "new", "arguments": {"top": "a", "bottom": "b"}}
    for invalid, reason in (
        ({"name": TIMER_NAME, "arguments": {}, "call_id": "new"}, "Unrequested timer"),
        (dict(answer, name="untrusted"), "Unknown function"),
        (dict(answer, arguments={"top": "a"}), "Invalid two-word report"),
        (dict(answer, call_id="reused"), "Repeated report identifier"),
        (dict(answer, call_id=""), "Invalid function call identifier"),
    ):
        with pytest.raises(Blocked, match=reason) as caught:
            gap.discard_late(invalid, 3, seen)
        assert "untrusted" not in str(caught.value)
    assert gap.missing_report and not gap.late_reports and seen == {"reused"}


def test_no_late_receipt_before_first_turn_after_empty_start_or_after_report():
    gap = BetweenRequests()
    answer = {"name": REPORT_NAME, "call_id": "late", "arguments": {"top": "a", "bottom": "b"}}
    with pytest.raises(Blocked, match="Unexpected report"):
        gap.discard_late(answer, 1, set())
    assert gap.close_structured(Turn(2), 3) == WITHDRAW_TOOLS
    with pytest.raises(Blocked, match="Unexpected report"):
        gap.discard_late(answer, 4, set())
    turn = Turn(5, timer_started=6, timer_id="wait", changed=7, delivered=8, words="a b")
    turn.take_elapsed(TIMER_NS + 6)
    turn.accept_report(dict(answer, call_id="first"), TIMER_NS + 7, "")
    turn.finish(3 * SECOND, timer=True)
    assert gap.close_structured(turn, turn.end) is None
    with pytest.raises(Blocked, match="Unexpected report"):
        gap.discard_late(answer, turn.end + 1, set())
    assert not gap.late_reports and not gap.missing_report


def test_idle_cannot_close_an_incomplete_timer_as_an_observation():
    turn = Turn(1)
    with pytest.raises(Blocked, match="without calling"):
        turn.finish(2, timer=True)
    turn.start_timer({"name": TIMER_NAME, "call_id": "a"}, 3)
    with pytest.raises(Blocked, match="pending"):
        turn.finish(4, timer=True)
    turn.take_elapsed(TIMER_NS + 3)
    with pytest.raises(Blocked, match="No changed frame"):
        turn.finish(TIMER_NS + 4, timer=True)
    assert not turn.end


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
    for operation in (live.open, live.take, live.begin, live.take_elapsed,
                      live.reset_panel, live.ready_for_request):
        with pytest.raises(Blocked):
            operation()
    assert not live.handoffs and not live.turns


@pytest.mark.parametrize("reason", [
    "Operator stopped", "Public panel lost focus", "Model went idle while the timer was pending",
])
def test_first_stop_survives_late_events_and_worker_cleanup(reason):
    live = LiveTransport(Grant(None, 1, RECIPIENT, False, False, Event()),
                         foreground=forbidden, match=forbidden)
    trial = gemini_live.GeminiTrial(live)
    live.stop(reason)
    assert live.grant.revoked.is_set() and live.stop_reason == reason
    for callback in (live.take, live.reset_panel, lambda: live.receive_events({})):
        with pytest.raises(TrialStopped) as error:
            callback()
        assert str(error.value) == reason
        trial.fail(error.value)
    live.stop("All event channels closed")
    live.stop()
    assert trial.failure == live.stop_reason == reason
    assert not live.interrupted_phase() and not live.challenge_count()


def test_session_exception_is_sanitized_before_shutdown():
    live = LiveTransport(Grant(None, 1, RECIPIENT, False, False, Event()),
                         foreground=forbidden, match=forbidden)
    trial = gemini_live.GeminiTrial(live)
    trial.status("Waiting for event channel")
    trial.fail(TimeoutError("private transport details"))
    assert live.grant.revoked.is_set()
    with pytest.raises(TrialStopped) as error:
        live.check()
    trial.fail(error.value)
    assert trial.failure == "Waiting for event channel failed (TimeoutError)"
    assert str(error.value) == trial.failure
    trial.fail(OSError("private cleanup details"))
    assert trial.cleanup_failure == "Waiting for event channel failed (OSError)"
    assert trial.failure == str(error.value)


def test_cleanup_does_not_assign_a_failure_to_a_clean_stop():
    live = LiveTransport(Grant(None, 1, RECIPIENT, False, False, Event()),
                         foreground=forbidden, match=forbidden)
    trial = gemini_live.GeminiTrial(live)
    live.stop()
    with pytest.raises(TrialStopped):
        live.reset_panel()
    live.stop("All event channels closed")
    assert live.grant.revoked.is_set() and not trial.failure
    trial.fail(OSError("private cleanup details"))
    assert trial.failure == "Local only failed (OSError)"


def test_startup_timeout_reports_last_stage_without_revealing_exception(monkeypatch):
    live = LiveTransport(Grant(None, 1, RECIPIENT, False, False, Event()),
                         foreground=forbidden, match=forbidden)
    trial = gemini_live.GeminiTrial(live)

    async def check():
        assert gemini_live._STARTUP_SECONDS == 14
        with pytest.raises(Blocked) as failure:
            async with trial._startup_deadline():
                trial.status("Create interaction")
                async with asyncio.timeout(0):
                    await asyncio.sleep(0)
        assert "Create interaction failed (TimeoutError)" in str(failure.value)

        monkeypatch.setattr(gemini_live, "_STARTUP_SECONDS", 0)
        with pytest.raises(Blocked) as failure:
            async with trial._startup_deadline():
                trial.status("Negotiate video: awaiting response headers")
                await asyncio.sleep(0)
        assert str(failure.value).startswith(
            "Negotiate video: awaiting response headers failed (startup deadline) after ")
        assert str(failure.value).endswith(" s of startup")

    asyncio.run(check())


def test_startup_cancellation_propagates():
    live = LiveTransport(Grant(None, 1, RECIPIENT, False, False, Event()),
                         foreground=forbidden, match=forbidden)
    trial = gemini_live.GeminiTrial(live)

    async def check():
        async with trial._startup_deadline():
            asyncio.current_task().cancel()
            await asyncio.sleep(0)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(check())


def test_signaling_reserves_remaining_startup_time_for_response():
    aiohttp = pytest.importorskip("aiohttp")

    async def check():
        async with gemini_live._signaling_http(forbidden) as http:
            assert http.timeout.total is None
            assert http.timeout.connect == 5 < http.timeout.ceil_threshold
            assert not http.trust_env and isinstance(http.cookie_jar, aiohttp.DummyCookieJar)
        assert http.closed

    asyncio.run(check())


def test_closed_grant_reports_the_initial_stop_without_access():
    live = LiveTransport(Grant(None, 1, RECIPIENT, True, True, Event()),
                         foreground=forbidden, match=forbidden)
    for check in (live.check, live.take, live.ready_for_request):
        with pytest.raises(Blocked, match="Trial has not started"):
            check()
    assert live.grant.revoked.is_set()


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


def test_fragments_are_only_diagnostic_until_finalized():
    turn = Turn(1, words="purple rose", changed=2)
    transcript = Transcript()
    transcript.append("Purple rose. ", turn, 3)
    turn.delivered = 4
    transcript.append("Purple, ", turn, 5)
    assert not transcript.first_pair
    transcript.append("rose.", turn, 6)
    assert transcript.first_pair == 6 and not turn.identified
    turn.observe(transcript.text, 7, eligible=transcript.eligible_text(),
                 first_pair=transcript.first_pair)
    assert turn.first_pair == 6 and turn.identified == 7
    assert "Purple" not in repr(transcript)
    with pytest.raises(Blocked):
        transcript.append("x" * 4096, turn, 8)


@pytest.mark.parametrize("prefix, suffix, identified", [
    ("ever", "green apple", False),
    ("EVER", "GREEN apple", False),
    ("ever", "green apple, green apple", True),
    ("ever ", "green apple", True),
    ("ever", ", green apple", True),
    ("green ", "apple", False),
])
def test_handoff_does_not_create_a_word_boundary(prefix, suffix, identified):
    turn = Turn(1, words="green apple", changed=2)
    transcript = Transcript()
    transcript.append(prefix, turn, 3)
    turn.delivered = 4
    for part in suffix:
        transcript.append(part, turn, 5)
    turn.observe(transcript.text, 6, eligible=transcript.eligible_text(),
                 first_pair=transcript.first_pair)
    assert bool(turn.identified) is identified
    assert bool(turn.first_pair) is identified


def test_partial_word_in_fragment_cannot_pass():
    turn = Turn(1, words="purple rose", changed=2, delivered=3)
    transcript = Transcript()
    transcript.append("purple rose", turn, 4)
    transcript.append("mary", turn, 5)
    turn.observe(transcript.text, 6, eligible=transcript.eligible_text(),
                 first_pair=transcript.first_pair)
    assert not turn.identified and not turn.first_pair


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


def test_structured_reveal_is_relative_to_timer_and_does_not_extend_it():
    start = perf_counter_ns()
    called = start + SECOND
    due = called + REPORT_REVEAL_NS
    deadline = called + TIMER_NS
    turn = Turn(start)
    turn.paints.append((due - 2, due - 1))
    assert turn.assisted_change_due(due - 1)
    assert not turn.assisted_change_due(due, structured=True)
    turn.start_timer({"name": TIMER_NAME, "call_id": "one"}, called, structured=True)
    assert not turn.assisted_change_due(due - 1, structured=True)
    assert turn.assisted_change_due(due, structured=True)
    assert not turn.assisted_change_due(due + MAX_AGE, structured=True)
    turn.paints.append((deadline - 2, deadline - 1))
    assert turn.assisted_change_due(deadline - 1, structured=True)
    assert not turn.assisted_change_due(deadline, structured=True)
    assert turn.elapsed_calls(deadline) == ("one",)
    with pytest.raises(Blocked, match="No changed frame"):
        turn.finish(deadline + 1, timer=True)


def test_early_timer_cannot_reveal_at_the_half_second_turn_boundary():
    start = perf_counter_ns()
    turn = Turn(start)
    called = start + 1
    turn.start_timer({"name": TIMER_NAME, "call_id": "one"}, called, structured=True)
    assert REPORT_REVEAL_NS == 625_000_000
    assert TIMER_NS - REPORT_REVEAL_NS == 725_000_000
    due = called + REPORT_REVEAL_NS
    turn.paints.append((start + CHANGE_DELAY - 1, start + CHANGE_DELAY))
    assert turn.assisted_change_due(start + CHANGE_DELAY)
    assert not turn.assisted_change_due(start + CHANGE_DELAY, structured=True)
    assert not turn.assisted_change_due(due - 1, structured=True)
    assert turn.assisted_change_due(due, structured=True)


def test_distinct_pending_sources_preserve_first_handoff_and_exclude_wrong_revision():
    turn = Turn(1, timer_started=2, timer_id="wait", changed=10, revision=2)
    turn.record_handoff(1, 11, 12)
    turn.record_handoff(2, 9, 13)
    turn.record_handoff(2, 15, 14)
    assert not turn.pending_handoffs and not turn.delivered
    turn.record_handoff(2, 15, 16)
    turn.record_handoff(2, 15, 17)
    turn.record_handoff(2, 14, 18)
    turn.record_handoff(2, 19, 20)
    assert turn.delivered == 16 and turn.pending_handoffs == 2
    assert turn.take_elapsed(2 + TIMER_NS) == "wait"
    turn.record_handoff(2, 21, 3 + TIMER_NS)
    assert turn.delivered == 16 and turn.pending_handoffs == 2
    assert not turn.identified and not turn.reported


@pytest.mark.parametrize("extras", [0, 1, 2])
def test_unknown_followed_by_discarded_reports_counts_once_without_credit(extras):
    turn = Turn(1, words="blue sky", timer_started=2, timer_id="wait", changed=3, delivered=4)
    seen = {"wait"}
    assert turn.take_elapsed(TIMER_NS + 2) == "wait"
    first = {"name": REPORT_NAME, "call_id": "first",
             "arguments": {"top": "unknown", "bottom": "unknown"}}
    assert turn.route_report(first, TIMER_NS + 3, "", seen, discarded=0) == REPORT_NAME
    for n in range(extras):
        later = dict(first, call_id=f"extra{n}", arguments={"top": "blue", "bottom": "sky"})
        assert turn.route_report(later, TIMER_NS + 4 + n, "", seen, discarded=n) == RECEIPT_ONLY
    turn.finish(2 * SECOND + 1, timer=True)
    passed, text = report([turn], timer=True, structured=True)
    assert not passed and "G02: 0/30" in text and not turn.identified
    assert turn.reported == TIMER_NS + 3 and turn.extra_reports == extras
    assert f"discarded extras in the same turn: {int(extras > 0)}/1." in text
    assert "blue" not in text and "sky" not in text


def test_handoff_ranges_distinguish_missing_and_unknown_without_credit():
    turn = Turn(1, timer_started=2, timer_id="wait", changed=10, revision=2, words="a b")
    turn.record_handoff(2, 11, 12)
    turn.take_elapsed(TIMER_NS + 2)
    turn.finish(2 * SECOND + 1, timer=True)
    unknown = Turn(1, timer_started=2, timer_id="read", changed=10, revision=3, words="a b")
    unknown.record_handoff(3, 11, 12)
    unknown.record_handoff(3, 13, 14)
    unknown.take_elapsed(TIMER_NS + 2)
    unknown.accept_report({"name": REPORT_NAME, "call_id": "answer",
                           "arguments": {"top": "unknown", "bottom": "b"}}, TIMER_NS + 3, "")
    unknown.finish(2 * SECOND + 1, timer=True)
    passed, text = report([turn, unknown], timer=True, structured=True)
    assert not passed and "G02: 0/30" in text
    assert "missing (1) 1-1, unknown (1) 2-2" in text
    turn.end = 0
    assert "missing (1)" not in report([turn], timer=True, structured=True)[1]


def test_handoff_breakdown_uses_correct_updates_and_keeps_full_change_delay():
    change = 2 * SECOND + REPORT_REVEAL_NS
    response = change + 3_100_000_000
    turn = Turn(SECOND, timer_started=2 * SECOND, timer_returned=2 * SECOND + TIMER_NS,
                changed=change, delivered=change + 100_000_000,
                identified=response, reported=response, end=6 * SECOND)
    passed, text = report([turn], timer=True, structured=True)
    assert not passed and "update p95 3100.0 ms" in text
    assert "change to local handoff p95 100.0 ms, handoff to correct update p95 3000.0 ms" in text
    turn.reported = turn.timer_returned
    _, text = report([turn], timer=True, structured=True)
    assert "G02: 0/30" in text and "handoff to correct update p95 unknown" in text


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
