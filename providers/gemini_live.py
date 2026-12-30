"""Isolated Gemini Live 1 trial. Importing this module starts no connection."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from fractions import Fraction
import json
import re
from time import perf_counter_ns

from providers.live_transport import (
    Blocked, LIMIT, LiveTransport, MAX_TIMED_STARTS, PANEL, RECIPIENT,
    RECEIPT_ONLY, REPORT_NAME, REUSE_ELAPSED, TIMER_NAME, WITHDRAW_TOOLS, call_key,
    check_start_budget,
)

_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/interactions"
_ROUTE = "gemini-rtc"
_STARTUP_SECONDS = 14
_TASK = (
    "Watch the video. Count slowly from one to three, one number per second. "
    "Check the live video again between numbers. Read the latest two words together "
    "from top to bottom as soon as they change. Never guess or repeat the old pair."
)
_TIMED_TASK = "Call wait_interval once now. After elapsed, read only the two current words."
_REPORT_TASK = "Call wait_interval now. No speech."
_OBSERVE = "Observe only the public video panel. Respond in English."
_SILENT = "Public video panel only. Use function calls only. Never speak."
_REPORT_AFTER_WAIT = (
    " Watch for two white words on a dark panel. Only after the elapsed result, "
    "immediately call report_pair once with the current top and bottom words. "
    "Use unknown for unreadable words. Never reuse an earlier pair. "
    "Even if elapsed repeats, submit just one report for the whole round."
)
_READ_ONLY = (
    _OBSERVE + " No more tools. Watch during the wait. After elapsed, say just "
    "the latest two words quickly, top to bottom. Never reuse an earlier pair."
)


def key_hint(value: str) -> str:
    """Local paste guidance only. Never echo a credential or infer access."""
    key = value.strip()
    if not key:
        return "Paste the test key with Ctrl+V. You should see dots."
    if not key.isascii() or not key.isprintable() or " " in key or "..." in key:
        return "Use Copy API key in AI Studio. Paste just the full key."
    if not 20 <= len(key) <= 4096:
        return "Use Copy API key to get the full key from AI Studio."
    return ""


def turn_input(*, timer=False, start_number=1, structured=False) -> str:
    # No title, user text, UIA result, challenge, local timestamps or hints.
    if type(start_number) is not int or not 1 <= start_number <= (MAX_TIMED_STARTS if timer else LIMIT):
        raise Blocked("Invalid trial start number")
    if structured and not timer:
        raise Blocked("Structured replies require timed mode")
    task = _REPORT_TASK if structured else _TIMED_TASK
    prompt = f"Round {start_number}. {task}" if timer else _TASK
    return json.dumps({"event_type": "input", "content": [{"type": "text", "text": prompt}]})


def session_config(*, timer=False, structured=False) -> dict:
    if structured and not timer:
        raise Blocked("Structured replies require timed mode")
    config = {"model": RECIPIENT, "store": False,
              "system_instruction": _OBSERVE,
              "generation_config": {"thinking_level": "minimal" if timer else "low",
                                    "speech_config": [{"voice": "Fola", "language": "en-US"}]}}
    if timer:
        # With proactive video off, 27 consecutive structured answers matched
        # the preceding panel. Both timed modes need updates during the wait.
        config["generation_config"]["proactivity_config"] = {"proactive_video": True}
        config["system_instruction"] = (
            _SILENT + " Video and setup updates never start a round. Only a new "
            "numbered user request authorizes one wait_interval call, even on "
            "a blank panel." + _REPORT_AFTER_WAIT
            + " The 'received' result ends the round."
        ) if structured else (
            _OBSERVE + " Every numbered round begins with exactly one immediate silent "
            "wait_interval call, even when the panel is blank. Watch the live "
            "video during the wait. After elapsed say the latest pair once, "
            "quickly, top to bottom. No introduction, commentary or repeats. "
            "Never guess or reuse older words. Stay silent between rounds."
        )
        config["tools"] = [{
            "type": "function", "name": TIMER_NAME,
            "description": "Start each numbered round once. Returns elapsed. No access to video.",
            "parameters": {"type": "object", "properties": {}},
        }]
    if structured:
        # Make the report schema available at planning time. Do not rely on
        # the service picking up a newly added tool within a pending turn.
        config["tools"].append({
            "type": "function", "name": REPORT_NAME,
            "description": "After elapsed, submit the two observed words once in visual order.",
            "parameters": {"type": "object", "properties": {
                "top": {"type": "string"}, "bottom": {"type": "string"}},
                "required": ["top", "bottom"]},
        })
    return config


def timer_tools(*, available: bool) -> str:
    """Withdraw or restore the single timer for spoken replies only."""
    config = session_config(timer=True)
    return json.dumps({"event_type": "interaction.update",
                       "system_instruction": config["system_instruction"] if available else _READ_ONLY,
                       "tools": config["tools"] if available else []})


def structured_tools(*, after: str) -> str:
    """Narrow the original declarations after each call, independently of its score."""
    config = session_config(timer=True, structured=True)
    if after == TIMER_NAME:
        tools = [tool for tool in config["tools"] if tool["name"] == REPORT_NAME]
        instruction = _SILENT + " Timer running." + _REPORT_AFTER_WAIT
    elif after in (REPORT_NAME, WITHDRAW_TOOLS):
        tools = []
        instruction = "End this turn now. Do not reply to the receipt. No speech or calls."
    else:
        raise Blocked("Invalid structured stage")
    return json.dumps({"event_type": "interaction.update",
                       "system_instruction": instruction, "tools": tools})


def request_messages(*, timer: bool, structured: bool, start_number: int) -> tuple[str, ...]:
    """Only restore the tools alongside an already authorized numbered input."""
    prompt = turn_input(timer=timer, structured=structured, start_number=start_number)
    if not structured or start_number == 1:
        # The first round already has the session declarations.
        return (prompt,)
    config = session_config(timer=True, structured=True)
    setup = json.dumps({"event_type": "interaction.update", "tools": config["tools"],
                        "system_instruction": config["system_instruction"]})
    return setup, prompt


def timer_result(call_id: str) -> str:
    return json.dumps({"event_type": "function_result", "name": TIMER_NAME,
                       "call_id": call_id, "is_error": False, "result": {"status": "elapsed"}})


def report_ack(call_id: str) -> str:
    return json.dumps({"event_type": "function_result", "name": REPORT_NAME,
                       "call_id": call_id, "is_error": False, "result": {"status": "received"}})


def rejection_hint(status: int, header: str | None, body: bytes | bytearray) -> str:
    """Only surface a bounded delay or known code. Never echo provider text."""
    suffix = ""
    if status == 429:
        suffix = " Check this project's Free tier limits in AI Studio. No automatic retry."
        if header and re.fullmatch(r"[0-9]{1,6}", header):
            return f" Retry-After: {int(header)} s." + suffix
    try:
        data = json.loads(body)
    except (ValueError, RecursionError):
        return suffix
    error = data.get("error") if isinstance(data, dict) else None
    details = error.get("details") if isinstance(error, dict) else None
    for item in details if isinstance(details, list) else ():
        if not isinstance(item, dict):
            continue
        if (status == 429 and item.get("@type") == "type.googleapis.com/google.rpc.RetryInfo"
                and isinstance(item.get("retryDelay"), str)):
            match = re.fullmatch(r"([0-9]{1,6})(?:\.([0-9]{1,9}))?s", item["retryDelay"])
            if match:
                seconds = int(match[1]) + bool(int(match[2] or "0"))
                return f" Provider suggested waiting {seconds} s." + suffix
        if status in (400, 401, 403) and item.get("@type") == "type.googleapis.com/google.rpc.ErrorInfo":
            for reason in ("API_KEY_INVALID", "API_KEY_EXPIRED", "API_KEY_SERVICE_BLOCKED",
                           "API_KEY_IP_ADDRESS_BLOCKED", "API_KEY_HTTP_REFERRER_BLOCKED",
                           "SERVICE_DISABLED", "CONSUMER_INVALID"):
                if item.get("reason") == reason:
                    return f" ({reason})"
    if status in (400, 401, 403) and isinstance(error, dict):
        for code in ("INVALID_ARGUMENT", "FAILED_PRECONDITION", "UNAUTHENTICATED", "PERMISSION_DENIED"):
            if error.get("status") == code:
                return f" ({code})"
    return suffix


def decode_event(payload):
    if type(payload) not in (str, bytes) or len(payload) > 65536:
        raise Blocked("Invalid event size")
    try:
        event = json.loads(payload)
    except (ValueError, RecursionError):
        raise Blocked("Malformed provider event") from None
    if type(event) is not dict or type(event.get("event_type")) is not str:
        raise Blocked("Missing event type")
    return event


def video_peer(video):
    """One bundled transport. Receive audio only, send approved video only."""
    from aiortc import RTCBundlePolicy, RTCConfiguration, RTCPeerConnection

    pc = RTCPeerConnection(RTCConfiguration(iceServers=[], bundlePolicy=RTCBundlePolicy.MAX_BUNDLE))
    pc.addTransceiver("audio", direction="recvonly")
    pc.addTransceiver(video, direction="sendonly")
    return pc, pc.createDataChannel("events", ordered=True)


def candidate_foundations(sdp: str) -> tuple[str, int]:
    """Fill only an empty ICE grouping label. Let aiortc validate the answer."""
    prefix = "a=candidate:"
    transports = {"udp", "tcp", "ssltcp"}
    lines = sdp.splitlines(keepends=True)
    groups = {}
    taken = set(re.findall(r"^a=candidate:(\S+)", sdp, re.MULTILINE))
    serial = 0
    changed = 0
    for index, line in enumerate(lines):
        if not line.startswith(prefix + " "):
            continue
        rest = line[len(prefix):]
        fields = rest.split()
        if (len(fields) >= 8 and fields[6] == "typ" and fields[1] in ("1", "2")
                and fields[2].lower() in transports):
            continue  # Leading whitespace before a complete candidate.
        if len(fields) < 7 or fields[5] != "typ":
            raise Blocked("Apply video answer: incomplete ICE fields")
        if fields[0] not in ("1", "2"):
            raise Blocked("Apply video answer: unsupported ICE component")
        if fields[1].lower() not in transports:
            raise Blocked("Apply video answer: unsupported ICE transport")
        if fields[6] not in ("host", "srflx", "relay"):
            raise Blocked("Apply video answer: unsupported ICE type")
        # Preserve the transport verbatim. A remote TCP variant cannot pair
        # with a local UDP socket. Only supply the missing grouping label.
        group = (fields[6], fields[1].lower(), fields[3])
        if group not in groups:
            serial += 1
            while f"trial{serial}" in taken:
                serial += 1
            groups[group] = f"trial{serial}"
        lines[index] = prefix + groups[group] + rest
        changed += 1
    return "".join(lines), changed


def answer_error(error: ValueError) -> str:
    """Restrict diagnostics to known names. An exception can contain private SDP."""
    message = str(error)
    for name in ("ICE username fragment or password is missing", "RTCP mux is not enabled",
                 "Media sections in answer do not match offer", "Duplicate MID in description",
                 "MID in description is too long",
                 "DTLS setup attribute must be 'active' or 'passive' for an answer"):
        if message == name:
            return name
    for attr in ("candidate attribute", "connection address", "extmap attribute",
                 "fingerprint attribute", "fmtp attribute", "max-message-size attribute",
                 "media description", "payload type", "port", "rtpmap attribute",
                 "setup attribute", "SSRC", "version"):
        if message.startswith(f"Invalid {attr}:"):
            return f"Invalid {attr}"
    # Return library line numbers only, never file paths, values or remote text.
    tb = error.__traceback__
    location = ""
    while tb:
        module = tb.tb_frame.f_globals.get("__name__")
        if module in {"aiortc.sdp", "aiortc.rtcpeerconnection", "aioice.ice"}:
            location = f" at {module} line {tb.tb_lineno}"
        tb = tb.tb_next
    return "ValueError" + location


def _signaling_http(status):
    """Use only inside the trial's single startup deadline."""
    import aiohttp

    trace = aiohttp.TraceConfig()

    async def writing_body(_session, context, _params):
        # Only the fixed stage name may leave the transport. The trace
        # parameters include the interaction URL and local offer.
        status(f"{context.trace_request_ctx}: awaiting response headers")

    trace.on_request_chunk_sent.append(writing_body)
    return aiohttp.ClientSession(
        # Bound connection setup separately. Waiting for a response consumes
        # the remaining startup time, shared by both requests and WebRTC.
        timeout=aiohttp.ClientTimeout(total=None, connect=5, ceil_threshold=6),
        trust_env=False, cookie_jar=aiohttp.DummyCookieJar(), trace_configs=[trace])


