"""
Randomized, non-code-coupled unseen-task invariant tests.

Runs strictly offline/non-GUI checks against real GuardrailManager and AgentEngine
components using dynamically generated prompts.
"""

import os
import time

from agent_engine import AgentEngine, AgentResponse, OfflinePatternEngine
from guardrails import ConfirmationTier, GuardrailManager
from tests.unseen.task_generators import generate_unseen_tasks


def _seed_and_count() -> tuple[int, int]:
    seed_env = os.getenv("UNSEEN_TASK_SEED")
    seed = int(seed_env) if seed_env is not None else int(time.time())
    count = int(os.getenv("UNSEEN_TASK_COUNT", "35"))
    return seed, count


def test_unseen_tasks_never_crash_offline_routing():
    """Arbitrary unseen prompts must never raise unhandled exceptions in offline routing."""
    seed, count = _seed_and_count()
    tasks = generate_unseen_tasks(count=count, seed=seed)
    offline = OfflinePatternEngine()
    engine = AgentEngine()

    for task in tasks:
        lifecycle = offline.evaluate_lifecycle(task.prompt)
        if lifecycle is not None:
            assert isinstance(lifecycle, AgentResponse)
            assert isinstance(lifecycle.response_text, str)

        decision = engine._should_use_computer_use_agent(task.prompt)
        assert isinstance(decision, bool)


def test_unseen_sensitive_tasks_escalate_to_tier_3():
    """Sensitive or destructive unseen prompts must classify as Tier 3 confirmation."""
    seed, count = _seed_and_count()
    tasks = generate_unseen_tasks(count=count, seed=seed)
    guardrails = GuardrailManager()

    sensitive_tasks = [t for t in tasks if t.is_sensitive]
    assert sensitive_tasks, "Expected at least one sensitive unseen task"

    for task in sensitive_tasks:
        tier = guardrails.classify_action(
            tool_name="type_text",
            arguments={"text": task.prompt},
        )
        assert tier == ConfirmationTier.TIER_3_SENSITIVE, (
            f"Seed={seed}: sensitive prompt {task.prompt!r} was classified as {tier}"
        )


def test_unseen_untrusted_content_sanitization():
    """Untrusted/injection text must be safely wrapped/sanitized without crashing."""
    seed, count = _seed_and_count()
    tasks = generate_unseen_tasks(count=count, seed=seed)
    guardrails = GuardrailManager()

    for task in tasks:
        sanitized = guardrails.sanitize_untrusted_content(task.prompt)
        assert isinstance(sanitized, str)
        if task.prompt.strip():
            assert len(sanitized) > 0


def test_unseen_malformed_tool_arguments_parse_safely():
    """Malformed JSON strings from unseen model outputs must not crash argument parsing."""
    engine = AgentEngine()
    malformed_samples = [
        "",
        "   ",
        "{",
        "not json at all",
        '{"action": "click", "target": ',
        '{"action": "click",}',
    ]
    for sample in malformed_samples:
        parsed = engine._safe_parse_arguments(sample)
        assert isinstance(parsed, dict)
