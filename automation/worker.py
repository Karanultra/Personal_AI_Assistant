"""Windowless, read-only UI Automation worker process (P03-T01).

Protocol: newline-delimited JSON on stdin/stdout.
Supported commands:
  {"cmd": "ping"}
  {"cmd": "read", "hwnd": <int>}
  {"cmd": "stop"}
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
from typing import Any

from automation.models import MAX_READ_SECONDS, SnapshotResult
from automation.uia import UiaReader

# Covers 250 bounded descriptors, including JSON-escaped Unicode.
_MAX_RESPONSE_BYTES = 8 * 1024 * 1024


def _handle_request(request: dict[str, Any], reader: UiaReader) -> tuple[dict[str, Any], bool]:
    cmd = request.get("cmd")
    if cmd == "ping":
        return {"ok": True, "role": "automation_worker_readonly"}, False
    if cmd == "stop":
        return {"ok": True, "stopped": True}, True
    if cmd == "read":
        raw_hwnd = request.get("hwnd")
        if type(raw_hwnd) is not int or not 0 < raw_hwnd <= 2 * sys.maxsize + 1:
            return {"ok": False, "error": "read requires a positive integer hwnd"}, False
        snap = reader.read(raw_hwnd)
        return {"ok": snap.error is None, "snapshot": snap.to_dict()}, False
    return {"ok": False, "error": f"Unknown command: {cmd!r}"}, False


def run_worker_stdio() -> int:
    # comtypes initializes COM at first import. Set this only in the child.
    sys.coinit_flags = 0  # COINIT_MULTITHREADED
    if sys.platform == "win32":
        import ctypes

        # Match physical UIA coordinates before creating any COM objects.
        # Only the dedicated worker thread uses per-monitor DPI awareness.
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        user32.SetThreadDpiAwarenessContext.restype = ctypes.c_void_p
        if not user32.SetThreadDpiAwarenessContext(ctypes.c_void_p(-4)):
            raise ctypes.WinError(ctypes.get_last_error())
    reader = UiaReader()
    for line in sys.stdin:
        text = line.strip()
        if not text:
            continue
        try:
            req = json.loads(text)
            if not isinstance(req, dict):
                raise ValueError("Request must be a JSON object")
            resp, should_stop = _handle_request(req, reader)
        except Exception as exc:
            resp, should_stop = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}, False
        # ASCII escapes round-trip even on Windows pipes using a legacy code page.
        sys.stdout.write(json.dumps(resp) + "\n")
        sys.stdout.flush()
        if should_stop:
            return 0
    return 0


def _read_reply(proc: subprocess.Popen[bytes], deadline: float) -> bytes:
    """Read only available bytes. A partial response cannot block the deadline."""
    assert proc.stdout is not None
    fd = proc.stdout.fileno()
    if sys.platform == "win32":
        import msvcrt
        import win32pipe
        handle = msvcrt.get_osfhandle(fd)
    else:
        import select

    data = bytearray()
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            assert proc.stderr is not None
            error = proc.stderr.read(4096).decode("utf-8", errors="replace").strip()
            raise RuntimeError(f"Automation worker exited unexpectedly: {error}")
        if sys.platform == "win32":
            _, available, _ = win32pipe.PeekNamedPipe(handle, 0)
            if not available:
                time.sleep(min(.005, max(0, deadline - time.monotonic())))
                continue
        else:
            if not select.select([fd], [], [], max(0, deadline - time.monotonic()))[0]:
                break
            available = 65536
        part = os.read(fd, min(available, 65536))
        if not part:
            raise EOFError("Automation worker closed its output")
        data.extend(part)
        if len(data) > _MAX_RESPONSE_BYTES:
            raise ValueError("Automation worker reply exceeds the descriptor budget")
        if data.endswith(b"\n"):
            return bytes(data)
    raise TimeoutError("Automation worker response deadline expired")


class AutomationHost:
    """Synchronous, single-client controller. Call off the GUI thread."""

    def __init__(self, timeout_s: float = MAX_READ_SECONDS) -> None:
        if not 0.1 <= timeout_s <= MAX_READ_SECONDS:
            raise ValueError(f"timeout_s must be in 0.1..{MAX_READ_SECONDS}")
        self.timeout_s = timeout_s
        self._proc: subprocess.Popen[bytes] | None = None
        self._io = threading.Lock()

    def start(self) -> None:
        if self._proc is not None:
            if self._proc.poll() is None:
                return
            self.stop()
        deadline = time.monotonic() + self.timeout_s
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._proc = subprocess.Popen(
            [sys.executable, "-B", "-m", "automation.worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=Path(__file__).resolve().parents[1],
            bufsize=0,
            creationflags=creationflags,
        )
        reply = self._exchange({"cmd": "ping"}, deadline)
        if not reply.get("ok"):
            self.stop()
            raise RuntimeError(f"Automation worker failed ping: {reply}")

    def read(self, hwnd: int) -> SnapshotResult:
        if self._proc is None or self._proc.poll() is not None:
            raise RuntimeError("Automation worker is not running")
        if type(hwnd) is not int or not 0 < hwnd <= 2 * sys.maxsize + 1:
            raise ValueError("Expected a positive window handle within pointer range")
        reply = self._exchange({"cmd": "read", "hwnd": hwnd}, time.monotonic() + self.timeout_s)
        raw_snap = reply.get("snapshot")
        if not isinstance(raw_snap, dict):
            raise RuntimeError(f"Invalid worker response: {reply}")
        return SnapshotResult.from_dict(raw_snap)

    def stop(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is None:
            return
        idle = self._io.acquire(blocking=False)
        try:
            if proc.poll() is None:
                if idle and proc.stdin is not None:
                    try:
                        proc.stdin.write(b'{"cmd":"stop"}\n')
                        proc.wait(timeout=1)
                    except (OSError, subprocess.TimeoutExpired):
                        pass  # Enforce process exit below.
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=1)
        finally:
            if idle:
                self._io.release()
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    stream.close()

    def _exchange(self, payload: dict[str, Any], deadline: float) -> dict[str, Any]:
        if not self._io.acquire(blocking=False):
            raise RuntimeError("Automation worker already has an outstanding request")
        proc = self._proc
        try:
            if proc is None or proc.stdin is None:
                raise RuntimeError("Automation worker pipes are unavailable")
            proc.stdin.write((json.dumps(payload) + "\n").encode("ascii"))
            parsed = json.loads(_read_reply(proc, deadline))
            if not isinstance(parsed, dict):
                raise RuntimeError("Automation worker returned non-object JSON")
            if self._proc is not proc:
                raise RuntimeError("Automation read cancelled")
            return parsed
        except BaseException:
            # Never allow a late reply to satisfy the next request.
            if self._proc is proc:
                self.stop()
            raise
        finally:
            self._io.release()


if __name__ == "__main__":
    raise SystemExit(run_worker_stdio())
