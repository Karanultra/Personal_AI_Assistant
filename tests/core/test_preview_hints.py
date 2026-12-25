"""Tests for honest preview hint and status transitions (P02-T04 / #36)."""

import pytest

preview_mod = pytest.importorskip("desktop_ui.preview")


def test_picker_and_first_frame_hints_are_distinct():
    assert preview_mod.HINT_PICKER_OPEN != preview_mod.HINT_WAITING_FIRST_FRAME
    assert "selection" not in preview_mod.HINT_WAITING_FIRST_FRAME.lower()
    assert "minimized" in preview_mod.HINT_WAITING_FIRST_FRAME.lower()
    assert "Change source" in preview_mod.HINT_WAITING_FIRST_FRAME
    assert "Stop" in preview_mod.HINT_WAITING_FIRST_FRAME


def test_observing_detail_text_reflects_painted_frame():
    waiting = preview_mod.observing_detail_text(False)
    active = preview_mod.observing_detail_text(True)
    assert waiting != active
    assert "waiting for the first frame" in waiting.lower()
    assert "minimized" in waiting.lower()
    assert "capture active" in active.lower()
