"""Strict offline profiles. The user runs the separate Windows restart trial."""

from dataclasses import asdict
import json
import secrets
from uuid import uuid4

import pytest

from providers.settings import ProviderSettings
from storage.secrets import SecretVault, VaultError


def test_profile_keeps_only_route_and_handle():
    handle = "key-v1-" + uuid4().hex
    settings = ProviderSettings("gemini-jpeg", handle)
    assert json.loads(settings.encode()) == {"route": "gemini-jpeg", "handle": handle}
    assert ProviderSettings.decode(settings.encode()) == settings
    assert handle not in repr(settings)


@pytest.mark.parametrize("route", ["openai-rtc", "gemini-rtc", "gemini-jpeg", "gemini-duplex"])
def test_no_handle_never_opens_the_vault(tmp_path, route):
    root = tmp_path / "unopened"
    resolved = ProviderSettings(route).resolve(SecretVault(root))
    assert asdict(resolved) == {"route": route, "credential_available": False, "cloud_enabled": False}
    assert not root.exists()


@pytest.mark.parametrize("route", ["local", "", "windows-preview", "https://example.org", [], 1])
def test_unrecognized_route_is_rejected(route):
    with pytest.raises(VaultError, match="route"):
        ProviderSettings(route)


@pytest.mark.parametrize("handle", ["", "../other", r"C:\other", "key-v1-" + "z"*32,
                                    "key-v1-" + "f"*33, "key-v1-" + "f"*32 + ":stream", True, {}])
def test_handles_are_not_paths(tmp_path, handle):
    with pytest.raises(VaultError, match="handle"):
        ProviderSettings("openai-rtc", handle)
    with pytest.raises(VaultError, match="handle"):
        with SecretVault(tmp_path).load("openai-rtc", handle):
            pytest.fail("Unexpected credential access")
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("bad", [
    b"", b"\xff", b"null", b"[]", b" " * 1025,
    b'{"route":"gemini-rtc"}',
    b'{"handle":null,"route":"gemini-rtc","handle":null}',
    b'{"handle":null,"route":"gemini-rtc","cloud_enabled":true}',
])
def test_malformed_settings_fail_closed(bad):
    with pytest.raises(VaultError):
        ProviderSettings.decode(bad)


def test_diagnostics_exclude_rejected_settings():
    value = secrets.token_hex(24)
    for body in [
        {"route": value, "handle": None},
        {"route": "gemini-rtc", "handle": value},
        {"route": "gemini-rtc", "handle": None, "api_key": value},
    ]:
        with pytest.raises(VaultError) as exc:
            ProviderSettings.decode(json.dumps(body).encode())
        error = exc.value
        assert value not in str(error) + repr(error) + json.dumps(error.report())
        assert set(error.report()) == {"stage", "code"}


@pytest.mark.parametrize("bad", [b"", b"  ", b"x" * 4097, bytearray(b"data"), None])
def test_invalid_key_is_never_persisted(tmp_path, bad):
    with pytest.raises(VaultError, match="invalid-key"):
        SecretVault(tmp_path).store("gemini-rtc", bad)
    assert not list(tmp_path.iterdir())
