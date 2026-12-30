"""Immutable in-memory evidence ledger compatible with runtime.contracts.Verdict (P06-T03 / #55)."""

from __future__ import annotations

import threading
from collections import OrderedDict

from runtime.contracts import Evidence

DEFAULT_MAX_ENTRIES = 1024


class EvidenceLedger:
    """Thread-safe bounded ledger mapping unique evidence IDs to Evidence records."""

    def __init__(self, *, max_entries: int = DEFAULT_MAX_ENTRIES) -> None:
        if type(max_entries) is not int or max_entries <= 0:
            raise ValueError("max_entries must be a positive integer")
        self._lock = threading.Lock()
        self._max_entries = max_entries
        self._entries: OrderedDict[str, Evidence] = OrderedDict()

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)

    def record(self, evidence_id: str, evidence: Evidence) -> str:
        """Record one immutable Evidence entry; rejects duplicate IDs."""
        if type(evidence_id) is not str or not evidence_id.strip():
            raise ValueError("evidence_id must be a non-empty string")
        if not isinstance(evidence, Evidence):
            raise TypeError("evidence must be a runtime.contracts.Evidence")
        key = evidence_id.strip()
        with self._lock:
            if key in self._entries:
                raise ValueError(f"Duplicate evidence_id: {key!r}")
            while len(self._entries) >= self._max_entries:
                self._entries.popitem(last=False)
            self._entries[key] = evidence
        return key

    def resolve(self, evidence_id: str) -> Evidence | None:
        """Resolve an evidence ID for Verdict.validate(..., resolve=ledger.resolve)."""
        if type(evidence_id) is not str or not evidence_id.strip():
            return None
        with self._lock:
            return self._entries.get(evidence_id.strip())

    def clear(self) -> int:
        """Remove all recorded entries."""
        with self._lock:
            count = len(self._entries)
            self._entries.clear()
            return count
