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


def test_present_returns_bool_for_stale_and_fresh_frames():
    import os
    import time

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from perception.privacy import Frame

    app = QApplication.instance() or QApplication([])
    widget = preview_mod.Preview()

    # Stale frame must return False without replacing widget.frame.
    stale = Frame(
        number=1,
        generation=1,
        source_ns=time.perf_counter_ns() - 500_000_000,
        width=2,
        height=2,
        pixels=b"\x00" * 16,
    )
    assert widget.present(stale, age_limit_ms=250) is False
    assert widget.frame is None

    # Fresh newer frame must return True and populate widget.frame.
    fresh = Frame(
        number=2,
        generation=1,
        source_ns=time.perf_counter_ns(),
        width=2,
        height=2,
        pixels=b"\x00" * 16,
    )
    assert widget.present(fresh, age_limit_ms=250) is True
    assert widget.frame is fresh

    # Duplicate/older frame number must return False.
    assert widget.present(fresh, age_limit_ms=250) is False
    widget.clear(preview_mod.HINT_WAITING_DIMENSIONS)
    assert widget.frame is None
    assert widget.hint == preview_mod.HINT_WAITING_DIMENSIONS
    assert app is not None
