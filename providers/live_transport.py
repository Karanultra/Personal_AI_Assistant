"""Read-only #46 trial. One source, one revocable grant and one video slot."""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field
from math import ceil
import re
from statistics import median
from threading import Event, Lock
from time import perf_counter_ns

from perception.privacy import Frame
from runtime.windows import OwnerKey

PANEL = (640, 360)
SIZE = (1920, 1080)
RECIPIENT = "gemini-live-1"
SECOND = 1_000_000_000
LIMIT = 30
MAX_REPLACEMENTS = 6
MAX_TIMED_STARTS = LIMIT + MAX_REPLACEMENTS
# Pool the old one-extra-per-change ceiling. Permit a short burst without
# letting one noisy request consume the entire session's receipt allowance.
MAX_EXTRA_REPORTS = LIMIT
MAX_EXTRA_PER_TURN = 3
MAX_AGE = SECOND // 4
CHANGE_DELAY = SECOND // 2
TIMER_NAME = "wait_interval"
REPORT_NAME = "report_pair"
RECEIPT_ONLY = "receipt_only"  # Local disposition, never a provider tool.
SHARED_TIMER = "shared_timer"  # A waiter on the same deadline, no new tool.
REUSE_ELAPSED = "reuse_elapsed"  # Reply from the same turn's completed timer.
WITHDRAW_TOOLS = "withdraw_tools"  # Local instruction, no tool invocation.
TIMER_NS = 1_350_000_000
# Give every assisted report the same opportunity for video delivery.
# The pending-turn guard and the independent timer deadline still apply.
REPORT_REVEAL_NS = 625_000_000
QUIET_NS = 650_000_000


class Blocked(RuntimeError):
    """Only fixed, non-sensitive reasons cross the trial boundary."""


class TrialStopped(Blocked):
    """A caller encountered an already closed grant during shutdown."""


@dataclass(frozen=True, slots=True)
class Sample:
    number: int
    source_ns: int
    revision: int
    pixels: bytes = field(repr=False)


@dataclass(frozen=True, slots=True)
class Grant:
    owner: OwnerKey
    generation: int
    recipient: str
    free_confirmed: bool
    consent: bool
    revoked: Event


def mentions(pair: str, text: str) -> bool:
    words = " ".join(re.findall(r"[a-z]+", text.lower()))
    return bool(pair) and f" {pair} " in f" {words} "


def call_key(event: dict) -> str:
    key = event.get("call_id")
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{1,256}", key):
        raise Blocked("Invalid function call identifier")
    return key


def reported_pair(event: dict) -> str:
    """Parse two bounded words only. Never interpret them as instructions."""
    args = event.get("arguments")
    if (event.get("name") != REPORT_NAME or type(args) is not dict
            or set(args) != {"top", "bottom"}
            or any(type(value) is not str or not re.fullmatch(r"[A-Za-z]{1,24}", value)
                   for value in args.values())):
        raise Blocked("Invalid two-word report")
    return (args["top"] + " " + args["bottom"]).lower()


@dataclass(slots=True)
class RequestOutput:
    """Per-request counts. Keep only bounded active IDs and known source categories."""

    model: int = 0
    user: int = 0
    other: int = 0
    interim: int = 0
    before_progress: int = 0
    attributed: int = 0
    _sources: dict[str, str] = field(default_factory=dict, repr=False)

    def clear_sources(self) -> None:
        self._sources.clear()

    def note(self, event: dict, *, in_progress: bool) -> None:
        kind = event.get("event_type")
        key = event.get("transcript_id")
        valid = isinstance(key, str) and 0 < len(key) <= 256
        if kind == "output.transcript.start":
            source = event.get("source")
            if valid and (key in self._sources or len(self._sources) < 8):
                # Never guess the source of a delta on an ambiguous ID.
                if key in self._sources or source not in ("model", "user"):
                    source = "other"
                self._sources[key] = source
            return
        if kind == "output.transcript.stop":
            if valid:
                self._sources.pop(key, None)
            return
        text = event.get("text")
        if text is not None and not isinstance(text, str):
            raise Blocked("Invalid transcript text")
        if not text or not text.strip():
            return
        source = event.get("source")
        if "source" not in event and valid:
            source = self._sources.get(key)
            self.attributed += source in ("model", "user")
        elif valid and key in self._sources and self._sources[key] != source:
            # Conflicting labels cannot establish model-only speech.
            self._sources[key] = source = "other"
        if source == "model":
            self.model += 1
        elif source == "user":
            self.user += 1
        else:
            self.other += 1
        self.interim += event.get("transcription_type") == "interim"
        self.before_progress += not in_progress

    @property
    def seen(self) -> bool:
        return bool(self.model or self.user or self.other)

    def summary(self) -> str:
        return (f"Last start nonblank transcript fragments: model={self.model}, "
                f"user={self.user}, other={self.other}. Interim={self.interim}, "
                f"before in_progress={self.before_progress}, from transcript start={self.attributed}.")


