"""Cross-platform unit tests for P04-T03 read-only GuideOverlay."""

import os
from time import perf_counter_ns

import pytest

from automation.models import ControlDescriptor, Rect, SnapshotResult, WindowIdentity
from desktop_ui.overlay import MAX_LABEL_LEN, MUTATION_ALLOWED, GuideOverlayState, build_qt_overlay_class
from runtime.windows import InvalidationReason, OwnerKey, WindowIndex


def _setup(is_password: bool = False):
    win = WindowIdentity(hwnd=400, pid=4000, process_start_ms=1000, title="Notepad")
    ctrl = ControlDescriptor(
        local_id="obs1:0",
        hwnd=win.hwnd,
        pid=win.pid,
        process_start_ms=win.process_start_ms,
        control_type="Edit",
        name="Editor",
        automation_id="ed",
        class_name="Edit",
        rect=Rect(100, 120, 420, 260),
        enabled=True,
        offscreen=False,
        is_password=is_password,
    )
    snap = SnapshotResult("obs1", perf_counter_ns(), win, win, (ctrl,))
    index = WindowIndex()
    rev = index.register_snapshot(snap)
    owner = OwnerKey(win.hwnd, win.pid, win.process_start_ms)
    return index, owner, rev, snap, ctrl


def test_valid_mark_and_clear_lifecycle():
    assert MUTATION_ALLOWED is False
    index, owner, rev, snap, ctrl = _setup()
    state = GuideOverlayState()
    now = perf_counter_ns()

    assert state.mark(
        ctrl.rect,
        "Type here",
        owner=owner,
        control_id=ctrl.local_id,
        observation_id=snap.observation_id,
        target_revision=rev,
        source_ns=now,
        index=index,
        now_ns=now,
    ) is True
    assert state.current_mark is not None
    assert state.current_mark.label == "Type here"

    assert state.is_current(index=index, current_owner=owner, current_revision=rev, now_ns=now) is True
    state.clear("user_stop")
    assert state.current_mark is None
    assert state.last_clear_reason == "user_stop"


def test_invalid_stale_password_and_revoked_marks_withdraw_immediately():
    index, owner, rev, snap, ctrl = _setup()
    state = GuideOverlayState()
    now = perf_counter_ns()

    kwargs = dict(
        owner=owner,
        control_id=ctrl.local_id,
        observation_id=snap.observation_id,
        target_revision=rev,
        source_ns=now,
        index=index,
        now_ns=now,
    )
    assert state.mark(ctrl.rect, "Initial", **kwargs) is True

    assert state.mark(ctrl.rect, "Blocked", revoked=True, **kwargs) is False
    assert state.current_mark is None
    assert state.last_clear_reason == "revoked"

    assert state.mark(ctrl.rect, "Secret", is_password=True, **kwargs) is False
    assert state.last_clear_reason == "password_field"

    assert state.mark(Rect(10, 10, 10, 50), "Bad rect", **kwargs) is False
    assert state.last_clear_reason == "invalid_rect"

    stale = dict(kwargs, source_ns=now - 5_000_000_000)
    assert state.mark(ctrl.rect, "Old", **stale) is False
    assert state.last_clear_reason == "stale_evidence"


def test_invalidation_and_label_bound():
    index, owner, rev, snap, ctrl = _setup()
    state = GuideOverlayState()
    now = perf_counter_ns()

    assert state.mark(
        ctrl.rect,
        "L" * (MAX_LABEL_LEN + 30),
        owner=owner,
        control_id=ctrl.local_id,
        observation_id=snap.observation_id,
        target_revision=rev,
        source_ns=now,
        index=index,
        now_ns=now,
    ) is True
    assert state.current_mark is not None
    assert len(state.current_mark.label) == MAX_LABEL_LEN

    index.invalidate(owner.hwnd, InvalidationReason.LAYOUT)
    assert state.is_current(index=index, current_owner=owner, current_revision=rev, now_ns=now) is False
    assert state.current_mark is None


def test_qt_guide_overlay_is_click_through_and_non_activating():
    pytest.importorskip("PySide6")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication

    app = QApplication.instance() or QApplication([])
    overlay_cls = build_qt_overlay_class()
    overlay = overlay_cls()
    flags = overlay.windowFlags()
    assert bool(flags & Qt.WindowType.WindowTransparentForInput)
    assert bool(flags & Qt.WindowType.WindowDoesNotAcceptFocus)
    assert overlay.mutation_allowed is False

    index, owner, rev, snap, ctrl = _setup()
    now = perf_counter_ns()
    assert overlay.mark(
        ctrl.rect,
        "Click Save",
        owner=owner,
        control_id=ctrl.local_id,
        observation_id=snap.observation_id,
        target_revision=rev,
        source_ns=now,
        index=index,
        now_ns=now,
    ) is True
    overlay.clear("stop")
    assert overlay.state.current_mark is None
    assert not overlay.isVisible()
    assert app is not None
