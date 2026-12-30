"""Single-step eligible action selector (P07-T01 / #58).

Selects at most one eligible outcome for the next step, bound to the active
plan revision and epoch. Fails closed when the session is inactive or any
outcome is quarantined in UNKNOWN. Zero provider calls or desktop input.
"""

from __future__ import annotations

from dataclasses import dataclass

from runtime.planner import OutcomeStatus, TaskPlan


@dataclass(frozen=True, slots=True)
class StepCandidate:
    """One eligible outcome proposed for execution or read-only guidance."""

    goal_id: str
    plan_revision: int
    issued_epoch: int
    outcome_id: str
    predicate_id: str
    description: str


class ActionGenerator:
    """Proposes at most one eligible next step from a validated TaskPlan."""

    @staticmethod
    def next(
        plan: TaskPlan,
        *,
        issued_epoch: int,
        epoch_current: bool,
    ) -> tuple[StepCandidate | None, str]:
        """Return the single next eligible outcome whose dependencies are VERIFIED."""
        if not isinstance(plan, TaskPlan):
            return None, "invalid_plan"
        if epoch_current is not True or type(issued_epoch) is not int:
            return None, "epoch_revoked"
        if not plan.outcomes:
            return None, "empty_plan"
        if plan.has_unknown():
            return None, "unresolved_unknown_outcome"
        if plan.all_verified():
            return None, "goal_complete"

        mapping = plan.by_id()
        for item in plan.outcomes:
            if item.status != OutcomeStatus.PENDING:
                continue
            if all(mapping[dep].status == OutcomeStatus.VERIFIED for dep in item.depends_on):
                return (
                    StepCandidate(
                        goal_id=plan.goal_id,
                        plan_revision=plan.revision,
                        issued_epoch=issued_epoch,
                        outcome_id=item.outcome_id,
                        predicate_id=item.predicate_id,
                        description=item.description,
                    ),
                    "eligible",
                )
        return None, "no_eligible_outcome"
