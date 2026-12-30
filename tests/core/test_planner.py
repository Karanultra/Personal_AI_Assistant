"""Cross-platform unit tests for P07-T01 TaskPlanner and ActionGenerator."""

import pytest

from runtime.generate import ActionGenerator
from runtime.planner import GoalOutcome, OutcomeStatus, TaskPlanner


def test_revise_preserves_unaffected_verified_and_invalidates_dependents():
    planner = TaskPlanner(
        "goal-1",
        (
            GoalOutcome("calc", "Compute 1250 x 48", "p-calc"),
            GoalOutcome("draft", "Draft summary", "p-draft"),
            GoalOutcome("insert", "Insert result into doc", "p-ins", depends_on=("calc",)),
        ),
    )
    planner.mark_status("calc", OutcomeStatus.VERIFIED, evidence_id="ev-calc")
    planner.mark_status("draft", OutcomeStatus.VERIFIED, evidence_id="ev-draft")
    planner.mark_status("insert", OutcomeStatus.VERIFIED, evidence_id="ev-ins")

    # Revise calc constraint; draft stays verified, calc and dependent insert reset.
    revised = planner.revise((
        GoalOutcome("calc", "Compute 1250 x 49", "p-calc"),
        GoalOutcome("draft", "Draft summary", "p-draft"),
        GoalOutcome("insert", "Insert result into doc", "p-ins", depends_on=("calc",)),
    ))
    assert revised.revision == 2
    by_id = revised.by_id()
    assert by_id["draft"].status == OutcomeStatus.VERIFIED
    assert by_id["calc"].status == OutcomeStatus.PENDING
    assert by_id["insert"].status == OutcomeStatus.PENDING


def test_dag_validation_rejects_cycles_and_missing_deps():
    with pytest.raises(ValueError):
        TaskPlanner(
            "g",
            (
                GoalOutcome("a", "A", "p-a", depends_on=("b",)),
                GoalOutcome("b", "B", "p-b", depends_on=("a",)),
            ),
        )
    with pytest.raises(ValueError):
        TaskPlanner("g", (GoalOutcome("a", "A", "p-a", depends_on=("missing",)),))


def test_action_generator_proposes_single_step_and_blocks_unknown():
    planner = TaskPlanner(
        "goal-2",
        (
            GoalOutcome("s1", "Open file", "p1"),
            GoalOutcome("s2", "Edit file", "p2", depends_on=("s1",)),
        ),
    )
    step, reason = ActionGenerator.next(planner.plan, issued_epoch=3, epoch_current=True)
    assert reason == "eligible"
    assert step is not None and step.outcome_id == "s1"
    assert step.plan_revision == 1
    assert step.issued_epoch == 3

    # Revoked epoch blocks proposal.
    assert ActionGenerator.next(planner.plan, issued_epoch=3, epoch_current=False) == (None, "epoch_revoked")

    # Unknown unresolved outcome halts all further proposals fail-closed.
    planner.mark_status("s1", OutcomeStatus.UNKNOWN)
    assert ActionGenerator.next(planner.plan, issued_epoch=3, epoch_current=True) == (
        None,
        "unresolved_unknown_outcome",
    )

    # Once reconciled VERIFIED, s2 becomes eligible.
    planner.mark_status("s1", OutcomeStatus.VERIFIED, evidence_id="ev-1")
    step2, reason2 = ActionGenerator.next(planner.plan, issued_epoch=3, epoch_current=True)
    assert reason2 == "eligible"
    assert step2 is not None and step2.outcome_id == "s2"

    planner.mark_status("s2", OutcomeStatus.VERIFIED, evidence_id="ev-2")
    assert ActionGenerator.next(planner.plan, issued_epoch=3, epoch_current=True) == (None, "goal_complete")