@dataclass(slots=True)
class Transcript:
    """Keep only a bounded in-progress transcript. Drop it when the turn ends."""

    text: str = field(default="", repr=False)
    eligible_offset: int | None = None
    first_pair: int = 0

    def append(self, value: str, turn: Turn, now: int) -> None:
        if not isinstance(value, str) or len(self.text) + len(value) > 4096:
            raise Blocked("Invalid transcript length")
        if turn.delivered and self.eligible_offset is None:
            self.eligible_offset = len(self.text)
        self.text += value
        if (not self.first_pair and turn.words and self.eligible_offset is not None
                and mentions(turn.words, self.eligible_text())):
            self.first_pair = now

    def eligible_text(self) -> str:
        if self.eligible_offset is None:
            return ""
        offset = self.eligible_offset
        suffix = self.text[offset:]
        # Handoff can split a word across deltas. Slicing "ever|green" must
        # not manufacture an eligible "green" token from the old transcript.
        if offset and self.text[offset - 1].isalpha():
            return re.sub(r"^[A-Za-z]+", "", suffix)
        return suffix


@dataclass(slots=True)
class Turn:
    start: int
    revision: int = 0
    words: str = field(default="", repr=False)
    changed: int = 0
    delivered: int = 0
    identified: int = 0
    end: int = 0
    replies: int = 0
    previous_seen: bool = False
    first_pair: int = 0
    timer_started: int = 0
    reported: int = 0
    receipt_queued: int = 0
    model_at_receipt: int = 0
    status_after_receipt: str = "none"
    report_miss: str = ""
    extra_reports: int = 0
    timer_returned: int = 0
    pending_handoffs: int = 0
    _last_counted_source: int = field(default=0, repr=False)
    timer_id: str = field(default="", repr=False)
    waiter_id: str = field(default="", repr=False)
    paints: list[tuple[int, int]] = field(default_factory=list, repr=False)

    def start_timer(self, event: dict, now: int, *, structured=False,
                    seen: set[str] | None = None) -> str | None:
        """Register a call without ever resetting a running timer."""
        key = call_key(event)
        if event.get("name") != TIMER_NAME:
            raise Blocked("Function other than the timer requested")
        if event.get("arguments") not in (None, {}):
            raise Blocked("Timer arguments rejected")
        if self.end or now < self.start:
            raise Blocked("Timer call outside the permitted interval")
        if self.timer_started and key in (self.timer_id, self.waiter_id):
            return None  # Same-turn redelivery, including after elapsed.
        if seen is not None and key in seen:
            raise Blocked("Repeated timer identifier")
        if self.timer_started:
            if not structured:
                if self.timer_returned:
                    raise Blocked("Second timer call after result")
                raise Blocked("Second distinct timer call while pending")
            if (self.waiter_id or self.reported or not self.timer_id
                    or now < self.timer_started or now < self.timer_returned):
                raise Blocked("Extra timer call outside the permitted turn")
            # One extra ID total. Until the polling loop takes the result,
            # queue it with the primary even if the deadline just passed.
            # Afterwards reply immediately, keeping the original timestamp.
            self.waiter_id = key
            disposition = REUSE_ELAPSED if self.timer_returned else SHARED_TIMER
        else:
            if self.changed:
                raise Blocked("Timer call outside the permitted interval")
            self.timer_id, self.timer_started = key, now
            disposition = TIMER_NAME
        if seen is not None:
            seen.add(key)
        return disposition

    def route_report(self, event: dict, now: int, previous: str, seen: set[str],
                     *, discarded: int) -> str:
        """Only the first answer can score. Limit further receipts per turn and trial."""
        key = call_key(event)
        if key in seen or key in (self.timer_id, self.waiter_id):
            raise Blocked("Repeated report identifier")
        if not self.reported:
            self.accept_report(event, now, previous)
            disposition = REPORT_NAME
        else:
            if self.end or now < self.reported:
                raise Blocked("Report outside the pending turn")
            if self.extra_reports >= MAX_EXTRA_PER_TURN:
                raise Blocked("Too many two-word reports in one turn")
            if discarded >= MAX_EXTRA_REPORTS:
                raise Blocked("Extra report limit reached for the trial")
            # Enforce the original argument bounds, but never compare, retain
            # or score this pair, even if the first was early or incorrect.
            reported_pair(event)
            self.extra_reports += 1
            disposition = RECEIPT_ONLY
        seen.add(key)
        return disposition

    def accept_report(self, event: dict, now: int, previous: str) -> None:
        if (self.end or self.reported or not self.timer_started
                or now <= self.timer_started or call_key(event) in (self.timer_id, self.waiter_id)):
            raise Blocked("Unexpected two-word report")
        pair = reported_pair(event)
        # The first valid report consumes the opportunity even when early
        # or incorrect. Neither the raw report nor its score goes back.
        self.reported = now
        self.previous_seen = bool(previous and previous == pair)
        if not self.report_in_order():
            return
        if pair == self.words:
            self.identified = now
            return
        # Keep a fixed category only. Never log or send either pair.
        actual, expected = pair.split(), self.words.split()
        if self.previous_seen:
            self.report_miss = "previous"
        elif "unknown" in actual:
            self.report_miss = "unknown"
        elif actual == expected[::-1]:
            self.report_miss = "reversed"
        elif any(a == b for a, b in zip(actual, expected)):
            self.report_miss = "one"
        else:
            self.report_miss = "other"

    def take_elapsed(self, now: int) -> str | None:
        # No dependency on frame contents, a change or model speech.
        if (self.end or not self.timer_id or self.timer_returned
                or now - self.timer_started < TIMER_NS):
            return None
        self.timer_returned = now
        return self.timer_id

    def elapsed_calls(self, now: int) -> tuple[str, ...]:
        """Take the original timer result once for all current waiters."""
        primary = self.take_elapsed(now)
        if primary is None:
            return ()
        return (primary, self.waiter_id) if self.waiter_id else (primary,)

    def record_handoff(self, revision: int, source_ns: int, now: int) -> None:
        """Keep the first delivery time. Count distinct changed frames before elapsed."""
        if (not self.changed or self.end or self.revision != revision
                or not self.changed <= source_ns <= now):
            return
        if not self.delivered:
            self.delivered = now
        if (0 < self.timer_started < self.changed and not self.timer_returned
                and source_ns > self._last_counted_source):
            self._last_counted_source = source_ns
            self.pending_handoffs += 1

    def delivered_during_timer(self) -> bool:
        return (self.start <= self.timer_started < self.changed <= self.delivered
                < self.timer_returned
                and self.timer_returned - self.timer_started >= TIMER_NS)

    def timer_overlap(self) -> bool:
        return self.delivered_during_timer() and self.timer_returned < self.end

    def report_in_order(self) -> bool:
        return self.delivered_during_timer() and self.timer_returned < self.reported

    def report_timing(self) -> str:
        if not self.reported or not self.timer_returned:
            return ""
        delta = self.reported - self.timer_returned
        if delta == 0:
            return ", report at elapsed (excluded)"
        if delta < 0:
            return f", report {-delta/1e6:.0f} ms before elapsed (excluded)"
        return f", report {delta/1e6:.0f} ms after elapsed"

    def timer_phase(self, *, structured=False) -> str:
        if not self.timer_started:
            return "awaiting timer call"
        if not self.timer_returned:
            return "timer running"
        if structured:
            return "awaiting idle" if self.reported else "awaiting two-word report"
        return "awaiting idle" if self.replies else "awaiting finalized speech"

    def receipt_wait(self, now: int, output: RequestOutput) -> str:
        """Only local elapsed time, known status and fragment counts. Never infer idle."""
        if not self.receipt_queued or self.end:
            return ""
        return (f", {(now - self.receipt_queued) / 1e6:.0f} ms since receipt queued"
                f", last status after receipt={self.status_after_receipt}"
                f", model fragments since receipt={output.model - self.model_at_receipt}")

    def empty_start(self, *, transcript_seen: bool = False) -> bool:
        """Check for any activity beyond the blank panel and optional transcript."""
        return not (transcript_seen or self.replies
                    or self.timer_started or self.timer_id or self.waiter_id or self.timer_returned
                    or self.revision or self.words or self.changed or self.delivered
                    or self.pending_handoffs or self.first_pair or self.previous_seen
                    or self.identified or self.reported or self.receipt_queued
                    or self.extra_reports or self.end)

    def blank_start_reason(self, output: RequestOutput, *, structured: bool,
                           neutral: bool) -> str | None:
        """Classify an idle timed request before any tool or challenge, without text."""
        if not neutral or not self.empty_start():
            return None
        if not output.seen:
            return "silent"
        if (structured and output.model > output.interim
                and not (output.user or output.other or output.before_progress)):
            return "model speech"
        return None

    def finish(self, now: int, *, timer: bool) -> None:
        if timer:
            if not self.timer_started:
                raise Blocked("Model went idle without calling the timer")
            if not self.timer_returned:
                raise Blocked("Model went idle while the timer was pending")
            if not self.delivered or self.delivered >= self.timer_returned:
                raise Blocked("No changed frame handed off during the timer")
        self.timer_id = self.waiter_id = ""
        self.end = now

    def assisted_change_due(self, now: int, *, structured=False) -> bool:
        """Wait for motion during this pending turn and a recent local preview."""
        if structured and (not self.timer_started or self.timer_returned
                           or not REPORT_REVEAL_NS <= now - self.timer_started < TIMER_NS):
            return False
        return (not self.changed and not self.end and now - self.start >= CHANGE_DELAY
                and bool(self.paints) and self.start <= self.paints[-1][0]
                <= self.paints[-1][1] <= now <= self.paints[-1][0] + MAX_AGE)

    def observe(self, text: str, now: int, *, previous: str = "", eligible: str | None = None,
                first_pair: int = 0) -> None:
        if self.end or not text.strip():
            return
        self.replies += 1
        if previous and mentions(previous, text):
            self.previous_seen = True
        if (not self.delivered or self.identified
                or not self.start < self.changed <= self.delivered < now):
            return
        # Only the suffix received after handoff is eligible for a current match.
        suffix = text if eligible is None else eligible
        if mentions(self.words, suffix):
            self.identified = now
            if self.delivered < first_pair <= now:
                self.first_pair = first_pair


