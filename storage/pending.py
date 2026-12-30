"""Durable pending-effect reservation and quarantine ledger (P05-T05 / #52).

Reserves exact consequential effects BEFORE admission using per-user Windows
DPAPI protection, atomic temp-file writes, and SHA-256 integrity checks (matching
storage/secrets.py conventions). Quarantines leftover RESERVED/ADMITTED records
as UNKNOWN on restart so uncertain external effects are never auto-replayed.
"""

from __future__ import annotations

import json
import os
import stat
import threading
from dataclasses import asdict, dataclass
from enum import Enum
from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
from time import perf_counter_ns
from typing import Any
from uuid import uuid4

from runtime.grants import EffectBinding
from runtime.windows import OwnerKey
from storage.secrets import _check_local

if os.name == "nt":
    import pywintypes
    import win32crypt
    import win32cryptcon

_DESCRIPTION = "Windows Agent pending effects v1"
_ENTROPY = b"windows-agent:pending-effects:v1"
_LEDGER_FILENAME = "pending_effects.v1.bin"
_MAX_LEDGER_BYTES = 4 * 1024 * 1024  # 4 MiB hard cap


class EffectStatus(str, Enum):
    RESERVED = "reserved"
    ADMITTED = "admitted"
    VERIFIED = "verified"
    FAILED = "failed"
    UNKNOWN = "unknown"
    CANCELLED = "cancelled"


_UNRESOLVED_STATUSES = frozenset({
    EffectStatus.RESERVED,
    EffectStatus.ADMITTED,
    EffectStatus.UNKNOWN,
})


class PendingStorageError(RuntimeError):
    """Export only fixed stage and code. Keep native details local."""

    def __init__(self, stage: str, code: str):
        self.stage = stage
        self.code = code
        super().__init__(f"PendingEffects {stage} failed ({code})")

    def report(self) -> dict[str, str]:
        return {"stage": self.stage, "code": self.code}


