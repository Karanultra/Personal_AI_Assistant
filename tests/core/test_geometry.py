"""P03-T03 pixel arithmetic. Real ownership and movement use check_display_map.py."""

from dataclasses import replace

import pytest

from automation.models import Rect
from perception.geometry import DisplayLayout


def grid():
    return DisplayLayout(
        source=Rect(-7, -4, -3, -1), monitors=(Rect(-10, -10, 0, 5),),
        crop=Rect(0, 0, 4, 3), content=Rect(1, 2, 5, 5),
        generation=1, revision=1, dpi=120,
    )


@pytest.mark.parametrize("rotation", [0, 90, 180, 270])
def test_every_pixel_matches_forward_rotated_grid(rotation):
    # Rotate a non-square matrix of signed pixel addresses independently.
    rows = [[(x, y) for x in range(-7, -3)] for y in range(-4, -1)]
    for _ in range(rotation // 90):
        rows = list(zip(*rows[::-1]))
    w, h = len(rows[0]), len(rows)
    view = replace(grid(), rotation=rotation, crop=Rect(0, 0, w, h),
                   content=Rect(3, 5, 3 + w, 5 + h))
    for y, row in enumerate(rows):
        for x, pixel in enumerate(row):
            assert view.unproject(3 + x, 5 + y) == pixel


def test_rotated_crop_and_odd_scaled_content():
    view = replace(grid(), rotation=90, crop=Rect(1, 1, 3, 4), content=Rect(2, 4, 7, 6))
    assert [view.unproject(x, 4) for x in range(2, 7)] == [
        (-6, -3), (-6, -3), (-6, -4), (-6, -4), (-6, -4),
    ]
    assert view.unproject(6, 5) == (-4, -4)


@pytest.mark.parametrize("dpi", [96, 120, 144, 192])
def test_physical_bounds_and_pixel_centers_are_not_scaled_twice(dpi):
    view = replace(grid(), content=Rect(3, 7, 5, 8), dpi=dpi)
    assert view.unproject(3, 7) == (-6, -3)
    assert view.unproject(4, 7) == (-4, -3)


@pytest.mark.parametrize("point", [
    (0, 2), (1, 1), (1, 5), (5, 2), (-1, 3), (True, 2), (2, 2.2), (float("nan"), 3),
])
def test_no_clamping_or_implicit_rounding(point):
    assert grid().unproject(*point) is None


def test_disconnected_monitors_and_partially_off_screen_source():
    view = replace(grid(), source=Rect(-2, 0, 2, 3),
                   monitors=(Rect(-1, -3, 0, 4), Rect(1, 0, 5, 4)))
    assert [view.unproject(x, 2) for x in range(1, 5)] == [None, (-1, 0), None, (1, 0)]


@pytest.mark.parametrize("change", [
    {"rotation": 45}, {"rotation": 90}, {"rotation": False}, {"dpi": 0}, {"revision": -1},
    {"generation": 0}, {"monitors": ()}, {"monitors": [Rect(0, 0, 5, 5)]},
    {"content": Rect(1, 0, 1, 2)}, {"content": Rect(-1, 0, 1, 2)},
    {"crop": Rect(-1, 0, 2, 2)}, {"crop": Rect(1, 0, 5, 3)},
    {"source": Rect(2, 4, 9, 3)}, {"source": Rect(0, 0, 4.5, 5)},
])
def test_reject_unknown_or_impossible_layouts(change):
    with pytest.raises(ValueError):
        replace(grid(), **change)