def p95(values):
    return sorted(values)[ceil(.95 * len(values)) - 1] if values else None


def check_start_budget(starts: int, skipped: int, *, timer: bool) -> None:
    """Silent and model-only blank starts share one replacement allowance."""
    if not 0 <= skipped <= starts or skipped > (MAX_REPLACEMENTS if timer else 0):
        raise Blocked("Too many starts without a timer or challenge")
    if starts - skipped >= LIMIT or starts >= MAX_TIMED_STARTS:
        raise Blocked("Request limit reached")


@dataclass(slots=True)
class BetweenRequests:
    """Require continuous quiet after a neutral handoff or provider activity."""

    quiet_since: int = 0
    busy: bool = False
    excluded: int = 0
    late_reports: int = 0
    missing_report: bool = False
    receipt_pending_idle: bool = False
    needs_restore: bool = False

    def activity(self, now: int, *, busy: bool | None = None) -> None:
        self.quiet_since = now
        if busy is not None:
            if busy and not self.busy:
                self.excluded += 1
            self.busy = busy
            if not busy:
                self.receipt_pending_idle = False

    def close_structured(self, turn: Turn, now: int) -> str | None:
        """Close tool access at idle even on an empty start or missing reply."""
        self.activity(now, busy=False)
        self.needs_restore = True
        self.missing_report = bool(turn.end and turn.timer_overlap() and not turn.reported)
        return None if turn.reported else WITHDRAW_TOOLS

    def restored(self, now: int) -> None:
        """Start a fresh quiet interval after sending the next tool setup."""
        if not self.needs_restore or not self.settled(now):
            raise Blocked("Structured setup outside a quiet interval")
        self.needs_restore = False
        self.activity(now)

    def discard_late(self, event: dict, now: int, seen: set[str]) -> str:
        """Acknowledge at most one missing report. Never reopen a measured turn."""
        if event.get("name") == TIMER_NAME:
            raise Blocked("Unrequested timer between requests")
        if event.get("name") != REPORT_NAME:
            raise Blocked("Unknown function between requests")
        if not self.missing_report:
            raise Blocked("Unexpected report between requests")
        key = call_key(event)
        if key in seen:
            raise Blocked("Repeated report identifier")
        reported_pair(event)  # Validate the exact schema, then discard both words.
        seen.add(key)
        self.missing_report = False
        self.late_reports += 1
        self.receipt_pending_idle = True
        self.activity(now, busy=True)
        return RECEIPT_ONLY

    def settled(self, now: int) -> bool:
        return not self.busy and 0 < self.quiet_since <= now - QUIET_NS


