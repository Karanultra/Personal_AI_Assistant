"""Acquire one coherent, newest authorized BGRA frame per notification."""
import ctypes
import struct
import time

from perception.privacy import Disclosure, Frame
from runtime.ipc import LocalChannel, MAX_PIXELS, STRIDE, available, release_slot

SLOT = struct.Struct("<QQqII")


class FrameReader:
    def __init__(self, channel: LocalChannel, maximum_age_ms: int) -> None:
        self.channel = channel
        self.age_ns = maximum_age_ms * 1_000_000
        self.last_number = 0
        self.last_timestamp = 0
        self.stale = 0
        self.occupied = 0

    def latest(self) -> Frame | None:
        channel = self.channel
        generation = channel.generation
        if not generation or channel.cancel.requested.is_set():
            return None
        # Never hold more than one lease. Recheck the newest slot after the scan.
        best = None
        occupied = 0
        for index, lock in enumerate(channel.locks):
            if not available(lock):
                continue
            try:
                addr = channel.address + 64 + STRIDE * index
                fields = SLOT.unpack(ctypes.string_at(addr, SLOT.size))
                number, epoch, *_ = fields
                if number and epoch == generation:
                    occupied += 1
                    if number > self.last_number and (best is None or number > best[0]):
                        best = number, lock, addr
            finally:
                release_slot(lock)
        self.occupied = occupied
        if best is None:
            return None
        _, lock, addr = best
        if not available(lock):
            return None
        try:
            number, epoch, ticks, width, height = SLOT.unpack(ctypes.string_at(addr, SLOT.size))
            if epoch != generation or number <= self.last_number:
                return None
            if (not 0 < width <= 8192 or not 0 < height <= 8192 or width * height > MAX_PIXELS):
                raise ValueError("Out-of-range capture slot")
            source_ns = ticks * 100
            age = time.perf_counter_ns() - source_ns
            if age < 0:
                raise ValueError("Compositor timestamp is ahead of local QPC")
            self.last_number = number
            if age > self.age_ns or source_ns <= self.last_timestamp:
                self.stale += 1
                return None
            self.last_timestamp = source_ns
            frame = Frame(number, epoch, source_ns, width, height,
                          ctypes.string_at(addr + 64, width * height * 4))
        finally:
            release_slot(lock)
        return Disclosure.filter(frame, generation=channel.generation,
                                 revoked=channel.cancel.requested.is_set())
