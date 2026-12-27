"""One worker and one replaceable preview mailbox per explicit user session."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
import logging
import subprocess
import sys
import threading
import time

import psutil

from perception.frames import FrameReader
from perception.privacy import Frame
from runtime.ipc import Cancellation, LocalChannel, Phase, Status
from runtime.lifecycle import Lifecycle
from runtime.settings import Settings

LOG = logging.getLogger("capture.session")


@dataclass(frozen=True, slots=True)
class Snapshot:
    status: Status | None
    received_ns: int
    generation: int
    frame: Frame | None
    occupied: int
    stale: int
    received: int
    terminal: str = ""
    error: bool = False
    working_set: tuple[int, int] | None = None


class SessionController:
    """Qt owns the session reference. Only this session's worker publishes evidence."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.reader_type: type[FrameReader] = FrameReader
        self.cancel = Cancellation()
        self._lock = threading.Lock()
        self._latest: Snapshot | None = None
        self._thread = threading.Thread(target=self._worker, name="capture-session", daemon=True)
        self._pending_exit: subprocess.Popen | None = None
        self.started = time.monotonic()
        self.stage = "Initialize capture worker"
        self.failure = ""
        self.outcome = "Stopped"
        # Count validated status packets on the worker, independent of
        # frame delivery or which snapshots the UI happens to consume.
        self.heartbeat_count = 0
        self.max_heartbeat_gap_ns = 0

    @classmethod
    def create(cls, settings: Settings) -> SessionController:
        return cls(settings)

    def start(self) -> None:
        self.started = time.monotonic()
        self._thread.start()

    def stop(self) -> None:
        try:
            self.cancel.revoke()
        finally:
            with self._lock:
                if self._latest and not self._latest.terminal:
                    self._latest = None

    @property
    def cleanup_confirmed(self) -> bool:
        """Check a retired session on explicit retry without waiting on the UI thread."""
        if self._thread.is_alive():
            return False
        return self._pending_exit is None or self._pending_exit.poll() is not None

    def take(self) -> Snapshot | None:
        # A descheduled publisher must not stall Qt. Nothing is consumed
        # on contention, including a terminal result. The next tick retries.
        if not self._lock.acquire(blocking=False):
            return None
        try:
            current, self._latest = self._latest, None
        finally:
            self._lock.release()
        return current

    def _publish(self, value: Snapshot) -> None:
        with self._lock:
            if not value.terminal and self.cancel.requested.is_set():
                return
            previous, self._latest = self._latest, value
        # Dropping a replaced snapshot may free a multi-megabyte frame.
        del previous

    def _fail(self, stage: str, exc: Exception) -> None:
        # Private UI receives raw diagnostics. Logs contain no frame, title, path or key.
        LOG.error("%s (%s)", stage, type(exc).__name__)
        self.failure += f"{stage}\n{exc}\n"

    def _worker(self) -> None:
        try:
            first_import = "comtypes" not in sys.modules
            import comtypes
            try:
                comtypes.CoInitialize()
                try:
                    asyncio.run(self._run())
                finally:
                    comtypes.CoUninitialize()
            finally:
                if first_import:  # comtypes also initializes its importing thread.
                    comtypes.CoUninitialize()
        except Exception as exc:
            self._fail(self.stage, exc)
        finally:
            self._publish(Snapshot(None, 0, 0, None, 0, 0, 0,
                                   self.failure.strip() or self.outcome, bool(self.failure)))

    async def _run(self) -> None:
        channel = LocalChannel(self.cancel)
        try:
            if self.cancel.requested.is_set():
                return
            self.stage = "Create restricted IPC and launch capture helper"
            channel.launch(self.settings.helper)
            if channel.process is None:
                return
            await self._observe(channel)
        except Exception as exc:
            self._fail(self.stage, exc)
        finally:
            self.stage = "Stop and release capture helper"
            try:
                await Lifecycle.close(channel)
                if (not self.failure and channel.process is not None
                        and channel.process.returncode not in (None, 0)):
                    raise ChildProcessError(
                        f"Capture helper exit 0x{channel.process.returncode:08X} during shutdown"
                    )
            finally:
                # Keep the process handle if teardown failed before exit was observed.
                if channel.process is not None and channel.process.returncode is None:
                    self._pending_exit = channel.process

    async def _observe(self, channel: LocalChannel) -> None:
        reader = self.reader_type(channel, self.settings.maximum_age_ms)
        status: Status | None = None
        received_ns = 0
        current: Frame | None = None
        generation = received = 0
        memory = None
        next_measure = 0.0
        heartbeat_ns = int(self.settings.heartbeat_seconds * 1e9)
        last_poll_ns = time.perf_counter_ns()
        peak_poll_gap_ns = 0
        while not self.cancel.requested.is_set():
            now = time.monotonic()
            if status is None and now - self.started >= self.settings.launch_seconds:
                raise TimeoutError("Native launch and handshake exceeded 5.0 seconds")
            self.stage = "Validate capture helper and receive status"
            # A worker can be descheduled after an empty nonblocking read.
            # Only time out on an empty read *started* after the deadline.
            poll_ns = time.perf_counter_ns()
            peak_poll_gap_ns = max(peak_poll_gap_ns, poll_ns - last_poll_ns)
            last_poll_ns = poll_ns
            try:
                update = channel.receive()
            except OSError:
                if self.cancel.requested.is_set():
                    return
                code = channel.process.poll()
                if code is not None:
                    self.stage = f"Capture helper exit 0x{code:08X}, receive status"
                raise
            if update:
                arrival_ns = time.perf_counter_ns()
                if received_ns:
                    self.max_heartbeat_gap_ns = max(self.max_heartbeat_gap_ns, arrival_ns - received_ns)
                self.heartbeat_count += 1
                received_ns = arrival_ns
                peak_poll_gap_ns = 0
                status = update
                if status.phase == Phase.FAULT:
                    self.stage = "Native capture"
                    raise RuntimeError(status.detail)
                if status.phase == Phase.ENDED:
                    self.outcome = status.detail
                    return
            else:
                code = channel.process.poll()
                if code is not None:
                    # Drain a final status packet that may have raced process exit.
                    self.stage = f"Read final helper status, exit 0x{code:08X}"
                    for _ in range(60):  # Fixed pipe buffer is at most 64 KiB.
                        final = channel.receive()
                        if final is None:
                            break
                        if final.phase == Phase.ENDED:
                            self.outcome = final.detail
                            return
                        if final.phase == Phase.FAULT:
                            raise RuntimeError(final.detail)
                    raise ChildProcessError(f"Native helper exited without final status, code 0x{code:08X}")
                if status and poll_ns - received_ns >= heartbeat_ns:
                    if self.cancel.requested.is_set():
                        return
                    raise TimeoutError(
                        f"Capture heartbeat missing for {(poll_ns - received_ns) / 1e6:.1f} ms "
                        f"(phase {status.phase.name}, worker poll gap peak {peak_poll_gap_ns / 1e6:.1f} ms, "
                        f"{self.heartbeat_count} statuses, prior max gap {self.max_heartbeat_gap_ns / 1e6:.1f} ms, "
                        f"last acquired {status.captured}, published {status.published})"
                    )
            if status:
                if now >= next_measure and status.phase == Phase.ACTIVE:
                    self.stage = "Measure capture working sets"
                    try:
                        memory = (psutil.Process().memory_info().rss,
                                  psutil.Process(channel.process.pid).memory_info().rss)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        # Optional observation only, e.g. the helper exited before a sample.
                        memory = None
                    next_measure = now + 1.0
                self.stage = "Read authorized in-memory frame"
                fresh = None
                if status.phase == Phase.ACTIVE:
                    previous_lead = reader.timing.max_lead_ns
                    fresh = reader.latest()
                    if reader.timing.max_lead_ns > previous_lead:
                        LOG.info("Deferred early frame, peak lead %d ns", reader.timing.max_lead_ns)
                # Sample once after the read. A slow copy can cross a resize or
                # revocation even when the old generation was valid on entry.
                observed = channel.generation
                changed = observed != generation
                if changed:
                    generation = observed
                    current = None
                if fresh is not None and fresh.generation == generation:
                    current = fresh
                    received += 1
                if update or changed or fresh:
                    self._publish(Snapshot(status, received_ns, generation, current,
                                           reader.occupied, reader.stale, received, working_set=memory))
            # This event loop belongs to the session worker alone. Wake on
            # Stop or frame-ready, with a bounded recheck for status and exit.
            if status and status.phase == Phase.ACTIVE:
                reader.wait_for_work(16)
                await asyncio.sleep(0)
            else:
                await asyncio.sleep(0.005)
