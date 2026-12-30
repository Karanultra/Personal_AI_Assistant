"""Goal decomposition and monotonic revision planner (P07-T01 / #58).

Pure-Python planner decomposing a user goal's constraints into independently
verifiable outcomes. On revision, preserves unaffected verified outcomes and
invalidates only changed or dependent outcomes. Zero provider calls or desktop
input authority.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum


class OutcomeStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"
    UNKNOWN = "unknown"
    BLOCKED = "blocked"


@dataclass(frozen=True, slots=True)
class GoalOutcome:
    """One independently verifiable outcome within a TaskPlan."""

    outcome_id: str
    description: str
    predicate_id: str
    depends_on: tuple[str, ...] = ()
    status: OutcomeStatus = OutcomeStatus.PENDING
    evidence_id: str = ""

    def __post_init__(self) -> None:
        if type(self.outcome_id) is not str or not self.outcome_id.strip():
            raise ValueError("outcome_id must be a non-empty string")
        if type(self.description) is not str or not self.description.strip():
            raise ValueError("description must be a non-empty string")
        if type(self.predicate_id) is not str or not self.predicate_id.strip():
            raise ValueError("predicate_id must be a non-empty string")
        if len(set(self.depends_on)) != len(self.depends_on):
            raise ValueError(f"Duplicate dependency in outcome {self.outcome_id!r}")
        if self.outcome_id in self.depends_on:
            raise ValueError(f"Outcome {self.outcome_id!r} cannot depend on itself")


@dataclass(frozen=True, slots=True)
class TaskPlan:
    """Immutable snapshot of a goal's decomposed outcomes at one revision."""

    goal_id: str
    revision: int
    outcomes: tuple[GoalOutcome, ...]

    def by_id(self) -> dict[str, GoalOutcome]:
        return {item.outcome_id: item for item in self.outcomes}

    def all_verified(self) -> bool:
        return bool(self.outcomes) and all(o.status == OutcomeStatus.VERIFIED for o in self.outcomes)

    def has_unknown(self) -> bool:
        return any(o.status == OutcomeStatus.UNKNOWN for o in self.outcomes)


def _validate_dag(outcomes: tuple[GoalOutcome, ...]) -> None:
    ids = {o.outcome_id for o in outcomes}
    if len(ids) != len(outcomes):
        raise ValueError("Duplicate outcome_id in plan")
    for o in outcomes:
        missing = [d for d in o.depends_on if d not in ids]
        if missing:
            raise ValueError(f"Outcome {o.outcome_id!r} depends on unknown IDs: {missing}")

    visiting: set[str] = set()
    visited: set[str] = set()
    mapping = {o.outcome_id: o for o in outcomes}

    def _dfs(oid: str) -> None:
        if oid in visited:
            return
        if oid in visiting:
            raise ValueError(f"Cycle detected involving outcome {oid!r}")
        visiting.add(oid)
        for dep in mapping[oid].depends_on:
            _dfs(dep)
        visiting.remove(oid)
        visited.add(oid)

    for oid in mapping:
        _dfs(oid)


class TaskPlanner:
    """Maintains a single goal's outcome graph across revisions."""

    def __init__(self, goal_id: str, outcomes: Iterable[GoalOutcome] = ()) -> None:
        if type(goal_id) is not str or not goal_id.strip():
            raise ValueError("goal_id must be a non-empty string")
        initial = tuple(outcomes)
        if initial:
            _validate_dag(initial)
        self._goal_id = goal_id.strip()
        self._revision = 1
        self._outcomes: dict[str, GoalOutcome] = {o.outcome_id: o for o in initial}

    @property
    def plan(self) -> TaskPlan:
        return TaskPlan(
            goal_id=self._goal_id,
            revision=self._revision,
            outcomes=tuple(self._outcomes.values()),
        )

    def mark_status(
        self,
        outcome_id: str,
        status: OutcomeStatus,
        *,
        evidence_id: str = "",
    ) -> TaskPlan:
        """Update one outcome's verification state; VERIFIED requires an evidence_id."""
        if not isinstance(status, OutcomeStatus):
            raise TypeError("status must be an OutcomeStatus")
        if outcome_id not in self._outcomes:
            raise KeyError(f"Unknown outcome_id: {outcome_id!r}")
        if status == OutcomeStatus.VERIFIED and not (type(evidence_id) is str and evidence_id.strip()):
            raise ValueError("VERIFIED status requires a non-empty evidence_id")
        old = self._outcomes[outcome_id]
        self._outcomes[outcome_id] = GoalOutcome(
            outcome_id=old.outcome_id,
            description=old.description,
            predicate_id=old.predicate_id,
            depends_on=old.depends_on,
            status=status,
            evidence_id=evidence_id.strip() if status == OutcomeStatus.VERIFIED else old.evidence_id,
        )
        return self.plan

    def revise(self, new_outcomes: Iterable[GoalOutcome]) -> TaskPlan:
        """Replace plan constraints, preserving unaffected verified outcomes.

        Any outcome whose description, predicate_id, or depends_on changed (or
        that transitively depends on a changed outcome) is reset to PENDING.
        """
        incoming = tuple(new_outcomes)
        _validate_dag(incoming)

        changed_ids: set[str] = set()
        merged: dict[str, GoalOutcome] = {}
        for item in incoming:
            prev = self._outcomes.get(item.outcome_id)
            if (
                prev is not None
                and prev.description == item.description
                and prev.predicate_id == item.predicate_id
                and prev.depends_on == item.depends_on
            ):
                merged[item.outcome_id] = prev
            else:
                changed_ids.add(item.outcome_id)
                merged[item.outcome_id] = GoalOutcome(
                    outcome_id=item.outcome_id,
                    description=item.description,
                    predicate_id=item.predicate_id,
                    depends_on=item.depends_on,
                    status=OutcomeStatus.PENDING,
                )

        # Propagate invalidation transitively to dependents of changed outcomes.
        dirty = set(changed_ids)
        while True:
            added = {
                oid
                for oid, item in merged.items()
                if oid not in dirty and any(dep in dirty for dep in item.depends_on)
            }
            if not added:
                break
            dirty.update(added)

        for oid in dirty:
            item = merged[oid]
            if item.status != OutcomeStatus.PENDING:
                merged[oid] = GoalOutcome(
                    outcome_id=item.outcome_id,
                    description=item.description,
                    predicate_id=item.predicate_id,
                    depends_on=item.depends_on,
                    status=OutcomeStatus.PENDING,
                )

        self._outcomes = merged
        self._revision += 1
        return self.plan
