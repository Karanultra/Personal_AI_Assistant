"""Immutable, plain-data descriptors for read-only UI Automation snapshots (P03-T01)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

MAX_TITLE_LEN = 256
MAX_NAME_LEN = 256
MAX_VALUE_LEN = 512
MAX_CONTROLS = 250
MAX_DEPTH = 8
MAX_READ_SECONDS = 5.0


def bound_text(text: str | None, limit: int) -> str:
    """Truncate text to a hard maximum length without inventing content."""
    if not text:
        return ""
    return text if len(text) <= limit else text[:limit]


@dataclass(frozen=True, slots=True)
class Rect:
    left: int
    top: int
    right: int
    bottom: int

    def to_dict(self) -> dict[str, int]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Rect:
        return cls(
            left=int(data["left"]),
            top=int(data["top"]),
            right=int(data["right"]),
            bottom=int(data["bottom"]),
        )


@dataclass(frozen=True, slots=True)
class WindowIdentity:
    """Stable owner identity preventing HWND reuse ambiguity."""
    hwnd: int
    pid: int
    process_start_ms: int
    title: str

    def __post_init__(self) -> None:
        if self.hwnd <= 0 or self.pid <= 0:
            raise ValueError("Window identity requires positive hwnd and pid")
        if self.process_start_ms < 0:
            raise ValueError("process_start_ms must be non-negative")
        object.__setattr__(self, "title", bound_text(self.title, MAX_TITLE_LEN))

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WindowIdentity:
        return cls(
            hwnd=int(data["hwnd"]),
            pid=int(data["pid"]),
            process_start_ms=int(data["process_start_ms"]),
            title=str(data.get("title", "")),
        )


@dataclass(frozen=True, slots=True)
class ControlDescriptor:
    """Plain immutable UI element descriptor scoped to one WindowIdentity."""
    local_id: str
    hwnd: int
    pid: int
    process_start_ms: int
    control_type: str
    name: str
    automation_id: str
    class_name: str
    rect: Rect | None
    enabled: bool
    offscreen: bool
    is_password: bool
    value: str | None = None
    patterns: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.local_id:
            raise ValueError("ControlDescriptor requires a non-empty local_id")
        if self.hwnd <= 0 or self.pid <= 0:
            raise ValueError("ControlDescriptor requires positive hwnd and pid")
        object.__setattr__(self, "control_type", bound_text(self.control_type, 64))
        object.__setattr__(self, "name", bound_text(self.name, MAX_NAME_LEN))
        object.__setattr__(self, "automation_id", bound_text(self.automation_id, 128))
        object.__setattr__(self, "class_name", bound_text(self.class_name, 128))
        # Password fields must never expose their text value.
        if self.is_password:
            object.__setattr__(self, "value", None)
        elif self.value is not None:
            object.__setattr__(self, "value", bound_text(self.value, MAX_VALUE_LEN))
        object.__setattr__(self, "patterns", tuple(str(p) for p in self.patterns))

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["patterns"] = list(self.patterns)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ControlDescriptor:
        raw_rect = data.get("rect")
        return cls(
            local_id=str(data["local_id"]),
            hwnd=int(data["hwnd"]),
            pid=int(data["pid"]),
            process_start_ms=int(data["process_start_ms"]),
            control_type=str(data.get("control_type", "")),
            name=str(data.get("name", "")),
            automation_id=str(data.get("automation_id", "")),
            class_name=str(data.get("class_name", "")),
            rect=Rect.from_dict(raw_rect) if raw_rect is not None else None,
            enabled=bool(data.get("enabled", False)),
            offscreen=bool(data.get("offscreen", False)),
            is_password=bool(data.get("is_password", False)),
            value=data.get("value"),
            patterns=tuple(data.get("patterns", ())),
        )


@dataclass(frozen=True, slots=True)
class SnapshotResult:
    """Bounded read-only UI snapshot returned from the isolated worker process."""
    observation_id: str
    source_ns: int
    window: WindowIdentity | None
    focus_identity: WindowIdentity | None
    controls: tuple[ControlDescriptor, ...] = ()
    truncated: bool = False
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "observation_id": self.observation_id,
            "source_ns": self.source_ns,
            "window": self.window.to_dict() if self.window else None,
            "focus_identity": self.focus_identity.to_dict() if self.focus_identity else None,
            "controls": [c.to_dict() for c in self.controls],
            "truncated": self.truncated,
            "error": self.error,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SnapshotResult:
        raw_win = data.get("window")
        raw_focus = data.get("focus_identity")
        return cls(
            observation_id=str(data["observation_id"]),
            source_ns=int(data["source_ns"]),
            window=WindowIdentity.from_dict(raw_win) if raw_win else None,
            focus_identity=WindowIdentity.from_dict(raw_focus) if raw_focus else None,
            controls=tuple(ControlDescriptor.from_dict(c) for c in data.get("controls", ())),
            truncated=bool(data.get("truncated", False)),
            error=data.get("error"),
        )
