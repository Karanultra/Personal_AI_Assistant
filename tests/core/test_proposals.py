"""Wire-contract tests only. No desktop or automation backends."""

import json
from pathlib import Path

import pytest

from runtime.contracts import ActionEnvelope, MAX_PROPOSAL_BYTES, PendingRequest


def _schema():
    doc = Path(__file__).resolve().parents[2] / "docs/planning/06_AGENT_INTELLIGENCE.md"
    block = doc.read_text(encoding="utf-8").split("## Schema", 1)[1].split("```json", 1)[1]
    return json.loads(block.split("```", 1)[0])


def wire(kind="stop", **arguments):
    return json.dumps(dict(observation_id="observation", goal_id="goal",
                           action=dict(kind=kind, arguments=arguments))).encode()


def parse(payload, version=2, current=lambda: True, complete=True):
    request = PendingRequest("operation", "observation", "goal", "registered",
                             lambda kind, field, ref: ref == "registered", current)
    return ActionEnvelope.parse(payload, version=version, request=request, complete=complete)


def test_documented_variants_require_all_fields_and_reject_unknowns():
    schema = _schema()
    assert schema["title"] == f"Model proposal v{ActionEnvelope.version}"
    variants = schema["properties"]["action"]["oneOf"]
    assert len(variants) == 29
    for variant in variants:
        action = variant["properties"]
        kind = action["kind"]["const"]
        args = {}
        for name, rule in action["arguments"]["properties"].items():
            if "enum" in rule:
                args[name] = rule["enum"][0]
            elif rule.get("type") == "integer":
                args[name] = rule["minimum"]
            elif rule.get("type") == "array":
                args[name] = ["registered"]
            else:
                args[name] = "registered"
        result = parse(wire(kind, **args))
        assert result.kind == kind and result.version == 2
        assert result.operation_id == "operation"
        with pytest.raises(ValueError, match="incomplete"):
            parse(wire(kind, **args), complete=False)
        assert set(result.arguments) == set(args)
        with pytest.raises(TypeError):
            result.arguments["other"] = "x"
        with pytest.raises(ValueError):
            parse(wire(kind, **args, x=1))
        for name in action["arguments"]["required"]:
            rest = dict(args)
            rest.pop(name)
            with pytest.raises(ValueError):
                parse(wire(kind, **rest))
            if name.endswith("_id") or name == "goal_ids":
                rest[name] = ["registered", "unknown"] if name == "goal_ids" else "unknown"
                with pytest.raises(ValueError, match="reference"):
                    parse(wire(kind, **rest))


@pytest.mark.parametrize("version", [0, 1, 3, 2.0, "2", True, None])
def test_no_downgrade_or_coercion(version):
    with pytest.raises(ValueError):
        parse(wire(reason="done"), version)


@pytest.mark.parametrize("payload", [
    b"{}", b"\xff", b"[]" * MAX_PROPOSAL_BYTES, b"[" * 2000,
    wire(reason="x")[:-1], wire(reason="x") + b"{}",
    wire(reason="x").replace(b'"reason"', b'"reason": "first", "reason"'),
    wire(reason="x").replace(b'"reason"', b'"reason": NaN, "other"'),
    wire(reason="x").replace(b'"reason"', b'"reason": Infinity, "other"'),
    wire(reason="x").replace(b'"observation"', b'"older"'),
    wire(reason="x").replace(b'"goal"', b'"other"'),
    wire(reason="x").replace(b'"action"', b'"scope_epoch": 1, "action"'),
    wire(reason="x").replace(b'"kind"', b'"grant": true, "kind"'),
    wire(reason="\ud800"), wire(reason="x" * 301), wire(reason=""),
    wire("execute", path="unknown"), wire("point", target_id="registered", message=42),
    wire("click", target_id="registered", x=12, y=45),
    wire("scroll", target_id="registered", axis="vertical", steps=0),
    wire(reason="x").replace(b'"action"', b'"operation_id": "operation", "action"'),
    wire("press_key", target_id="registered", key="OTHER"),
    wire("type_text", target_id="registered", text="x" * 4097, mode="insert"),
    wire("complete_task", goal_ids=["registered"] * 2), wire("complete_task", goal_ids=[]),
    *[wire("wait", predicate_id="registered", maximum_ms=v) for v in [0, 5001, 2.0, "2", True]],
])
def test_reject_invalid_proposals(payload):
    with pytest.raises(ValueError):
        parse(payload)


def test_no_body_in_error_or_representation():
    assert "private-content" not in repr(parse(wire(reason="private-content")))
    with pytest.raises(ValueError) as error:
        parse(wire(reason="private-content", grant=True))
    assert "private-content" not in str(error.value)


def test_cancellation_during_validation():
    status = iter((True, False))
    with pytest.raises(ValueError, match="Inactive"):
        parse(wire("verify", predicate_id="registered"), current=lambda: next(status))
