"""Window identity and invalidation index (P03-T02).

Pure-Python contract tracking subscribed windows by (hwnd, pid, process_start_ms),
monotonic revisions, observation IDs, and password-state flags. Zero COM/Qt/input.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
import threading


class InvalidationReason(str, Enum):
    FOCUS = "focus"
    # A WinEvent state change requires fresh UIA evidence, including IsPassword.
    STATE = "state"
    LAYOUT = "layout"
    STRUCTURE = "structure"
    CLOSE = "close"
    PASSWORD_STATE = "password_state"
    HWND_REUSED = "hwnd_reused"
    MANUAL_STOP = "manual_stop"


@dataclass(frozen=True, slots=True)
class OwnerKey:
    hwnd: int
    pid: int
    process_start_ms: int


@dataclass
class WindowRecord:
    owner: OwnerKey
    title: str
    revision: int = 1
    active_observation_id: str | None = None
    password_active: bool = False
    control_ids: frozenset[str] = field(default_factory=frozenset)


class WindowIndex:
    """Tracks valid observation/control IDs and rejects stale or reused-HWND targets."""

    def __init__(self, on_release: Callable[[OwnerKey, InvalidationReason], None] | None = None) -> None:
        self._lock = threading.Lock()
        self._windows: dict[int, WindowRecord] = {}
        self._controls: dict[str, tuple[OwnerKey, str, int]] = {}
        self._focus_revision = 0
        self._on_release = on_release

    @property
    def focus_revision(self) -> int:
        with self._lock:
            return self._focus_revision

    def tracked_hwnds(self) -> tuple[int, ...]:
        with self._lock:
            return tuple(self._windows.keys())

    def current_revision(self, hwnd: int) -> int | None:
        with self._lock:
            rec = self._windows.get(hwnd)
            return rec.revision if rec else None

    def register_snapshot(self, snapshot, *, expected_revision: int | None = None) -> int:
        """Bind a SnapshotResult's controls to its owning window and return the revision.

        For a refresh, pass the revision observed before starting the read. An
        event, close or owner change during that read must discard its result.
        """
        if snapshot.error:
            raise ValueError(f"Cannot register errored snapshot: {snapshot.error}")
        win = snapshot.window
        if win is None:
            raise ValueError("Cannot register snapshot without window identity")

        owner = OwnerKey(hwnd=win.hwnd, pid=win.pid, process_start_ms=win.process_start_ms)
        for ctrl in snapshot.controls:
            if (ctrl.hwnd, ctrl.pid, ctrl.process_start_ms) != (
                owner.hwnd,
                owner.pid,
                owner.process_start_ms,
            ):
                raise ValueError("Control descriptor owner does not match snapshot window")

        released: tuple[OwnerKey, InvalidationReason] | None = None
        has_password = any(bool(ctrl.is_password) for ctrl in snapshot.controls)

        with self._lock:
            existing = self._windows.get(owner.hwnd)
            if expected_revision is not None and (
                existing is None or existing.owner != owner or existing.revision != expected_revision
            ):
                raise ValueError("Window changed during snapshot read")
            if existing is not None:
                self._drop_controls_locked(existing)
                if existing.owner != owner:
                    released = (existing.owner, InvalidationReason.HWND_REUSED)
                revision = existing.revision + 1
            else:
                revision = 1

            control_ids = frozenset(ctrl.local_id for ctrl in snapshot.controls)
            rec = WindowRecord(
                owner=owner,
                title=win.title,
                revision=revision,
                active_observation_id=snapshot.observation_id,
                password_active=has_password,
                control_ids=control_ids,
            )
            self._windows[owner.hwnd] = rec
            for cid in control_ids:
                self._controls[cid] = (owner, snapshot.observation_id, revision)

        if released and self._on_release is not None:
            self._on_release(released[0], released[1])
        return revision

    def invalidate(
        self,
        hwnd: int,
        reason: InvalidationReason,
        *,
        expected_pid: int | None = None,
        expected_start_ms: int | None = None,
    ) -> int | None:
        """Invalidate a tracked window's active observation/control IDs."""
        released: tuple[OwnerKey, InvalidationReason] | None = None
        new_rev: int | None = None

        with self._lock:
            rec = self._windows.get(hwnd)
            if rec is None:
                return None
            if expected_pid is not None and rec.owner.pid != expected_pid:
                return None
            if expected_start_ms is not None and rec.owner.process_start_ms != expected_start_ms:
                return None

            if reason == InvalidationReason.FOCUS:
                self._focus_revision += 1
            self._drop_controls_locked(rec)
            rec.active_observation_id = None
            rec.revision += 1
            new_rev = rec.revision

            if reason == InvalidationReason.PASSWORD_STATE:
                rec.password_active = True
            elif reason in (InvalidationReason.CLOSE, InvalidationReason.MANUAL_STOP):
                del self._windows[hwnd]
                released = (rec.owner, reason)

        if released and self._on_release is not None:
            self._on_release(released[0], released[1])
        return new_rev

    def invalidate_all(self, reason: InvalidationReason = InvalidationReason.MANUAL_STOP) -> int:
        """Release all tracked windows and invalidate every active control ID."""
        with self._lock:
            released = [(rec.owner, reason) for rec in self._windows.values()]
            self._windows.clear()
            self._controls.clear()
            self._focus_revision += 1

        if self._on_release is not None:
            for owner, rel_reason in released:
                self._on_release(owner, rel_reason)
        return len(released)

    def validate_control(
        self,
        local_id: str,
        *,
        expected_hwnd: int,
        expected_pid: int,
        expected_start_ms: int,
        expected_observation_id: str,
        expected_revision: int,
    ) -> bool:
        """Return True only if the control ID is still valid for the exact owner & revision."""
        with self._lock:
            entry = self._controls.get(local_id)
            if entry is None:
                return False
            owner, obs_id, rev = entry
            rec = self._windows.get(expected_hwnd)
            if rec is None or rec.password_active:
                return False
            return (
                owner.hwnd == expected_hwnd
                and owner.pid == expected_pid
                and owner.process_start_ms == expected_start_ms
                and obs_id == expected_observation_id
                and rev == expected_revision
                and rec.owner == owner
                and rec.active_observation_id == obs_id
                and rec.revision == rev
            )

    def _drop_controls_locked(self, rec: WindowRecord) -> None:
        for cid in rec.control_ids:
            self._controls.pop(cid, None)
        rec.control_ids = frozenset()
