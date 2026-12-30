"""Emergency Stop gate, pause/resume state, and hotkey conflict policy (P05-T03 / #50).

Pure-Python coordination primitive keeping revocation independent of UIA and
model inference. Adds zero Win32 global hooks, input injection, or desktop
input authority. Implements the D09 (SESSION_CONTROLS.md) rules:
- Stop is terminal and revokes the monotonic epoch before running cleanup hooks.
- Physical or unknown input pauses immediately; Resume needs explicit consent
  plus fresh evidence.
- Emergency shortcut failure disables Act and requires a warning plus visible
  Stop in Guide mode.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from time import perf_counter_ns


class InterruptState(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    STOPPED = "stopped"


class InputOrigin(str, Enum):
    AGENT_OWNED = "agent_owned"
    PHYSICAL_USER = "physical_user"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class HotkeyStatus:
    """Registration outcome for configurable D09 shortcuts."""

    activation_registered: bool = False
    emergency_registered: bool = False
    visible_stop_available: bool = True
    conflict_detail: str = ""

    @property
    def act_allowed(self) -> bool:
        return self.emergency_registered is True and self.visible_stop_available is True

    @property
    def guide_warning_required(self) -> bool:
        return self.emergency_registered is not True

    @property
    def guide_allowed(self) -> bool:
        return self.visible_stop_available is True

    @property
    def taskbar_fallback_required(self) -> bool:
        return self.activation_registered is not True


class StopGate:
    """Thread-safe monotonic revocation epoch decoupled from UIA and inference."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._epoch = 0
        self._stopped = False
        self._stop_reason = ""
        self._stopped_at_ns: int | None = None
        self._hooks: list[Callable[[], None]] = []
        self._hook_errors: list[str] = []

    @property
    def epoch(self) -> int:
        with self._lock:
            return self._epoch

    @property
    def stopped(self) -> bool:
        with self._lock:
            return self._stopped

    @property
    def stop_reason(self) -> str:
        with self._lock:
            return self._stop_reason

    @property
    def stopped_at_ns(self) -> int | None:
        with self._lock:
            return self._stopped_at_ns

    @property
    def hook_errors(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(self._hook_errors)

    def on_revoke(self, hook: Callable[[], None]) -> None:
        """Register a local cleanup hook invoked after epoch revocation."""
        if not callable(hook):
            raise TypeError("Revocation hook must be callable")
        with self._lock:
            self._hooks.append(hook)

    def bump_epoch(self) -> int:
        """Invalidate queued/in-flight proposals without ending the session."""
        with self._lock:
            self._epoch += 1
            return self._epoch

    def revoke(self, reason: str = "user_stop", *, now_ns: int | None = None) -> int:
        """Terminally stop the session and bump epoch before calling cleanup hooks."""
        now = perf_counter_ns() if now_ns is None else now_ns
        with self._lock:
            self._epoch += 1
            new_epoch = self._epoch
            if not self._stopped:
                self._stopped = True
                self._stop_reason = reason or "user_stop"
                self._stopped_at_ns = now
            hooks = list(self._hooks)

        errors: list[str] = []
        for hook in hooks:
            try:
                hook()
            except Exception as exc:  # noqa: BLE001 - cleanup must run every hook
                errors.append(f"{type(exc).__name__}: {exc}")
        if errors:
            with self._lock:
                self._hook_errors.extend(errors)
        return new_epoch

    def is_current(self, issued_epoch: int) -> bool:
        """Return True only if issued_epoch matches the live non-stopped epoch."""
        if type(issued_epoch) is not int:
            return False
        with self._lock:
            return (not self._stopped) and (issued_epoch == self._epoch)


class InterruptManager:
    """Coordinates Pause/Resume, terminal Stop, input origin, and hotkey policy."""

    def __init__(
        self,
        gate: StopGate | None = None,
        hotkeys: HotkeyStatus | None = None,
    ) -> None:
        self.gate = gate if gate is not None else StopGate()
        self._lock = threading.Lock()
        self._state = InterruptState.ACTIVE
        self._pause_reason = ""
        self._hotkeys = hotkeys if hotkeys is not None else HotkeyStatus()
        self._agent_events: set[str] = set()

    @property
    def state(self) -> InterruptState:
        with self._lock:
            return self._state

    @property
    def pause_reason(self) -> str:
        with self._lock:
            return self._pause_reason

    @property
    def hotkeys(self) -> HotkeyStatus:
        with self._lock:
            return self._hotkeys

    def update_hotkeys(self, status: HotkeyStatus) -> None:
        if not isinstance(status, HotkeyStatus):
            raise TypeError("update_hotkeys requires a HotkeyStatus")
        with self._lock:
            self._hotkeys = status

    def pause(self, reason: str = "user_pause") -> int:
        """Pause activity and invalidate in-flight proposals; never un-stops."""
        new_epoch = self.gate.bump_epoch()
        with self._lock:
            if self._state != InterruptState.STOPPED:
                self._state = InterruptState.PAUSED
                self._pause_reason = reason or "user_pause"
        return new_epoch

    def resume(
        self,
        *,
        explicit_user_request: bool,
        fresh_evidence: bool,
    ) -> tuple[bool, str]:
        """Resume only from PAUSED with explicit consent and fresh local evidence."""
        if self.gate.stopped:
            with self._lock:
                self._state = InterruptState.STOPPED
            return False, "stopped_is_terminal"
        if explicit_user_request is not True:
            return False, "explicit_resume_required"
        if fresh_evidence is not True:
            return False, "fresh_evidence_required"
        with self._lock:
            if self._state == InterruptState.STOPPED:
                return False, "stopped_is_terminal"
            self._state = InterruptState.ACTIVE
            self._pause_reason = ""
        return True, "resumed"

    def stop(self, reason: str = "user_stop", *, now_ns: int | None = None) -> int:
        """Terminally end the session and revoke authority before cleanup."""
        with self._lock:
            self._state = InterruptState.STOPPED
        return self.gate.revoke(reason, now_ns=now_ns)

    def mark_agent_event(self, event_id: str) -> None:
        if type(event_id) is not str or not event_id:
            raise ValueError("event_id must be a non-empty string")
        with self._lock:
            self._agent_events.add(event_id)

    def release_agent_event(self, event_id: str) -> None:
        with self._lock:
            self._agent_events.discard(event_id)

    def record_input(
        self,
        origin: InputOrigin,
        *,
        event_id: str = "",
    ) -> tuple[bool, str]:
        """Distinguish agent-owned vs. physical/unknown input; pause on takeover."""
        if origin == InputOrigin.AGENT_OWNED:
            with self._lock:
                known = bool(event_id) and event_id in self._agent_events
            if known:
                return False, "agent_owned_ignored"
            self.pause("untracked_agent_input")
            return True, "paused_untracked_input"
        if origin == InputOrigin.PHYSICAL_USER:
            self.pause("physical_takeover")
            return True, "paused_for_takeover"
        self.pause("unknown_input_origin")
        return True, "paused_unknown_origin"

    def act_permitted(self) -> bool:
        """Return True only while active, non-stopped, and emergency Stop is armed."""
        with self._lock:
            state = self._state
            hotkeys = self._hotkeys
        return state == InterruptState.ACTIVE and (not self.gate.stopped) and hotkeys.act_allowed

    def check_reply_epoch(self, issued_epoch: int) -> bool:
        """Reject late replies generated before a Pause or Stop epoch change."""
        return self.gate.is_current(issued_epoch)
