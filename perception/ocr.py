"""Optional, local-only text recognition. No screen acquisition or file output."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
from threading import Event

from automation.models import Rect
from perception.privacy import Frame


@dataclass(frozen=True, slots=True)
class TextRegion:
    """One recognized line in image coordinates, with half-open bounds."""

    text: str = field(repr=False)
    rect: Rect
    confidence: float


class OcrReader:
    """Run on a worker, on an already authorized and masked BGRA image only.

    The caller explicitly selects the local language data. No download, PATH
    search, app capture or substitution of model guesses on failure.
    """

    def __init__(self, tessdata: Path) -> None:
        self._data = tessdata.resolve()

    def regions(self, image: Frame, *, cancelled: Event) -> tuple[TextRegion, ...]:
        if cancelled.is_set():
            return ()
        w, h = image.width, image.height
        if (type(w) is not int or type(h) is not int or min(w, h) < 1 or max(w, h) > 8192
                or w * h > 4096 * 2304 or len(image.pixels) != 4 * w * h):
            raise ValueError("Invalid or oversized BGRA region")
        if not (self._data / "eng.traineddata").is_file():
            raise FileNotFoundError("Missing local English OCR data")

        # Optional native dependency. Keep the normal UIA path importable without it.
        from tesserocr import PSM, RIL, PyTessBaseAPI

        rgb = bytearray(w * h * 3)
        for channel in range(3):
            rgb[channel::3] = image.pixels[2 - channel::4]
        pixels = bytes(rgb)
        del rgb
        with PyTessBaseAPI(path=str(self._data), lang="eng", psm=PSM.SPARSE_TEXT) as api:
            if cancelled.is_set():
                return ()
            api.SetImageBytes(pixels, w, h, 3, w * 3)
            api.SetSourceResolution(150)
            if not api.Recognize(timeout=1500):
                raise RuntimeError("Local OCR recognition failed or exceeded 1500 ms")
            it = api.GetIterator()
            if it is None or cancelled.is_set():
                return ()
            result = []
            while True:
                if cancelled.is_set():
                    return ()
                if it.Empty(RIL.TEXTLINE):
                    break
                text = it.GetUTF8Text(RIL.TEXTLINE).strip()
                score = it.Confidence(RIL.TEXTLINE)
                left, top, right, bottom = it.BoundingBox(RIL.TEXTLINE)
                if (not text or len(text) > 512 or not math.isfinite(score) or not 0 <= score <= 100
                        or not (0 <= left < right <= w and 0 <= top < bottom <= h)):
                    raise ValueError("Invalid local OCR line")
                if len(result) >= 250:
                    raise ValueError("Too many OCR lines for a complete result")
                result.append(TextRegion(text, Rect(left, top, right, bottom), score))
                if not it.Next(RIL.TEXTLINE):
                    break
            return tuple(result) if not cancelled.is_set() else ()