@dataclass(frozen=True, slots=True)
class PendingRecord:
    """Digest-only persisted record for one consequential effect attempt."""

    operation_id: str
    kind: str
    payload_digest: str
    destination: str
    hwnd: int
    pid: int
    process_start_ms: int
    observation_id: str
    target_revision: int
    status: EffectStatus
    created_ns: int
    updated_ns: int
    external_ref: str = ""
    error_stage: str = ""
    error_code: str = ""

    def semantic_key(self) -> tuple[str, str, str]:
        """Deduplication key preventing replay even with a new operation_id."""
        return (self.kind, self.payload_digest, self.destination)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> PendingRecord:
        try:
            return cls(
                operation_id=str(raw["operation_id"]),
                kind=str(raw["kind"]),
                payload_digest=str(raw["payload_digest"]),
                destination=str(raw["destination"]),
                hwnd=int(raw["hwnd"]),
                pid=int(raw["pid"]),
                process_start_ms=int(raw["process_start_ms"]),
                observation_id=str(raw["observation_id"]),
                target_revision=int(raw["target_revision"]),
                status=EffectStatus(str(raw["status"])),
                created_ns=int(raw["created_ns"]),
                updated_ns=int(raw["updated_ns"]),
                external_ref=str(raw.get("external_ref", "")),
                error_stage=str(raw.get("error_stage", "")),
                error_code=str(raw.get("error_code", "")),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise PendingStorageError("load", "invalid-record") from exc


def _protect_windows(plaintext: bytes) -> bytes:
    if os.name != "nt":
        raise PendingStorageError("storage", "windows-required")
    payload = sha256(plaintext).digest() + plaintext
    try:
        blob = win32crypt.CryptProtectData(
            payload,
            _DESCRIPTION,
            _ENTROPY,
            None,
            None,
            win32cryptcon.CRYPTPROTECT_UI_FORBIDDEN,
        )
    except pywintypes.error as exc:
        raise PendingStorageError("protect", "windows") from exc
    if not blob or len(blob) > _MAX_LEDGER_BYTES:
        raise PendingStorageError("protect", "invalid-size")
    return bytes(blob)


def _unprotect_windows(blob: bytes) -> bytes:
    if os.name != "nt":
        raise PendingStorageError("storage", "windows-required")
    if not 0 < len(blob) <= _MAX_LEDGER_BYTES:
        raise PendingStorageError("load", "invalid-size")
    try:
        description, data = win32crypt.CryptUnprotectData(
            blob,
            _ENTROPY,
            None,
            None,
            win32cryptcon.CRYPTPROTECT_UI_FORBIDDEN,
        )
    except pywintypes.error as exc:
        raise PendingStorageError("unprotect", "windows") from exc
    if (
        description != _DESCRIPTION
        or len(data) <= 32
        or not compare_digest(data[:32], sha256(data[32:]).digest())
    ):
        raise PendingStorageError("unprotect", "invalid-record")
    return bytes(data[32:])


def _semantic_key(binding: EffectBinding) -> tuple[str, str, str]:
    return (binding.kind, binding.payload_digest, binding.destination)


class PendingEffects:
    """Thread-safe DPAPI-protected ledger blocking replay across interruptions."""

    def __init__(self, root: Path, *, storage_consent: bool) -> None:
        if storage_consent is not True:
            raise PendingStorageError("consent", "storage-consent-required")
        if not isinstance(root, Path):
            raise TypeError("PendingEffects root must be a pathlib.Path")
        self._root = root
        self._path = root / _LEDGER_FILENAME
        self._lock = threading.Lock()
        self._records: dict[str, PendingRecord] = {}
        self._loaded = False

    @property
    def ledger_path(self) -> Path:
        return self._path

    def _verify_root(self) -> None:
        try:
            _check_local(self._root)
        except Exception as exc:
            raise PendingStorageError("storage", "unsafe-directory") from exc

    def _load_locked(self) -> None:
        if self._loaded:
            return
        self._verify_root()
        if not self._path.exists():
            self._records = {}
            self._loaded = True
            return
        try:
            entry = self._path.lstat()
            if (
                entry.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or not stat.S_ISREG(entry.st_mode)
                or entry.st_nlink != 1
            ):
                raise PendingStorageError("load", "unsafe-record")
            blob = self._path.read_bytes()
        except PendingStorageError:
            raise
        except OSError as exc:
            raise PendingStorageError("load", "unavailable") from exc

        plaintext = _unprotect_windows(blob)
        try:
            raw = json.loads(plaintext.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise PendingStorageError("load", "corrupt-json") from exc
        if not isinstance(raw, list):
            raise PendingStorageError("load", "invalid-schema")

        loaded: dict[str, PendingRecord] = {}
        for item in raw:
            if not isinstance(item, dict):
                raise PendingStorageError("load", "invalid-record")
            rec = PendingRecord.from_dict(item)
            if rec.operation_id in loaded:
                raise PendingStorageError("load", "duplicate-operation-id")
            loaded[rec.operation_id] = rec
        self._records = loaded
        self._loaded = True

    def _save_locked(self) -> None:
        self._verify_root()
        try:
            self._root.mkdir(parents=True, exist_ok=True)
            self._verify_root()
        except OSError as exc:
            raise PendingStorageError("storage", "unavailable") from exc

        payload = json.dumps(
            [rec.to_dict() for rec in self._records.values()],
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        blob = _protect_windows(payload)
        tmp_path = self._root / f".{_LEDGER_FILENAME}.{uuid4().hex}.tmp"
        try:
            with tmp_path.open("xb") as handle:
                handle.write(blob)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp_path, self._path)
        except OSError as exc:
            try:
                if tmp_path.exists():
                    tmp_path.unlink()
            except OSError:
                pass
            raise PendingStorageError("save", "unavailable") from exc

    def _has_unresolved_locked(self, key: tuple[str, str, str], operation_id: str) -> bool:
        if operation_id in self._records and self._records[operation_id].status in _UNRESOLVED_STATUSES:
            return True
        return any(
            rec.status in _UNRESOLVED_STATUSES and rec.semantic_key() == key
            for rec in self._records.values()
        )

    def has_unresolved(self, binding: EffectBinding) -> bool:
        """Return True if this effect or operation_id has an unresolved reservation."""
        if not isinstance(binding, EffectBinding):
            raise TypeError("binding must be an EffectBinding")
        with self._lock:
            self._load_locked()
            return self._has_unresolved_locked(_semantic_key(binding), binding.operation_id)

    def get(self, operation_id: str) -> PendingRecord | None:
        with self._lock:
            self._load_locked()
            return self._records.get(operation_id)

    def reserve(
        self,
        binding: EffectBinding,
        *,
        storage_consent: bool,
        now_ns: int | None = None,
    ) -> PendingRecord:
        """Durably reserve one consequential effect before dispatch admission."""
        if storage_consent is not True:
            raise PendingStorageError("consent", "storage-consent-required")
        if not isinstance(binding, EffectBinding):
            raise TypeError("binding must be an EffectBinding")
        if not isinstance(binding.owner, OwnerKey):
            raise TypeError("binding.owner must be an OwnerKey")
        now = perf_counter_ns() if now_ns is None else now_ns
        if type(now) is not int or now <= 0:
            raise PendingStorageError("reserve", "invalid-timing")

        with self._lock:
            self._load_locked()
            if binding.operation_id in self._records:
                raise PendingStorageError("reserve", "duplicate-operation-id")
            if self._has_unresolved_locked(_semantic_key(binding), binding.operation_id):
                raise PendingStorageError("reserve", "unresolved-effect-blocks-replay")

            record = PendingRecord(
                operation_id=binding.operation_id,
                kind=binding.kind,
                payload_digest=binding.payload_digest,
                destination=binding.destination,
                hwnd=binding.owner.hwnd,
                pid=binding.owner.pid,
                process_start_ms=binding.owner.process_start_ms,
                observation_id=binding.observation_id,
                target_revision=binding.target_revision,
                status=EffectStatus.RESERVED,
                created_ns=now,
                updated_ns=now,
            )
            self._records[record.operation_id] = record
            self._save_locked()
            return record

    def mark_admitted(self, operation_id: str, *, now_ns: int | None = None) -> PendingRecord:
        """Transition RESERVED -> ADMITTED immediately before dispatching."""
        now = perf_counter_ns() if now_ns is None else now_ns
        with self._lock:
            self._load_locked()
            rec = self._records.get(operation_id)
            if rec is None:
                raise PendingStorageError("admit", "missing-record")
            if rec.status != EffectStatus.RESERVED:
                raise PendingStorageError("admit", "invalid-state")
            updated = PendingRecord(**{**asdict(rec), "status": EffectStatus.ADMITTED, "updated_ns": now})
            self._records[operation_id] = updated
            self._save_locked()
            return updated

    def quarantine_interrupted(self, *, now_ns: int | None = None) -> tuple[PendingRecord, ...]:
        """Move any RESERVED/ADMITTED record from a prior run to UNKNOWN on reopen."""
        now = perf_counter_ns() if now_ns is None else now_ns
        with self._lock:
            self._load_locked()
            quarantined: list[PendingRecord] = []
            for op_id, rec in list(self._records.items()):
                if rec.status in (EffectStatus.RESERVED, EffectStatus.ADMITTED):
                    updated = PendingRecord(
                        **{
                            **asdict(rec),
                            "status": EffectStatus.UNKNOWN,
                            "updated_ns": now,
                            "error_stage": "restart",
                            "error_code": "interrupted-before-reconciliation",
                        }
                    )
                    self._records[op_id] = updated
                    quarantined.append(updated)
            if quarantined:
                self._save_locked()
            return tuple(quarantined)

    def reconcile(
        self,
        operation_id: str,
        *,
        status: EffectStatus,
        external_ref: str = "",
        error_stage: str = "",
        error_code: str = "",
        now_ns: int | None = None,
    ) -> PendingRecord:
        """Reconcile an unresolved record using independent verification evidence."""
        if not isinstance(status, EffectStatus):
            raise TypeError("status must be an EffectStatus")
        if status in (EffectStatus.RESERVED, EffectStatus.ADMITTED):
            raise PendingStorageError("reconcile", "cannot-reopen-effect")
        if status == EffectStatus.VERIFIED and (type(external_ref) is not str or not external_ref.strip()):
            raise PendingStorageError("reconcile", "external-ref-required")

        now = perf_counter_ns() if now_ns is None else now_ns
        with self._lock:
            self._load_locked()
            rec = self._records.get(operation_id)
            if rec is None:
                raise PendingStorageError("reconcile", "missing-record")
            if rec.status not in _UNRESOLVED_STATUSES:
                raise PendingStorageError("reconcile", "already-terminal")
            updated = PendingRecord(
                **{
                    **asdict(rec),
                    "status": status,
                    "updated_ns": now,
                    "external_ref": external_ref.strip(),
                    "error_stage": error_stage.strip(),
                    "error_code": error_code.strip(),
                }
            )
            self._records[operation_id] = updated
            self._save_locked()
            return updated
