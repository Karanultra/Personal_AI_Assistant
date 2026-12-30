"""Mandatory fail-closed local policy gate (P05-T01 / #48).

Evaluates inert runtime.contracts.ActionEnvelope proposals against explicit
local mode, scope, freshness, consequence, shortcut-equivalent, budget, and
review-grant state. Adds zero desktop input authority and imports no legacy,
COM, Qt, network, or provider code.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum

from runtime.contracts import ActionEnvelope

DEFAULT_MUTATION_BUDGET = 40
DEFAULT_TASK_BUDGET_SECONDS = 600.0


class Mode(str, Enum):
    IDLE = "idle"
    GUIDE = "guide"
    ACT = "act"


class EffectClass(str, Enum):
    READ_ONLY = "read_only"
    REVERSIBLE = "reversible"
    CONSEQUENTIAL = "consequential"
    BLOCKED = "blocked"


_EFFECT_RANK = {
    EffectClass.READ_ONLY: 0,
    EffectClass.REVERSIBLE: 1,
    EffectClass.CONSEQUENTIAL: 2,
    EffectClass.BLOCKED: 3,
}


class PolicyDecisionKind(str, Enum):
    ALLOW_READ_ONLY = "allow_read_only"
    ALLOW_IN_ACT = "allow_in_act"
    ALLOW_WITH_GRANT = "allow_with_grant"
    REQUIRE_ACT_MODE = "require_act_mode"
    REQUIRE_REVIEW = "require_review"
    DENY = "deny"


# Always read-only action kinds matching runtime.contracts._NO_INPUT.
READ_ONLY_KINDS = frozenset({
    "point",
    "wait",
    "verify",
    "request_confirmation",
    "complete_task",
    "stop",
    "inspect_screen",
    "find_element",
    "clarify",
})

# Base reversible action kinds when target consequence does not elevate them.
REVERSIBLE_KINDS = frozenset({
    "move_pointer",
    "select_text",
    "scroll",
    "open_application",
    "switch_window",
    "manage_window",
    "navigate",
    "click",
    "double_click",
    "right_click",
    "type_text",
    "drag_and_drop",
})

# Keys whose default effect can submit, confirm, or delete content.
_CONSEQUENTIAL_KEYS = frozenset({"ENTER", "DELETE", "BACKSPACE"})
_REVERSIBLE_KEYS = frozenset({
    "TAB",
    "ESCAPE",
    "LEFT",
    "RIGHT",
    "UP",
    "DOWN",
    "HOME",
    "END",
    "PAGEUP",
    "PAGEDOWN",
})

# Explicit shortcut allow/classification table. Any unknown chord is BLOCKED.
_HOTKEY_EFFECTS: dict[str, EffectClass] = {
    # Reversible navigation/selection chords.
    "ctrl+a": EffectClass.REVERSIBLE,
    "ctrl+z": EffectClass.REVERSIBLE,
    "ctrl+y": EffectClass.REVERSIBLE,
    "ctrl+f": EffectClass.REVERSIBLE,
    "ctrl+tab": EffectClass.REVERSIBLE,
    "ctrl+shift+tab": EffectClass.REVERSIBLE,
    # Shortcut equivalents of consequential effects.
    "alt+f4": EffectClass.CONSEQUENTIAL,
    "ctrl+w": EffectClass.CONSEQUENTIAL,
    "ctrl+f4": EffectClass.CONSEQUENTIAL,
    "ctrl+enter": EffectClass.CONSEQUENTIAL,
    "shift+enter": EffectClass.CONSEQUENTIAL,
    "ctrl+s": EffectClass.CONSEQUENTIAL,
    "ctrl+shift+s": EffectClass.CONSEQUENTIAL,
    "ctrl+c": EffectClass.CONSEQUENTIAL,
    "ctrl+x": EffectClass.CONSEQUENTIAL,
    "ctrl+v": EffectClass.CONSEQUENTIAL,
    "ctrl+shift+v": EffectClass.CONSEQUENTIAL,
    # Permanent-delete, shell, lock, or privileged chords.
    "shift+delete": EffectClass.BLOCKED,
    "shift+del": EffectClass.BLOCKED,
    "win+r": EffectClass.BLOCKED,
    "win+x": EffectClass.BLOCKED,
    "win+l": EffectClass.BLOCKED,
    "ctrl+alt+del": EffectClass.BLOCKED,
    "ctrl+alt+delete": EffectClass.BLOCKED,
    "ctrl+shift+esc": EffectClass.BLOCKED,
}

_FILE_OP_EFFECTS: dict[str, EffectClass] = {
    "search": EffectClass.READ_ONLY,
    "open": EffectClass.REVERSIBLE,
    "create_file": EffectClass.REVERSIBLE,
    "create_folder": EffectClass.REVERSIBLE,
    "rename": EffectClass.CONSEQUENTIAL,
    "copy": EffectClass.CONSEQUENTIAL,
    "move": EffectClass.CONSEQUENTIAL,
    "save": EffectClass.CONSEQUENTIAL,
    "recycle": EffectClass.CONSEQUENTIAL,
}

_TAB_OP_EFFECTS: dict[str, EffectClass] = {
    "open": EffectClass.REVERSIBLE,
    "switch": EffectClass.REVERSIBLE,
    "close": EffectClass.CONSEQUENTIAL,
}

_SYSTEM_OP_EFFECTS: dict[str, EffectClass] = {
    "inspect": EffectClass.READ_ONLY,
    "set_volume": EffectClass.REVERSIBLE,
    "set_brightness": EffectClass.REVERSIBLE,
}

_CLIPBOARD_OPS = frozenset({"copy", "cut", "paste"})
_TRANSFER_DIRS = frozenset({"upload", "download"})


def normalize_chord(chord_id: str) -> str:
    """Normalize a hotkey chord string for deterministic classification."""
    parts = [p.strip().lower() for p in chord_id.split("+") if p.strip()]
    if not parts:
        return ""
    modifiers = sorted({p for p in parts if p in {"ctrl", "alt", "shift", "win"}})
    non_mods = [p for p in parts if p not in {"ctrl", "alt", "shift", "win"}]
    return "+".join(modifiers + non_mods)


def _max_effect(base: EffectClass, elevated: EffectClass | None) -> EffectClass:
    if elevated is None:
        return base
    return elevated if _EFFECT_RANK[elevated] > _EFFECT_RANK[base] else base


@dataclass(frozen=True, slots=True)
class PolicyContext:
    """Trusted local runtime state supplied by the controller, never by a model."""

    mode: Mode
    stop_active: bool = False
    live_healthy: bool = False
    scope_valid: bool = False
    fresh_evidence: bool = False
    target_is_password: bool = False
    protected_desktop: bool = False
    target_consequence: EffectClass | None = None
    reviewed_grant_valid: bool = False
    mutations_used: int = 0
    mutation_budget: int = DEFAULT_MUTATION_BUDGET
    elapsed_seconds: float = 0.0
    task_budget_seconds: float = DEFAULT_TASK_BUDGET_SECONDS


@dataclass(frozen=True, slots=True)
class PolicyAssessment:
    """Immutable decision produced by Policy.assess before any dispatch."""

    decision: PolicyDecisionKind
    effect: EffectClass
    reason: str
    requires_review: bool

    @property
    def permitted(self) -> bool:
        return self.decision in (
            PolicyDecisionKind.ALLOW_READ_ONLY,
            PolicyDecisionKind.ALLOW_IN_ACT,
            PolicyDecisionKind.ALLOW_WITH_GRANT,
        )


def _classify_base(envelope: ActionEnvelope) -> tuple[EffectClass, str]:
    kind = envelope.kind
    args = envelope.arguments

    if kind in READ_ONLY_KINDS:
        return EffectClass.READ_ONLY, "read_only_action"
    if kind in REVERSIBLE_KINDS:
        return EffectClass.REVERSIBLE, "reversible_action"
    if kind == "press_key":
        key = args.get("key")
        if key in _REVERSIBLE_KEYS:
            return EffectClass.REVERSIBLE, f"reversible_key:{key}"
        if key in _CONSEQUENTIAL_KEYS:
            return EffectClass.CONSEQUENTIAL, f"consequential_key:{key}"
        return EffectClass.BLOCKED, "unknown_key"
    if kind == "hotkey":
        raw = args.get("chord_id")
        if type(raw) is not str:
            return EffectClass.BLOCKED, "invalid_hotkey"
        chord = normalize_chord(raw)
        effect = _HOTKEY_EFFECTS.get(chord)
        if effect is None:
            return EffectClass.BLOCKED, f"unknown_hotkey:{chord}"
        return effect, f"hotkey:{chord}"
    if kind == "clipboard":
        op = args.get("operation")
        if op in _CLIPBOARD_OPS:
            return EffectClass.CONSEQUENTIAL, f"clipboard:{op}"
        return EffectClass.BLOCKED, "unknown_clipboard_operation"
    if kind == "close_application":
        return EffectClass.CONSEQUENTIAL, "close_application"
    if kind == "manage_tab":
        op = args.get("operation")
        effect = _TAB_OP_EFFECTS.get(op) if type(op) is str else None
        if effect is None:
            return EffectClass.BLOCKED, "unknown_tab_operation"
        return effect, f"manage_tab:{op}"
    if kind == "manage_file":
        op = args.get("operation")
        effect = _FILE_OP_EFFECTS.get(op) if type(op) is str else None
        if effect is None:
            return EffectClass.BLOCKED, "unknown_file_operation"
        return effect, f"manage_file:{op}"
    if kind == "transfer_file":
        direction = args.get("direction")
        if direction in _TRANSFER_DIRS:
            return EffectClass.CONSEQUENTIAL, f"transfer_file:{direction}"
        return EffectClass.BLOCKED, "unknown_transfer_direction"
    if kind == "system_control":
        op = args.get("operation")
        effect = _SYSTEM_OP_EFFECTS.get(op) if type(op) is str else None
        if effect is None:
            return EffectClass.BLOCKED, "unknown_system_operation"
        return effect, f"system_control:{op}"

    return EffectClass.BLOCKED, f"unknown_action:{kind}"


class Policy:
    """Single mandatory fail-closed assessment gate for ActionEnvelope proposals."""

    @staticmethod
    def assess(envelope: object, context: PolicyContext) -> PolicyAssessment:
        """Assess a single proposal against local authority state.

        Non-ActionEnvelope inputs (raw dicts, legacy tool names, strings) are
        unconditionally denied as BLOCKED. Model-provided fields can never
        substitute for context.reviewed_grant_valid.
        """
        if not isinstance(envelope, ActionEnvelope):
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="non_envelope_proposal_rejected",
                requires_review=False,
            )

        if not isinstance(context, PolicyContext) or not isinstance(context.mode, Mode):
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="invalid_policy_context",
                requires_review=False,
            )

        # Always permit an explicit stop signal so emergency shutdown is never blocked.
        if envelope.kind == "stop":
            return PolicyAssessment(
                decision=PolicyDecisionKind.ALLOW_READ_ONLY,
                effect=EffectClass.READ_ONLY,
                reason="stop_always_allowed",
                requires_review=False,
            )

        if context.stop_active:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="stop_active",
                requires_review=False,
            )

        if context.protected_desktop:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="protected_desktop",
                requires_review=False,
            )

        base_effect, base_reason = _classify_base(envelope)
        if context.target_consequence is not None and not isinstance(context.target_consequence, EffectClass):
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="invalid_target_consequence",
                requires_review=False,
            )
        # Target consequence elevation is strictly monotonic.
        effect = _max_effect(base_effect, context.target_consequence)

        if effect == EffectClass.BLOCKED:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason=base_reason,
                requires_review=False,
            )

        if effect == EffectClass.READ_ONLY:
            if context.target_is_password and envelope.kind in {"point", "verify", "inspect_screen"}:
                return PolicyAssessment(
                    decision=PolicyDecisionKind.DENY,
                    effect=EffectClass.BLOCKED,
                    reason="password_field_blocked",
                    requires_review=False,
                )
            return PolicyAssessment(
                decision=PolicyDecisionKind.ALLOW_READ_ONLY,
                effect=EffectClass.READ_ONLY,
                reason=base_reason,
                requires_review=False,
            )

        # All mutating actions (REVERSIBLE or CONSEQUENTIAL) require strict preconditions.
        if context.target_is_password:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=EffectClass.BLOCKED,
                reason="password_field_blocked",
                requires_review=False,
            )

        if context.mode != Mode.ACT:
            return PolicyAssessment(
                decision=PolicyDecisionKind.REQUIRE_ACT_MODE,
                effect=effect,
                reason=f"mode_{context.mode.value}_forbids_mutation",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if not context.live_healthy:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=effect,
                reason="live_route_unhealthy",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if not context.scope_valid:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=effect,
                reason="scope_invalid",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if not context.fresh_evidence:
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=effect,
                reason="stale_evidence",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if (
            type(context.mutations_used) is not int
            or type(context.mutation_budget) is not int
            or context.mutations_used < 0
            or context.mutation_budget <= 0
            or context.mutations_used >= context.mutation_budget
        ):
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=effect,
                reason="mutation_budget_exhausted",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if (
            type(context.elapsed_seconds) not in (int, float)
            or type(context.task_budget_seconds) not in (int, float)
            or not math.isfinite(context.elapsed_seconds)
            or not math.isfinite(context.task_budget_seconds)
            or context.elapsed_seconds < 0
            or context.task_budget_seconds <= 0
            or context.elapsed_seconds >= context.task_budget_seconds
        ):
            return PolicyAssessment(
                decision=PolicyDecisionKind.DENY,
                effect=effect,
                reason="task_budget_exhausted",
                requires_review=effect == EffectClass.CONSEQUENTIAL,
            )

        if effect == EffectClass.CONSEQUENTIAL:
            if context.reviewed_grant_valid is True:
                return PolicyAssessment(
                    decision=PolicyDecisionKind.ALLOW_WITH_GRANT,
                    effect=EffectClass.CONSEQUENTIAL,
                    reason=f"grant_verified:{base_reason}",
                    requires_review=True,
                )
            return PolicyAssessment(
                decision=PolicyDecisionKind.REQUIRE_REVIEW,
                effect=EffectClass.CONSEQUENTIAL,
                reason=f"review_required:{base_reason}",
                requires_review=True,
            )

        return PolicyAssessment(
            decision=PolicyDecisionKind.ALLOW_IN_ACT,
            effect=EffectClass.REVERSIBLE,
            reason=base_reason,
            requires_review=False,
        )
