"""Local preview is the sole pixel destination in P02."""
from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class Frame:
    number: int
    generation: int
    source_ns: int
    width: int
    height: int
    pixels: bytes = field(repr=False, compare=False)


class Disclosure:
    @staticmethod
    def filter(frame: Frame, *, generation: int, revoked: bool) -> Frame | None:
        if revoked or not generation or frame.generation != generation:
            return None
        if len(frame.pixels) != 4 * frame.width * frame.height:
            raise ValueError("Unexpected preview payload length")
        return frame

    @staticmethod
    def export_allowed() -> bool:
        # No file encoder, recording path, inference adapter or upload in this runtime.
        return False