async def _negotiate(http, pc, live, vault, handle, status):
    from aiohttp import ClientError

    async def post(stage, path, body):
        live.check()
        status(f"{stage}: preparing request")
        # One direct TLS request per stage. Never place the key in a URL.
        with vault.load(_ROUTE, handle) as key:
            live.check()
            async with http.post(_ENDPOINT + path, json=body, allow_redirects=False,
                                 trace_request_ctx=stage,
                                 headers={"x-goog-api-key": key.decode("ascii")}) as response:
                status(f"{stage}: HTTP {response.status}, reading response")
                if response.status in (400, 401, 403, 429):
                    # Never retry a grant. Read at most a small error envelope,
                    # and keep the HTTP status even when its body is truncated.
                    header = response.headers.get("Retry-After")
                    payload = bytearray()
                    if response.status != 429 or not header or not re.fullmatch(r"[0-9]{1,6}", header):
                        try:
                            async for block in response.content.iter_chunked(4096):
                                if len(payload) + len(block) > 16384:
                                    break
                                payload.extend(block)
                        except (ClientError, TimeoutError, OSError):
                            payload.clear()
                    hint = rejection_hint(response.status, header, payload)
                    raise Blocked(f"{stage}: HTTP {response.status}{hint}")
                if not 200 <= response.status < 300:
                    raise Blocked(f"{stage}: HTTP {response.status}")
                raw = bytearray()
                async for block in response.content.iter_chunked(16384):
                    if len(raw) + len(block) > 262144:
                        raise Blocked("Oversized negotiation response")
                    raw.extend(block)
        live.check()
        try:
            data = json.loads(raw)
        except (ValueError, RecursionError):
            raise Blocked(f"{stage}: invalid JSON response") from None
        if type(data) is not dict:
            raise Blocked("Invalid negotiation response")
        return data

    from aiortc import RTCSessionDescription
    status("Create video offer")
    await pc.setLocalDescription(await pc.createOffer())
    info = await post("Create interaction", "", session_config(
        timer=live.timer, structured=live.structured))
    identifier = info.get("id")
    if type(identifier) is not str or not re.fullmatch(r"[a-zA-Z0-9._~-]{1,512}", identifier):
        raise Blocked("Invalid interaction identifier")
    answer = await post("Negotiate video", "/" + identifier + ":webrtc",
                        {"offer_sdp": pc.localDescription.sdp})
    if not isinstance(answer.get("answer_sdp"), str):
        raise Blocked("Missing SDP answer")
    sdp, adapted = candidate_foundations(answer["answer_sdp"])
    status(f"Apply video answer ({adapted} empty ICE foundations supplied)")
    try:
        await pc.setRemoteDescription(RTCSessionDescription(sdp, "answer"))
    except ValueError as exc:
        raise Blocked(f"Apply video answer: {answer_error(exc)}") from None