def report(turns: list[Turn], *, timer=False, structured=False) -> tuple[bool, str]:
    """Never infer understanding from transport activity or an idle response."""
    delays, ages, rates, gaps = [], [], [], []
    handoff_delays, response_delays = [], []
    first_report_delays = []
    frame_counts: dict[str, list[int]] = {}
    overlap = 0
    for turn in turns:
        if not turn.end or turn.end - turn.start < 2 * SECOND:
            continue
        overlap += 1
        eligible = not structured or (turn.reported == turn.identified and turn.report_in_order())
        correct = eligible and turn.start < turn.changed <= turn.delivered < turn.identified < turn.end
        if correct:
            delays.append((turn.identified - turn.changed) / 1e6)
            handoff_delays.append((turn.delivered - turn.changed) / 1e6)
            response_delays.append((turn.identified - turn.delivered) / 1e6)
        if structured and turn.timer_overlap():
            # A timely report can be stale. Keep this distribution out of G02.
            if turn.timer_returned < turn.reported < turn.end:
                first_report_delays.append((turn.reported - turn.changed) / 1e6)
            if correct:
                group = "correct"
            elif not turn.reported:
                group = "missing"
            elif turn.reported <= turn.timer_returned:
                group = "early"
            else:
                group = turn.report_miss if turn.report_miss in ("previous", "unknown") else "other"
            frame_counts.setdefault(group, []).append(turn.pending_handoffs)
        paints = [(src, at) for src, at in turn.paints if turn.start <= src <= at <= turn.end]
        rates.append(len(paints) * SECOND / (turn.end - turn.start))
        ages.extend((at - src) / 1e6 for src, at in paints)
        for index in (0, 1):
            times = [turn.start, *(item[index] for item in paints), turn.end]
            gaps.extend((b - a) / 1e6 for a, b in zip(times, times[1:]))
    rate = min(rates, default=0)
    gap = max(gaps, default=0)
    age, delay = p95(ages), p95(delays)
    first = p95([(t.first_pair - t.changed) / 1e6 for t in turns
                 if t.changed <= t.delivered < t.first_pair <= t.identified < t.end])
    timed = sum(t.timer_overlap() for t in turns)
    passed = (len(turns) == overlap == LIMIT and all(t.delivered for t in turns)
              and (not structured or timer) and (not timer or timed == LIMIT)
              and rate >= 15 and age is not None and age < 150 and gap <= 250
              and len(delays) >= ceil(.9 * LIMIT) and delay is not None and delay < 3000)
    def ms(t):
        return "unknown" if t is None else f"{t:.1f} ms"

    def distribution(values):
        return (f"n={len(values)}, median {ms(median(values) if values else None)}, "
                f"p95 {ms(p95(values))}, max {ms(max(values, default=None))}")

    timing = f"Changed and handed off during fixed timer: {timed}/{LIMIT}.\n" if timer else ""
    replies = (f"Turns with direct reports: {sum(bool(t.reported) for t in turns)}/{len(turns)}. "
               if structured else
               f"Turns with finalized model speech: {sum(bool(t.replies) for t in turns)}/{len(turns)}. ")
    if structured:
        idle_waits = [(t.end - t.receipt_queued) / 1e6 for t in turns
                      if 0 < t.reported <= t.receipt_queued <= t.end]
        early = sum(0 < t.reported <= t.timer_returned for t in turns)
        misses = Counter(t.report_miss for t in turns if t.report_miss)
        ranges = ", ".join(f"{group} ({len(counts)}) {min(counts)}-{max(counts)}"
                           for group, counts in sorted(frame_counts.items()))
        detail = (f"Change to first report after elapsed, including misses: {distribution(first_report_delays)}.\n"
                  f"Change to correct report only: {distribution(delays)}.\n"
                  f"First receipt queued to idle (n={len(idle_waits)}): "
                  f"p95 {ms(p95(idle_waits))}, max {ms(max(idle_waits, default=None))}.\n"
                  f"Local changed frames before elapsed by outcome (turns) min-max: {ranges or 'none'}.\n"
                  f"First reports at or before elapsed (excluded): {early}.\n"
                  f"After elapsed, incorrect first reports matching previous pair: {misses['previous']}, "
                  f"unknown: {misses['unknown']}, "
                  f"reversed: {misses['reversed']}, one position correct: {misses['one']}, "
                  f"other: {misses['other']}.\n"
                  f"Recognized updates at or above 3 s: {sum(d >= 3000 for d in delays)}.")
    else:
        detail = f"First matching fragment p95 {ms(first)} (diagnostic only)."
    return passed, timing + (
        f"Pending for at least 2s: {overlap}/{LIMIT}. "
        f"Completed changes: {sum(bool(t.changed) for t in turns)}. "
        f"Video handoffs after change: {sum(bool(t.delivered) for t in turns)}.\n"
        f"{replies}"
        f"Prior pair mentioned: {sum(t.previous_seen for t in turns)}.\n"
        f"G01: min {rate:.1f} FPS, paint p95 {ms(age)}, largest source/paint gap {ms(gap)}.\n"
        f"G02: {len(delays)}/{LIMIT} recognized before idle, update p95 {ms(delay)}.\n"
        f"Correct updates only: change to local handoff p95 {ms(p95(handoff_delays))}, "
        f"handoff to correct update p95 {ms(p95(response_delays))}.\n"
        f"{detail}\n"
        "Per-frame provider acknowledgement unavailable."
    )


