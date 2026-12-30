"""Single-flight last-moment admission gate and dispatcher (P06-T01 / #53).

Coordinates Policy, GrantStore, InterruptManager, WindowIndex, PendingEffects,
and last-moment target/focus/occlusion/integrity checks before delegating to an
InputPort. Defaults to DisabledInputPort — adds ZERO real SendInput or desktop
input authority until separately approved and integrated.
"""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from time import perf_counter_ns
from typing import Protocol

from runtime.contracts import ActionEnvelope
from runtime.grants import EffectBinding, GrantStore
from runtime.interrupt import InterruptManager
from runtime.policy import EffectClass, Policy, PolicyContext
from runtime.windows import OwnerKey, WindowIndex
from storage.pending import EffectStatus, PendingEffects, PendingStorageError


class DispatchStatus(str, Enum):
    BLOCKED = "blocked"
    CANCELLED = "cancelled"
    VERIFIED = "verified"
    FAILED = "failed"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class TargetCheck:
    """Fresh local observation taken immediately before input admission."""

    focus_owner: OwnerKey | None
    occluded: bool
    integrity_allowed: bool
    is_password: bool = False


@dataclass(frozen=True, slots=True)
class InputOutcome:
    """Result returned by an InputPort backend."""

    applied: bool
    external_ref: str = ""
    error_stage: str = ""
    error_code: str = ""
    uncertain: bool = False


@dataclass(frozen=True, slots=True)
class DispatchResult:
    """Immutable outcome of a single Dispatcher.commit call."""

    status: DispatchStatus
    reason: str
    operation_id: str
    admitted: bool = False
    external_ref: str = ""


class InputPort(Protocol):
    """Boundary for applying one verified operation (no default mutation)."""

    def apply(self, envelope: ActionEnvelope, binding: EffectBinding) -> InputOutcome: ...


class DisabledInputPort:
    """Default safe port: refuses every operation with zero physical input."""

    def apply(self, envelope: ActionEnvelope, binding: EffectBinding) -> InputOutcome:
        return InputOutcome(
            applied=False,
            error_stage="input_port",
            error_code="input-authority-disabled",
        )


