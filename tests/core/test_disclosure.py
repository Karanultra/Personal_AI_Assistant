"""Byte-level redaction checks. Native identity and passwords require the operator trial."""

from dataclasses import replace
from threading import Event

import pytest

from automation.models import Rect
from perception.privacy import Disclosure, Filtered, Frame, _mask


def test_rectangle_masks_every_other_pixel_and_discards_alpha():
    data = bytes(range(60))
    frame = Frame(9, 2, 100, 5, 3, data)
    masked = _mask(frame, Rect(1, 0, 4, 2), Event(), Event())
    assert masked is not None
    assert (masked.number, masked.generation, masked.source_ns) == (9, 2, 100)
    assert (masked.width, masked.height) == (5, 3)
    for i in range(15):
        y, x = divmod(i, 5)
        color = data[4*i:4*i+3] if 1 <= x < 4 and y < 2 else bytes(3)
        assert masked.pixels[4*i:4*i+4] == color + b"\xff"
    assert frame.pixels == data
    assert "private label" not in repr(Filtered(masked, "private label"))
    assert Disclosure.export_allowed() is False


@pytest.mark.parametrize("rect", [
    Rect(-1, 0, 1, 1), Rect(0, -1, 1, 1), Rect(1, 0, 3, 1), Rect(0, 0, 2, 3),
    Rect(0, 0, 0, 1), Rect(1, 1, 0, 0), Rect(False, 0, 2, 2), Rect(0, 0, 1.5, 1),
])
def test_no_clipping_or_coordinate_coercion(rect):
    assert _mask(Frame(1, 1, 1, 2, 2, bytes(16)), rect, Event(), Event()) is None


def test_malformed_buffers_and_independent_stops():
    region = Rect(0, 0, 2, 2)
    frame = Frame(1, 1, 1, 2, 2, bytes(16))
    for data in [bytes(15), bytes(17), bytearray(16)]:
        assert _mask(replace(frame, pixels=data), region, Event(), Event()) is None
    halted = Event()
    halted.set()
    assert _mask(frame, region, halted, Event()) is None
    assert _mask(frame, region, Event(), halted) is None