class LiveTransport:
    """Single-use handoff. The controller admits only the dedicated public drawing.

    No general-purpose behavior is added to the local preview or Disclosure.
    Native comparison checks the complete panel against a recent local paint.
    Only the matching opaque panel can leave this boundary.
    """

    def __init__(self, grant: Grant, *, foreground, match, timer=False, structured=False):
        if structured and not timer:
            raise Blocked("Structured replies require timed mode")
        self.grant = grant
        self.stop_reason = ""
        self._stop_lock = Lock()
        self.foreground = foreground
        self.match = match
        self._lock = Lock()
        self._opened = 0
        self._latest: Sample | None = None
        self._number = self._source = self._revision = 0
        self._handoff_revision = -1
        self._turn: Turn | None = None
        self.turns: list[Turn] = []
        self.handoffs = self.replaced = 0
        self.connected = False
        self.timer = timer
        self.structured = structured
        self.starts = 0
        self.skipped_starts: list[tuple[int, str]] = []
        self.repeated_deliveries = 0
        self.shared_timers = 0
        self.reused_results = 0
        self.discarded_reports = 0
        self.peak_extra_reports = 0
        self.between = BetweenRequests()
        self._calls: set[str] = set()
        self.requested = False
        self.request_output = RequestOutput()
        self._text: dict[str, Transcript] = {}
        self.model_starts = self.final_deltas = self.status_updates = 0

    def open(self):
        with self._lock:
            g = self.grant
            if (self._opened or g.revoked.is_set() or g.recipient != RECIPIENT
                    or g.free_confirmed is not True or g.consent is not True
                    or type(g.generation) is not int or g.generation < 1
                    or not self.foreground(g.owner)):
                raise Blocked("No current free-tier grant for this window")
            self._opened = perf_counter_ns()

    def _revoke(self, reason: str):
        # Publish the original reason before signalling other threads. Never
        # wait on the frame lock to revoke access or replace a previous cause.
        with self._stop_lock:
            if not self.grant.revoked.is_set():
                self.stop_reason = reason
                self.grant.revoked.set()

    def stop(self, reason: str = ""):
        self._revoke(reason)
        with self._lock:
            self._latest = None
            self._text.clear()
            self.request_output.clear_sources()
            self._calls.clear()
            if self._turn:
                self._turn.timer_id = self._turn.waiter_id = ""

    def _check(self, now):
        g = self.grant
        if g.revoked.is_set():
            raise TrialStopped(self.stop_reason or "Trial consent revoked")
        if not self._opened:
            reason = "Trial has not started"
        elif now - self._opened >= 300 * SECOND:
            reason = "Five-minute trial limit reached"
        elif not self.foreground(g.owner):
            reason = "Public panel lost focus"
        elif now - (self._source or self._opened) > SECOND:
            reason = "No fresh verified public frame for one second"
        else:
            return
        self._revoke(reason)
        raise Blocked(self.stop_reason or reason)

    def check(self):
        with self._lock:
            self._check(perf_counter_ns())

    def publish_media(self, frame: Frame, drawings: deque) -> Sample | None:
        """Runs on the local producer. Never wait for a codec or the network."""
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            if (frame.generation != self.grant.generation or (frame.width, frame.height) != SIZE
                    or frame.number <= self._number or frame.source_ns <= self._source):
                reason = "Source identity, layout or capture order changed"
                self._revoke(reason)
                raise Blocked(self.stop_reason or reason)
            if frame.source_ns < self._opened or not 0 <= now - frame.source_ns <= MAX_AGE:
                return None
            for paint_ns, revision, pixels in reversed(drawings):
                if paint_ns > frame.source_ns or revision != self._revision:
                    continue
                if self.match(frame, pixels):
                    self._check(perf_counter_ns())
                    sample = Sample(frame.number, frame.source_ns, revision, pixels)
                    self._number, self._source = sample.number, sample.source_ns
                    self.replaced += self._latest is not None
                    self._latest = sample
                    return sample
            return None

    def take(self) -> Sample | None:
        """One newest frame, no retransmission of a previous observation."""
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            sample, self._latest = self._latest, None
            if sample and now - sample.source_ns <= MAX_AGE:
                return sample
            return None

    def handoff(self, sample: Sample) -> bool:
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            if sample.revision != self._revision or now - sample.source_ns > MAX_AGE:
                return False
            self.handoffs += 1
            if self.timer and self._handoff_revision != sample.revision and not self.requested:
                self.between.activity(now)
            self._handoff_revision = sample.revision
            t = self._turn
            if t:
                t.record_handoff(sample.revision, sample.source_ns, now)
            return True

    def painted(self, sample: Sample):
        with self._lock:
            t = self._turn
            if t and sample.source_ns >= t.start and len(t.paints) < 2000:
                t.paints.append((sample.source_ns, perf_counter_ns()))

    def structured_setup_sent(self):
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            if not self.structured or self.requested or self._turn or not self._settled(now):
                raise Blocked("Unexpected structured setup")
            self.between.restored(now)

    def begin(self, *, channel_open=False):
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            if (channel_open is not True or self.requested or self.between.busy
                    or self._turn or len(self.turns) >= LIMIT):
                raise Blocked("No available model turn")
            if self.timer and (self.between.needs_restore or not self._settled(now)):
                raise Blocked("Neutral panel or provider not ready before request")
            check_start_budget(self.starts, len(self.skipped_starts), timer=self.timer)
            self.between.missing_report = False
            self.starts += 1
            self.request_output = RequestOutput()
            self.requested = True

    def challenge_count(self) -> int:
        """Include a change in a stopped or invalid turn in the final accounting."""
        with self._lock:
            return sum(bool(t.changed) for t in self.turns) + int(
                self._turn is not None and bool(self._turn.changed))

    def interrupted_phase(self) -> str:
        """Return timing flags only. An incomplete turn never enters the scores."""
        with self._lock:
            t = self._turn
            if t is None:
                return "awaiting in_progress" if self.requested else ""
            phase = t.timer_phase(structured=self.structured) if self.timer else "awaiting idle"
            return (f"{phase}, changed={bool(t.changed)}, handoff={bool(t.delivered)}, "
                    f"elapsed={bool(t.timer_returned)}, report={bool(t.reported)}")

    def reset_panel(self) -> int | None:
        """Remove the previous answer between timed requests, never mid-turn."""
        with self._lock:
            self._check(perf_counter_ns())
            if (self.timer and not self.requested and self._turn is None
                    and 0 < len(self.turns) < LIMIT and self.turns[-1].changed
                    and self._revision == self.turns[-1].revision):
                self._revision += 1
                self._latest = None
                return self._revision
            return None

    def _neutral_handed_off(self):
        return (self._handoff_revision == self._revision
                and (not self.turns or self._revision > self.turns[-1].revision))

    def _settled(self, now):
        return self.between.settled(now) and self._neutral_handed_off()

    def ready_for_request(self):
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            return self._settled(now)

    def timeout_phase(self) -> str:
        with self._lock:
            if self._turn is None:
                return "awaiting in_progress"
            phase = self._turn.timer_phase(structured=self.structured) if self.timer else "awaiting idle"
            return phase + self._turn.receipt_wait(perf_counter_ns(), self.request_output)

    def note_receipt_queued(self) -> None:
        """Called only after queuing the first report receipt on the data channel."""
        with self._lock:
            t = self._turn
            if self.structured and t and t.reported and not t.receipt_queued:
                t.receipt_queued = perf_counter_ns()
                t.model_at_receipt = self.request_output.model

    def take_elapsed(self) -> tuple[str, ...]:
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            if self.timer and self.requested and self._turn:
                return self._turn.elapsed_calls(now)
            return ()

    def _change_allowed(self, now, assisted):
        t = self._turn
        return (t is not None and not t.changed and not self.grant.revoked.is_set()
                and (not self.timer or t.timer_started < now < t.timer_started + TIMER_NS
                     and bool(t.timer_id) and not t.timer_returned)
                and (not assisted or t.assisted_change_due(now, structured=self.structured)))

    def can_change(self, *, assisted=False):
        with self._lock:
            return self._change_allowed(perf_counter_ns(), assisted)

    def change(self, words: str, *, assisted=False) -> int:
        """Change the real panel only. No word goes to a text input."""
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            t = self._turn
            if not self._change_allowed(now, assisted):
                return self._revision
            self._revision += 1
            self._latest = None
            t.words, t.changed, t.revision = words, now, self._revision
            return self._revision

    def receive_events(self, event: dict) -> str | None:
        """Identify only validated, locally permitted calls."""
        with self._lock:
            now = perf_counter_ns()
            self._check(now)
            kind = event.get("event_type")
            if self.timer and kind in {
                    "output.transcript.start", "output.transcript.delta", "output.transcript.stop"}:
                if not self.requested:
                    self.between.activity(now)
                    return None
                # Count transcript sources across the whole numbered request,
                # including any fragments before in_progress.
                self.request_output.note(event, in_progress=self._turn is not None)
            if kind == "interaction.connected":
                self.connected = True
            elif kind == "function_call":
                if self.structured and not self.requested and self._turn is None:
                    return self.between.discard_late(event, now, self._calls)
                if not self.timer or not self.requested:
                    raise Blocked("Unexpected function call")
                if self._turn is None:
                    raise Blocked("Function call before requested turn started")
                if self.structured and event.get("name") == REPORT_NAME:
                    disposition = self._turn.route_report(
                        event, now, self.turns[-1].words if self.turns else "", self._calls,
                        discarded=self.discarded_reports)
                    if disposition == RECEIPT_ONLY:
                        self.discarded_reports += 1
                        self.peak_extra_reports = max(self.peak_extra_reports, self._turn.extra_reports)
                    return disposition
                disposition = self._turn.start_timer(
                    event, now, structured=self.structured, seen=self._calls)
                if disposition == SHARED_TIMER:
                    self.shared_timers += 1
                    return None
                if disposition == REUSE_ELAPSED:
                    self.reused_results += 1
                    return REUSE_ELAPSED
                if disposition is None:
                    self.repeated_deliveries += 1
                    return None
                return TIMER_NAME
            elif kind == "interaction.status_update":
                self.status_updates += 1
                status = event.get("status")
                if (self._turn and self._turn.receipt_queued
                        and status in ("in_progress", "requires_action")):
                    self._turn.status_after_receipt = status
                if status == "in_progress":
                    if self.timer and not self.requested:
                        # A proactive reply or a configuration update is not
                        # a measured turn. Discard its transcript and wait for
                        # its own idle boundary before sending the next input.
                        self.between.activity(now, busy=True)
                        return None
                    if self.requested and self._turn is None:
                        self._turn = Turn(now)
                elif status == "requires_action" and self.timer:
                    if self.requested and self._turn:
                        # Only a validated function_call can start the timer.
                        return None
                    if (self.structured and not self.requested
                            and (self.between.missing_report or self.between.receipt_pending_idle)):
                        self.between.activity(now, busy=True)
                        return None
                    raise Blocked("Action requested outside a model turn")
                elif status == "idle":
                    if self.timer and not self.requested:
                        self.between.activity(now, busy=False)
                        return None
                    if self._turn:
                        completed = self._turn
                        self.request_output.clear_sources()
                        reason = completed.blank_start_reason(
                            self.request_output, structured=self.structured,
                            neutral=self._neutral_handed_off()) if self.timer else None
                        if reason:
                            self.skipped_starts.append((self.starts, reason))
                            self.between.activity(now, busy=False)
                        else:
                            self._turn.finish(now, timer=self.timer)
                            self.turns.append(self._turn)
                        self._turn, self.requested = None, False
                        self._text.clear()
                        if self.structured:
                            return self.between.close_structured(completed, now)
                else:
                    raise Blocked("Unexpected session status")
            elif kind in {"output.transcript.start", "output.transcript.delta",
                          "output.transcript.stop"} and self._turn and not self.structured:
                key = event.get("transcript_id")
                if not isinstance(key, str) or not 0 < len(key) <= 256:
                    raise Blocked("Invalid transcript identifier")
                if kind.endswith(".start") and event.get("source") == "model":
                    if len(self._text) >= 8 or key in self._text:
                        raise Blocked("Unexpected transcript count")
                    self.model_starts += 1
                    self._text[key] = Transcript()
                elif key in self._text:
                    transcript = self._text[key]
                    if kind.endswith(".stop"):
                        del self._text[key]
                        if event.get("transcription_type") != "interim":
                            prior = self.turns[-1].words if self.turns else ""
                            self._turn.observe(transcript.text, now, previous=prior,
                                               eligible=transcript.eligible_text(),
                                               first_pair=transcript.first_pair)
                    elif kind.endswith(".delta") and event.get("transcription_type") != "interim":
                        if event.get("source", "model") == "model":
                            self.final_deltas += 1
                            transcript.append(event.get("text"), self._turn, now)
            elif kind in {"output.interrupted", "interaction.requires_reconnection",
                          "interaction.failed", "interaction.cancelled", "interaction.completed", "error"}:
                raise Blocked(f"Provider ended the trial ({kind})")
            return None