class Dispatcher:
    """Serializes at most one verified operation through every P05 safety gate."""

    def __init__(
        self,
        *,
        index: WindowIndex,
        interrupts: InterruptManager,
        grants: GrantStore,
        pending: PendingEffects | None = None,
        input_port: InputPort | None = None,
    ) -> None:
        self._index = index
        self._interrupts = interrupts
        self._grants = grants
        self._pending = pending
        self._input_port: InputPort = input_port if input_port is not None else DisabledInputPort()
        self._flight_lock = threading.Lock()
        self._in_flight = False

    def _validate_target(
        self,
        binding: EffectBinding,
        control_id: str,
        check_target: Callable[[], TargetCheck],
    ) -> str | None:
        if not self._index.validate_control(
            control_id,
            expected_hwnd=binding.owner.hwnd,
            expected_pid=binding.owner.pid,
            expected_start_ms=binding.owner.process_start_ms,
            expected_observation_id=binding.observation_id,
            expected_revision=binding.target_revision,
        ):
            return "control_invalidated"

        snap = check_target()
        if not isinstance(snap, TargetCheck):
            return "invalid_target_check"
        if snap.is_password is True:
            return "password_field_blocked"
        if snap.focus_owner != binding.owner:
            return "focus_mismatch"
        if snap.occluded is not False:
            return "target_occluded"
        if snap.integrity_allowed is not True:
            return "integrity_blocked"
        return None

    def commit(
        self,
        envelope: ActionEnvelope,
        *,
        binding: EffectBinding,
        control_id: str,
        issued_epoch: int,
        context: PolicyContext,
        check_target: Callable[[], TargetCheck],
        grant_token: str | None = None,
        storage_consent: bool = False,
        now_ns: int | None = None,
    ) -> DispatchResult:
        """Validate all gates at the last responsible moment and apply at most once."""
        op_id = binding.operation_id if isinstance(binding, EffectBinding) else ""

        if not self._interrupts.check_reply_epoch(issued_epoch):
            return DispatchResult(DispatchStatus.CANCELLED, "stale_epoch", op_id)

        if not isinstance(envelope, ActionEnvelope) or not isinstance(binding, EffectBinding):
            return DispatchResult(DispatchStatus.BLOCKED, "invalid_envelope_or_binding", op_id)

        if envelope.operation_id != binding.operation_id or envelope.kind != binding.kind:
            return DispatchResult(DispatchStatus.BLOCKED, "binding_mismatch", op_id)

        if not self._interrupts.act_permitted():
            return DispatchResult(DispatchStatus.BLOCKED, "act_not_permitted", op_id)

        assessment = Policy.assess(envelope, context)
        if not assessment.permitted:
            return DispatchResult(DispatchStatus.BLOCKED, assessment.reason, op_id)

        with self._flight_lock:
            if self._in_flight:
                return DispatchResult(DispatchStatus.BLOCKED, "dispatch_busy", op_id)
            self._in_flight = True

        try:
            err = self._validate_target(binding, control_id, check_target)
            if err is not None:
                return DispatchResult(DispatchStatus.BLOCKED, err, op_id)

            is_consequential = assessment.effect == EffectClass.CONSEQUENTIAL
            if is_consequential:
                ok, reason = self._grants.consume(grant_token, binding, now_ns=now_ns)
                if not ok:
                    return DispatchResult(DispatchStatus.BLOCKED, reason, op_id)
                if self._pending is None:
                    return DispatchResult(DispatchStatus.BLOCKED, "pending_ledger_required", op_id)
                try:
                    self._pending.reserve(binding, storage_consent=storage_consent, now_ns=now_ns)
                except PendingStorageError as exc:
                    return DispatchResult(DispatchStatus.BLOCKED, exc.code, op_id)

            # Final last-responsible-moment re-checks immediately prior to admission.
            if not self._interrupts.check_reply_epoch(issued_epoch) or not self._interrupts.act_permitted():
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.CANCELLED,
                        error_stage="dispatch",
                        error_code="cancelled-before-admission",
                        now_ns=now_ns,
                    )
                return DispatchResult(DispatchStatus.CANCELLED, "cancelled_before_admission", op_id)

            err = self._validate_target(binding, control_id, check_target)
            if err is not None:
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.CANCELLED,
                        error_stage="dispatch",
                        error_code=err,
                        now_ns=now_ns,
                    )
                return DispatchResult(DispatchStatus.BLOCKED, err, op_id)

            if is_consequential and self._pending is not None:
                self._pending.mark_admitted(op_id, now_ns=now_ns or perf_counter_ns())

            if isinstance(self._input_port, DisabledInputPort):
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.CANCELLED,
                        error_stage="input_port",
                        error_code="input-authority-disabled",
                        now_ns=now_ns,
                    )
                return DispatchResult(DispatchStatus.BLOCKED, "input_authority_disabled", op_id)

            try:
                outcome = self._input_port.apply(envelope, binding)
            except Exception:  # noqa: BLE001 - uncertain outcome must quarantine
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.UNKNOWN,
                        error_stage="input_port",
                        error_code="exception-during-apply",
                        now_ns=now_ns,
                    )
                return DispatchResult(DispatchStatus.UNKNOWN, "exception_during_apply", op_id, admitted=True)

            if outcome.uncertain:
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.UNKNOWN,
                        error_stage=outcome.error_stage or "input_port",
                        error_code=outcome.error_code or "uncertain-outcome",
                        now_ns=now_ns,
                    )
                return DispatchResult(DispatchStatus.UNKNOWN, "uncertain_outcome", op_id, admitted=True)

            if not outcome.applied:
                if is_consequential and self._pending is not None:
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.FAILED,
                        error_stage=outcome.error_stage or "input_port",
                        error_code=outcome.error_code or "apply-failed",
                        now_ns=now_ns,
                    )
                return DispatchResult(
                    DispatchStatus.FAILED,
                    outcome.error_code or "apply_failed",
                    op_id,
                    admitted=True,
                )

            if is_consequential and self._pending is not None:
                if not outcome.external_ref.strip():
                    self._pending.reconcile(
                        op_id,
                        status=EffectStatus.UNKNOWN,
                        error_stage="reconcile",
                        error_code="missing-external-ref",
                        now_ns=now_ns,
                    )
                    return DispatchResult(
                        DispatchStatus.UNKNOWN,
                        "missing_external_ref",
                        op_id,
                        admitted=True,
                    )
                self._pending.reconcile(
                    op_id,
                    status=EffectStatus.VERIFIED,
                    external_ref=outcome.external_ref,
                    now_ns=now_ns,
                )
            return DispatchResult(
                DispatchStatus.VERIFIED,
                "applied",
                op_id,
                admitted=True,
                external_ref=outcome.external_ref,
            )
        finally:
            with self._flight_lock:
                self._in_flight = False
