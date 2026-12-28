"""Pure matching, time and coordinate contracts. UIA and OCR run in the operator check."""

from dataclasses import replace

import pytest

from automation.models import Rect
from perception.fusion import _contains, _fresh, _key, _matches, _project
from perception.geometry import DisplayLayout


def test_duplicate_names_survive_normalization_and_keep_both_positions():
    names = ["Archive", "Inbox", " ARCHIVE ", "Rearchive", "Archive..."]
    assert _matches(_key("archive"), iter(names)) == [0, 2]


def test_no_substring_or_fuzzy_matches():
    assert _matches(_key("Open"), ["Reopen", "Open file", "Open…", "0pen"]) == []


def test_canonical_equivalence_and_spacing():
    assert _matches(_key("Café menu"), ["Cafe\u0301\tMENU", "Cafe menu"]) == [0]
    assert _key(" \n\t ") == ""


@pytest.mark.parametrize("source,valid", [
    (0, False), (10, False), (11, True), (15, True), (16, False), (12.1, False), (True, False),
])
def test_source_time_is_bounded_in_both_directions(source, valid):
    assert _fresh(source, 15, 4) is valid


def layout():
    return DisplayLayout(
        source=Rect(-20, 10, -12, 16), monitors=(Rect(-32, 0, 0, 20),),
        crop=Rect(1, 2, 7, 6), content=Rect(5, 10, 11, 14),
        dpi=120, generation=1, revision=1,
    )


def test_text_region_excludes_letterbox_and_preserves_one_pixel_boxes():
    view = layout()
    assert _project(view.content, view) == Rect(-19, 12, -13, 16)
    assert _project(Rect(5, 10, 6, 11), view) == Rect(-19, 12, -18, 13)


def test_rotated_text_keeps_the_correct_physical_extent():
    view = replace(layout(), rotation=90, crop=Rect(1, 2, 5, 8), content=Rect(3, 4, 11, 16))
    assert _project(view.content, view) == Rect(-18, 11, -12, 15)


@pytest.mark.parametrize("box", [
    Rect(4, 10, 6, 11), Rect(5, 9, 6, 12), Rect(10, 11, 12, 13), Rect(6, 12, 7, 15),
    Rect(5, 10, 5, 12), Rect(5, 10, 7, 10), Rect(9, 12, 7, 11),
])
def test_partial_padding_empty_or_inverted_boxes_are_rejected(box):
    assert not _contains(layout().content, box)
    assert _project(box, layout()) is None


def test_region_in_monitor_gap_has_no_desktop_target():
    view = replace(layout(), monitors=(Rect(-24, 0, -18, 20), Rect(-14, 0, 0, 20)))
    assert _project(Rect(7, 11, 9, 13), view) is None
