"""Non-GUI checks for UiWatchdog deadline policy (automated vs human picker wait)."""

import pytest

watchdog_mod = pytest.importorskip("desktop_ui.watchdog")


def test_automated_deadline_bounds():
    assert watchdog_mod.validate_automated_deadline(1) == 1
    assert watchdog_mod.validate_automated_deadline(15_000) == 15_000
    with pytest.raises(ValueError, match="15 seconds"):
        watchdog_mod.validate_automated_deadline(0)
    with pytest.raises(ValueError, match="15 seconds"):
        watchdog_mod.validate_automated_deadline(15_001)


def test_user_selection_wait_bounds():
    assert watchdog_mod.validate_user_selection_wait(watchdog_mod.USER_SELECTION_WAIT_MS) == 120_000
    assert watchdog_mod.validate_user_selection_wait(300_000) == 300_000
    with pytest.raises(ValueError, match="5 minutes"):
        watchdog_mod.validate_user_selection_wait(0)
    with pytest.raises(ValueError, match="5 minutes"):
        watchdog_mod.validate_user_selection_wait(300_001)
