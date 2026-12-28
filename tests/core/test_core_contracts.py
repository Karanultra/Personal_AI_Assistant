"""Core pure-logic tests for active P01-P02 contracts."""

import pytest

from perception.privacy import Disclosure, Frame
from providers.catalog import ModelCatalog
from runtime.settings import Settings


def test_disclosure_blocks_export_by_default():
    assert Disclosure.export_allowed() is False


def test_disclosure_filters_revoked_and_mismatched_generation():
    frame = Frame(
        number=1,
        generation=2,
        source_ns=123456,
        width=2,
        height=2,
        pixels=b"\x00" * 16,
    )
    assert Disclosure.preview(frame, generation=2, revoked=False) is frame
    assert Disclosure.preview(frame, generation=2, revoked=True) is None
    assert Disclosure.preview(frame, generation=1, revoked=False) is None
    assert Disclosure.preview(frame, generation=0, revoked=False) is None


def test_disclosure_rejects_bad_payload_length():
    bad = Frame(
        number=1,
        generation=1,
        source_ns=1,
        width=2,
        height=2,
        pixels=b"\x00" * 4,
    )
    with pytest.raises(ValueError, match="payload length"):
        Disclosure.preview(bad, generation=1, revoked=False)


def test_settings_defaults_and_bounds():
    defaults = Settings()
    assert defaults.launch_seconds == 5.0
    assert defaults.gui_watchdog_ms == 15_000
    assert defaults.helper.name == "capture_host.exe"

    with pytest.raises(ValueError):
        Settings(launch_seconds=10.0)
    with pytest.raises(ValueError):
        Settings(gui_watchdog_ms=20_000)
    with pytest.raises(ValueError):
        Settings(maximum_age_ms=500)


def test_catalog_reports_unqualified_routes_honestly():
    unknown = ModelCatalog.qualify("nonexistent-route")
    assert unknown.eligible is False
    assert unknown.blockers

    preview = ModelCatalog.qualify("windows-preview")
    assert preview.eligible is False

    gemini_jpeg = ModelCatalog.qualify("gemini-jpeg")
    assert gemini_jpeg.eligible is False
    assert any("video transport" in b for b in gemini_jpeg.blockers)

    summary = ModelCatalog.summary()
    assert "openai-rtc" in summary
    assert "unqualified" in summary
