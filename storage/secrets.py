"""Per-user Windows DPAPI storage for explicit, locally supplied credentials."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from hashlib import sha256
from hmac import compare_digest
import os
from pathlib import Path
import re
import stat
from uuid import uuid4

if os.name == "nt":
    import pywintypes
    import win32crypt
    import win32cryptcon
    import win32file


_MAX_KEY = 4096
_MAX_BLOB = 64 * 1024
_DESCRIPTION = "Windows Agent credential v1"
_ROUTES = frozenset({"gemini-rtc", "gemini-rtc-jpeg", "gemini-jpeg", "gemini-duplex", "openai-rtc"})


class VaultError(RuntimeError):
    """Export only the fixed stage and code. Keep the native cause local."""

    def __init__(self, stage: str, code: str):
        self.stage = stage
        self.code = code
        super().__init__(f"Credential {stage} failed ({code})")

    def report(self) -> dict[str, str]:
        return {"stage": self.stage, "code": self.code}


def validate_route(route: str) -> None:
    if type(route) is not str or route not in _ROUTES:
        raise VaultError("settings", "route")


def validate_handle(handle: str) -> None:
    if type(handle) is not str or not re.fullmatch(r"key-v1-[0-9a-f]{32}", handle):
        raise VaultError("settings", "handle")


def _context(route: str, handle: str) -> bytes:
    validate_route(route)
    validate_handle(handle)
    return f"windows-agent:v1:{route}:{handle}".encode("ascii")


def _check_local(root: Path) -> None:
    if os.name != "nt":
        raise VaultError("storage", "windows-required")
    if (not root.is_absolute() or not re.fullmatch("[a-zA-Z]:", root.drive)
            or any(p == ".." or ":" in p for p in root.parts[1:])
            or win32file.GetDriveType(root.anchor) != win32file.DRIVE_FIXED):
        raise VaultError("storage", "local-directory-required")
    for path in (*reversed(root.parents), root):
        try:
            entry = path.lstat()
        except FileNotFoundError:
            break
        if (entry.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not stat.S_ISDIR(entry.st_mode)):
            raise VaultError("storage", "unsafe-directory")


class SecretVault:
    """Use a controller-selected per-user directory, never a path from settings.

    Call on a worker thread. Each store creates a new opaque handle. An old
    handle cannot silently resolve to a replacement credential.
    """

    def __init__(self, root: Path):
        self._root = root

    def store(self, route: str, key: bytes) -> str:
        if type(key) is not bytes or not 0 < len(key) <= _MAX_KEY or not key.strip():
            raise VaultError("store", "invalid-key")
        handle = "key-v1-" + uuid4().hex
        entropy = _context(route, handle)
        try:
            _check_local(self._root)
            self._root.mkdir(parents=True, exist_ok=True)
            _check_local(self._root)
        except OSError as exc:
            raise VaultError("storage", "unavailable") from exc
        try:
            # No machine-wide flag or UI prompt. Bind the ciphertext to both
            # route and handle. The protected checksum detects corrupt output.
            blob = win32crypt.CryptProtectData(
                sha256(key).digest() + key, _DESCRIPTION, entropy, None, None,
                win32cryptcon.CRYPTPROTECT_UI_FORBIDDEN,
            )
        except pywintypes.error as exc:
            raise VaultError("protect", "windows") from exc
        if not blob or len(blob) > _MAX_BLOB:
            raise VaultError("protect", "invalid-size")
        try:
            with (self._root / (handle + ".key")).open("xb") as out:
                out.write(blob)
        except OSError as exc:
            raise VaultError("store", "unavailable") from exc
        return handle

    def _read(self, handle: str) -> bytes:
        path = self._root / (handle + ".key")
        try:
            _check_local(self._root)
            entry = path.lstat()
            if (entry.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                    or not stat.S_ISREG(entry.st_mode) or entry.st_nlink != 1):
                raise VaultError("load", "unsafe-record")
            with path.open("rb") as source:
                blob = source.read(_MAX_BLOB + 1)
        except FileNotFoundError as exc:
            raise VaultError("load", "missing") from exc
        except OSError as exc:
            raise VaultError("load", "unavailable") from exc
        if not 0 < len(blob) <= _MAX_BLOB:
            raise VaultError("load", "invalid-size")
        return blob

    @contextmanager
    def load(self, route: str, handle: str) -> Iterator[bytearray]:
        """Borrow key bytes only for the duration of the local operation."""
        entropy = _context(route, handle)
        blob = self._read(handle)
        try:
            description, data = win32crypt.CryptUnprotectData(
                blob, entropy, None, None, win32cryptcon.CRYPTPROTECT_UI_FORBIDDEN,
            )
        except pywintypes.error as exc:
            raise VaultError("unprotect", "windows") from exc
        if (description != _DESCRIPTION or not 32 < len(data) <= 32 + _MAX_KEY
                or not compare_digest(data[:32], sha256(data[32:]).digest())):
            raise VaultError("unprotect", "invalid-record")
        secret = bytearray(data[32:])
        del data
        try:
            yield secret
        finally:
            secret[:] = bytes(len(secret))