class GeminiTrial:
    """One trial. No retry, general function dispatch or audio input."""

    def __init__(self, live: LiveTransport):
        self.live = live
        self.answer_stage = ""
        self.stage = "Local only"
        self.packets = 0
        self.channels_opened = self.event_count = 0
        self.terminal = False
        self.cleanup_failure = ""
        self.finished = False

    @property
    def failure(self):
        return self.live.stop_reason or self.cleanup_failure

    def fail(self, error: Exception):
        # Network exceptions can contain headers, SDP or provider text.
        reason = (str(error) if isinstance(error, Blocked)
                  else f"{self.stage} failed ({type(error).__name__})")
        self.live.stop(reason)
        if reason != self.live.stop_reason and not self.cleanup_failure:
            self.cleanup_failure = reason

    def status(self, text):
        if text.startswith("Apply video answer"):
            self.answer_stage = text
        self.stage = text

    @asynccontextmanager
    async def _startup_deadline(self):
        started = perf_counter_ns()
        deadline = asyncio.timeout(_STARTUP_SECONDS)
        try:
            async with deadline:
                yield
        except TimeoutError as exc:
            elapsed = (perf_counter_ns() - started) / 1e9
            reason = "startup deadline" if deadline.expired() else type(exc).__name__
            raise Blocked(f"{self.stage} failed ({reason}) after {elapsed:.2f} s of startup") from None

    async def run(self, vault, handle):
        from aiortc import VideoStreamTrack
        from aiortc.mediastreams import MediaStreamError
        from aiortc.contrib.media import MediaBlackhole
        from av import VideoFrame
        from av.video.frame import PictureType

        live = self.live
        live.check()
        # Use the remote service candidates. No third-party STUN/TURN service.
        sink = MediaBlackhole()
        completed = asyncio.Event()
        origin = perf_counter_ns()

        class PanelTrack(VideoStreamTrack):
            last_revision = -1

            async def recv(self):
                try:
                    await asyncio.sleep(1 / 18)
                    while self.readyState == "live":
                        sample = live.take()
                        if sample is None:
                            await asyncio.sleep(.008)
                            continue
                        if sample.source_ns < origin:
                            continue
                        frame = VideoFrame(*PANEL, format="bgra")
                        frame.planes[0].update(sample.pixels)
                        if live.timer and sample.revision != self.last_revision:
                            # Request an independently decodable frame on each
                            # transition. This does not prove remote receipt.
                            frame = frame.reformat(format="yuv420p")
                            frame.pict_type = PictureType.I
                        frame.pts = (sample.source_ns - origin) * 90000 // 1_000_000_000
                        frame.time_base = Fraction(1, 90000)
                        if live.handoff(sample):
                            self.last_revision = sample.revision
                            return frame
                except Blocked as error:
                    live.stop(str(error))
                raise MediaStreamError

        video = PanelTrack()
        pc, events = video_peer(video)

        @pc.on("track")
        def incoming(track):
            if track.kind != "audio":
                live.stop("Unexpected incoming media track")
                return
            # Consume incoming audio without retaining it or opening a speaker.
            sink.addTrack(track)

        @pc.on("connectionstatechange")
        def state():
            if (pc.connectionState in {"closed", "failed", "disconnected"}
                    and not live.grant.revoked.is_set() and not self.finished):
                live.stop(f"WebRTC peer {pc.connectionState}")

        channels = []
        active = None
        restore_spoken_timer = False

        def message(channel, raw):
            nonlocal active, restore_spoken_timer
            if live.grant.revoked.is_set():
                return
            try:
                event = decode_event(raw)
                self.event_count += 1
                if event["event_type"] == "interaction.connected":
                    active = channel
                if event["event_type"] == "interaction.completed":
                    completed.set()
                    if self.terminal:
                        return
                if self.terminal and event["event_type"] == "function_call":
                    raise Blocked("Function call during session shutdown")
                permitted = live.receive_events(event)
                if permitted == TIMER_NAME:
                    # Withdraw immediately, allowing the full fixed interval for
                    # the configuration to propagate before returning elapsed.
                    send(structured_tools(after=TIMER_NAME) if live.structured
                         else timer_tools(available=False))
                    restore_spoken_timer = not live.structured
                elif permitted == WITHDRAW_TOOLS:
                    send(structured_tools(after=WITHDRAW_TOOLS))
                elif permitted == REUSE_ELAPSED:
                    send(timer_result(call_key(event)))
                elif permitted in (REPORT_NAME, RECEIPT_ONLY):
                    if permitted == REPORT_NAME:
                        send(structured_tools(after=REPORT_NAME))
                    send(report_ack(call_key(event)))
                    if permitted == REPORT_NAME:
                        live.note_receipt_queued()
            except Exception as error:
                self.fail(error)

        def current():
            if active is not None and active.readyState == "open":
                return active
            return next((c for c in reversed(channels) if c.readyState == "open"), None)

        @pc.on("datachannel")
        def attach(channel):
            if channel.label not in ("", "events") or len(channels) >= 2:
                live.stop("Unexpected WebRTC channel")
                return
            channels.append(channel)

            @channel.on("open")
            def opened():
                self.channels_opened += 1

            @channel.on("close")
            def closed():
                if current() is None and not self.finished and not completed.is_set():
                    live.stop("All event channels closed")

            channel.on("message", lambda raw: message(channel, raw))
            if channel.readyState == "open":
                opened()

        attach(events)

        def send(payload):
            live.check()
            channel = current()
            if channel is None:
                raise Blocked("WebRTC event channel unavailable")
            channel.send(payload)

        async def wait_for_panel():
            while not live.ready_for_request():
                await asyncio.sleep(.02)

        async def session():
            nonlocal restore_spoken_timer
            async with self._startup_deadline():
                async with _signaling_http(self.status) as http:
                    await _negotiate(http, pc, live, vault, handle, self.status)
                self.status("Starting media receiver")
                await sink.start()
                while True:
                    await stats()
                    if current() is None:
                        self.status("Waiting for event channel")
                    elif not live.handoffs or not self.packets:
                        self.status("Waiting for native video")
                    else:
                        break
                    await asyncio.sleep(.04)
                # The open channel permits a request. Only an actual provider
                # status update may start a measured interval.
                self.status("Waiting for video to settle")
                await asyncio.sleep(.45)
            while len(live.turns) < LIMIT:
                live.check()
                if live.timer:
                    self.status("Waiting for neutral panel and idle")
                    async with asyncio.timeout(8):
                        await wait_for_panel()
                        if restore_spoken_timer:
                            send(timer_tools(available=True))
                            restore_spoken_timer = False
                            await asyncio.sleep(.65)
                            await wait_for_panel()
                live.begin(channel_open=current() is not None)
                before = len(live.turns)
                label = f"Change {before+1}/{LIMIT}" if live.timer else f"Turn {before+1}/{LIMIT}"
                self.status(f"{label} - waiting for model")
                # No await between setup and input. Each send rechecks consent.
                # Queueing both messages does not confirm remote application.
                for payload in request_messages(timer=live.timer, structured=live.structured,
                                                start_number=live.starts):
                    send(payload)
                try:
                    async with asyncio.timeout(14):
                        while live.requested:
                            if live.timer:
                                for call_id in live.take_elapsed():
                                    # send() checks the grant before each receipt.
                                    send(timer_result(call_id))
                            await asyncio.sleep(.02)
                except TimeoutError:
                    self.status(f"{label} - {live.timeout_phase()}")
                    raise
                if live.timer and len(live.turns) == before:
                    if not live.skipped_starts or live.skipped_starts[-1][0] != live.starts:
                        raise Blocked("Missing outcome for timed start")
                    self.status(f"Start {live.starts} - blank panel, no timer "
                                f"({live.skipped_starts[-1][1]})")
                    check_start_budget(live.starts, len(live.skipped_starts), timer=True)
                elif live.timer:
                    turn = live.turns[-1]
                    self.status(f"{label} - handoff to timer result "
                                f"{(turn.timer_returned-turn.delivered)/1e6:.0f} ms, "
                                f"current {bool(turn.identified)}, prior {turn.previous_seen}{turn.report_timing()}"
                                + (f", update {(turn.identified-turn.changed)/1e6:.0f} ms"
                                   if turn.identified else ""))
                await stats()
                await asyncio.sleep(.15)
            self.terminal = True
            video.stop()
            self.status("Ending session")
            send(json.dumps({"event_type": "interaction.complete"}))
            async with asyncio.timeout(3):
                await completed.wait()
            self.finished = True

        async def stats():
            records = await pc.getStats()
            self.packets = sum(s.packetsSent for s in records.values()
                               if s.type == "outbound-rtp" and s.kind == "video")

        task = asyncio.create_task(session())
        try:
            while not task.done():
                live.check()
                await asyncio.wait({task}, timeout=.04)
            await task
        except Exception as error:
            # Record the cause before shutdown can prompt another callback
            # or the UI observes a revoked grant.
            self.fail(error)
            raise
        finally:
            live.stop()
            video.stop()
            channel = current()
            if not self.finished and channel is not None:
                try:
                    channel.send(json.dumps({"event_type": "interaction.cancel"}))
                except Exception:
                    self.cleanup_failure = "Remote cancellation unconfirmed"
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
            async with asyncio.timeout(3):
                try:
                    await stats()
                finally:
                    await sink.stop()
                    await pc.close()
