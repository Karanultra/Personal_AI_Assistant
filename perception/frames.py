"""Acquire one coherent, newest authorized BGRA frame per notification."""
import ctypes
import struct
import time

from perception.privacy import Disclosure, Frame
from runtime.ipc import LocalChannel, MAX_PIXELS, STRIDE, available, release_slot

SLOT = struct.Struct("<QQqII")


class FrameTiming:
    """Keep only the earliest time to rescan, never a slot or a pixel buffer."""

    def __init__(self, limit_ns: int) -> None:
        self.limit_ns = limit_ns
        self.retry_ns: int | None = None
        self.max_lead_ns = 0

    def begin_scan(self, notified: bool, now_ns: int) -> bool:
        if not notified and (self.retry_ns is None or now_ns < self.retry_ns):
            return False
        self.retry_ns = None
        return True

    def retry_busy_slot(self) -> None:
        # The producer may be done by the time we get the mutex. Its event
        # has already been consumed. Schedule one scan on the next worker tick.
        self.retry_ns = 0

    def expired(self, source_ns: int, now_ns: int) -> bool:
        return now_ns - source_ns > self.limit_ns

    def due(self, source_ns: int, now_ns: int) -> bool:
        lead = source_ns - now_ns
        if lead <= 0:
            return True
        if lead > self.limit_ns:
            raise ValueError(f"Compositor timestamp is ahead of local QPC by {lead} ns")
        if self.retry_ns is None or source_ns < self.retry_ns:
            self.retry_ns = source_ns
        self.max_lead_ns = max(self.max_lead_ns, lead)
        return False


class FrameReader:
    def __init__(self, channel: LocalChannel, maximum_age_ms: int) -> None:
        self.channel = channel
        self.timing = FrameTiming(maximum_age_ms * 1_000_000)
        self.last_number = 0
        self.last_timestamp = 0
        self.stale = 0
        self.occupied = 0
        self._notified = False

    def wait_for_work(self, timeout_ms: int) -> None:
        """Wake as soon as a frame arrives, retaining an early or busy slot retry."""
        if self._notified:
            return
        if self.timing.retry_ns is not None:
            remaining = self.timing.retry_ns - time.perf_counter_ns()
            timeout_ms = min(timeout_ms, max(1, (remaining + 999_999) // 1_000_000))
        self._notified = self.channel.wait_for_frame(timeout_ms)

    def _copy_pixels(self, address: int, size: int) -> bytes:
        """The caller holds exactly one slot until this private copy is complete."""
        return ctypes.string_at(address, size)

    def latest(self) -> Frame | None:
        channel = self.channel
        # The notification is auto-reset. A static surface might send no second
        # event, so revisit an early slot on the worker's next due iteration.
        notified, self._notified = self._notified, False
        if not self.timing.begin_scan(notified or available(channel.ready), time.perf_counter_ns()):
            return None
        generation = channel.generation
        self.occupied = 0
        if not generation or channel.cancel.requested.is_set():
            return None
        # Never hold more than one lease. Recheck the newest slot after the scan.
        best = None
        occupied = 0
        for index, lock in enumerate(channel.locks):
            if not available(lock):
                self.timing.retry_busy_slot()
                continue
            try:
                addr = channel.address + 64 + STRIDE * index
                fields = SLOT.unpack(ctypes.string_at(addr, SLOT.size))
                number, epoch, ticks, *_ = fields
                if number and epoch == generation:
                    occupied += 1
                    if (number > self.last_number and (best is None or number > best[0])
                            and self.timing.due(ticks * 100, time.perf_counter_ns())):
                        best = number, lock, addr
            finally:
                release_slot(lock)
        self.occupied = occupied
        if best is None:
            return None
        _, lock, addr = best
        if not available(lock):
            self.timing.retry_busy_slot()
            return None
        try:
            number, epoch, ticks, width, height = SLOT.unpack(ctypes.string_at(addr, SLOT.size))
            if (epoch != generation or number <= self.last_number
                    or channel.generation != generation or channel.cancel.requested.is_set()):
                return None
            if (not 0 < width <= 8192 or not 0 < height <= 8192 or width * height > MAX_PIXELS):
                raise ValueError("Out-of-range capture slot")
            source_ns = ticks * 100
            # The producer may have reused the slot since the first lease.
            now_ns = time.perf_counter_ns()
            if not self.timing.due(source_ns, now_ns):
                return None
            self.last_number = number
            if self.timing.expired(source_ns, now_ns) or source_ns <= self.last_timestamp:
                self.stale += 1
                return None
            frame = Frame(number, epoch, source_ns, width, height,
                          self._copy_pixels(addr + 64, width * height * 4))
        finally:
            release_slot(lock)
        # A copy can span a resize, Stop or the age deadline. Never report a
        # discarded frame as the most recent successful source timestamp.
        if self.timing.expired(source_ns, time.perf_counter_ns()):
            self.stale += 1
            return None
        accepted = Disclosure.preview(frame, generation=channel.generation,
                                      revoked=channel.cancel.requested.is_set())
        if accepted is not None:
            self.last_timestamp = source_ns
        return accepted
