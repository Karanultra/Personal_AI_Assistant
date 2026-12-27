"""Windowless, read-only UI Automation worker process (P03-T01).

Protocol: newline-delimited JSON on stdin/stdout.
Supported commands:
  {"cmd": "ping"}
  {"cmd": "read", "hwnd": <int>}
  {"cmd": "stop"}
"""

from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

from automation.models import MAX_READ_SECONDS, SnapshotResult
from automation.uia import UiaReader


def _handle_request(request: dict[str, Any], reader: UiaReader) -> tuple[dict[str, Any], bool]:
    cmd = request.get("cmd")
    if cmd == "ping":
        return {"ok": True, "role": "automation_worker_readonly"}, False
    if cmd == "stop":
        return {"ok": True, "stopped": True}, True
    if cmd == "read":
        raw_hwnd = request.get("hwnd")
        if not isinstance(raw_hwnd, int) or raw_hwnd <= 0:
            return {"ok": False, "error": "read requires a positive integer hwnd"}, False
        snap = reader.read(raw_hwnd)
        return {"ok": snap.error is None, "snapshot": snap.to_dict()}, False
    return {"ok": False, "error": f"Unknown command: {cmd!r}"}, False


def run_worker_stdio() -> int:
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
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()
        if should_stop:
            return 0
    return 0


class AutomationHost:
    """Client controller for one isolated windowless read-only automation worker."""

    def __init__(self, timeout_s: float = MAX_READ_SECONDS) -> None:
        if not 0.1 <= timeout_s <= MAX_READ_SECONDS:
            raise ValueError(f"timeout_s must be in 0.1..{MAX_READ_SECONDS}")
        self.timeout_s = timeout_s
        self._proc: subprocess.Popen[str] | None = None

    def start(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            return
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self._proc = subprocess.Popen(
            [sys.executable, "-B", "-m", "automation.worker"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            creationflags=creationflags,
        )
        reply = self._exchange({"cmd": "ping"})
        if not reply.get("ok"):
            self.stop()
            raise RuntimeError(f"Automation worker failed ping: {reply}")

    def read(self, hwnd: int) -> SnapshotResult:
        if self._proc is None or self._proc.poll() is not None:
            raise RuntimeError("Automation worker is not running")
        reply = self._exchange({"cmd": "read", "hwnd": int(hwnd)})
        raw_snap = reply.get("snapshot")
        if not isinstance(raw_snap, dict):
            raise RuntimeError(f"Invalid worker response: {reply}")
        return SnapshotResult.from_dict(raw_snap)

    def stop(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is None:
            return
        try:
            if proc.poll() is None and proc.stdin is not None:
                proc.stdin.write(json.dumps({"cmd": "stop"}) + "\n")
                proc.stdin.flush()
                proc.wait(timeout=2.0)
        except Exception:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=2.0)
                except Exception:
                    proc.kill()
        finally:
            for stream in (proc.stdin, proc.stdout, proc.stderr):
                if stream is not None:
                    try:
                        stream.close()
                    except Exception:
                        pass

    def _exchange(self, payload: dict[str, Any]) -> dict[str, Any]:
        proc = self._proc
        if proc is None or proc.stdin is None or proc.stdout is None:
            raise RuntimeError("Automation worker pipes are unavailable")
        proc.stdin.write(json.dumps(payload) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        if not line:
            stderr = proc.stderr.read().strip() if proc.stderr else ""
            raise RuntimeError(f"Automation worker exited unexpectedly: {stderr}")
        parsed = json.loads(line)
        if not isinstance(parsed, dict):
            raise RuntimeError("Automation worker returned non-object JSON")
        return parsed


if __name__ == "__main__":
    raise SystemExit(run_worker_stdio())
