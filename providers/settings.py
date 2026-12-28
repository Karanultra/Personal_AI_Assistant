"""Offline provider profiles. Do not import or migrate legacy application settings."""

from __future__ import annotations

from dataclasses import dataclass, field
import json

from storage.secrets import SecretVault, VaultError, validate_handle, validate_route


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate setting")
    return result


@dataclass(frozen=True, slots=True)
class ProviderProfile:
    """Credential availability is independent of network or spending permission."""

    route: str
    credential_available: bool
    cloud_enabled: bool = field(default=False, init=False)


@dataclass(frozen=True, slots=True)
class ProviderSettings:
    route: str
    handle: str | None = field(default=None, repr=False)

    def __post_init__(self):
        validate_route(self.route)
        if self.handle is not None:
            validate_handle(self.handle)

    def encode(self) -> bytes:
        return json.dumps({"route": self.route, "handle": self.handle}).encode("ascii")

    @classmethod
    def decode(cls, payload: bytes) -> ProviderSettings:
        if type(payload) is not bytes or not 0 < len(payload) <= 1024:
            raise VaultError("settings", "invalid-size")
        try:
            data = json.loads(payload.decode("utf-8"), object_pairs_hook=_unique)
        except (ValueError, RecursionError):
            raise VaultError("settings", "invalid-profile") from None
        if type(data) is not dict or data.keys() != {"route", "handle"}:
            raise VaultError("settings", "invalid-fields")
        return cls(data["route"], data["handle"])

    def resolve(self, vault: SecretVault) -> ProviderProfile:
        """Check on a worker thread. A missing record is a terminal VaultError.

        No credentials are read from environment variables or legacy files.
        A successful read cannot enable the cloud, even after a restart.
        """
        if self.handle is None:
            return ProviderProfile(self.route, False)
        with vault.load(self.route, self.handle):
            return ProviderProfile(self.route, True)
