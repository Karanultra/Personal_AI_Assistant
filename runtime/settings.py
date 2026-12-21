"""Configuration for the isolated preview. Never load legacy settings or keys."""
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True, slots=True)
class Settings:
    helper: Path = ROOT / "build" / "capture" / "capture_host.exe"
    launch_seconds: float = 5.0
    heartbeat_seconds: float = 1.0
    gui_watchdog_ms: int = 15_000
    maximum_age_ms: int = 250
    refresh_ms: int = 16

    def __post_init__(self) -> None:
        if not 0 < self.launch_seconds <= 5 or not 0 < self.gui_watchdog_ms <= 15_000:
            raise ValueError("Unsafe launch or UI deadline")
        if not 0 < self.refresh_ms <= self.maximum_age_ms <= 250:
            raise ValueError("Invalid preview age limit")
        if not 0 < self.heartbeat_seconds <= 1:
            raise ValueError("Invalid heartbeat deadline")
