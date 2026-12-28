"""Offline v2 wire review against the documented schemas. No provider or input backend."""

import json
from pathlib import Path
import sys
from threading import Event

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from runtime.contracts import PendingRequest, ProposalBuffer, Verdict


def schemas():
    doc = (ROOT / "docs/planning/06_AGENT_INTELLIGENCE.md").read_text(encoding="utf-8")
    blocks = doc.split("## Schema", 1)[1].split("```json")[1:3]
    proposal, result = (json.loads(b.split("```", 1)[0]) for b in blocks)
    return proposal["properties"]["action"]["oneOf"], result["properties"]["kind"]["enum"]


def example(variant):
    """A protocol example with only document-local tokens, never a desktop target."""
    action = variant["properties"]
    kind = action["kind"]["const"]
    args = {}
    for name, rule in action["arguments"]["properties"].items():
        if "enum" in rule:
            args[name] = rule["enum"][0]
        elif rule.get("type") == "integer":
            args[name] = rule["minimum"]
        elif rule.get("type") == "array":
            args[name] = ["goal"]
        else:
            args[name] = name
    return json.dumps(dict(observation_id="review", goal_id="goal",
                           action=dict(kind=kind, arguments=args))).encode()


def review():
    variants, results = schemas()
    kinds = [item["properties"]["kind"]["const"] for item in variants]
    if sorted(kinds) != sorted(results) or len(set(kinds)) != 29 or len(kinds) != 29:
        raise RuntimeError("Proposal and result kinds differ")
    for variant in variants:
        wire = example(variant)
        kind = variant["properties"]["kind"]["const"]
        stopped = Event()
        request = PendingRequest("review-" + kind, "review", "goal", "predicate_id",
                                 lambda _, name, ref: ref == ("goal" if name == "goal_ids" else name),
                                 lambda: not stopped.is_set())
        stream = ProposalBuffer(request, version=2)
        # Even a fully parseable prefix has no finality on its own.
        if stream.feed(wire, complete=False) is not None:
            raise RuntimeError("Premature proposal")
        action = stream.feed(b"", complete=True)
        if action is None or action.kind != kind:
            raise RuntimeError("Complete proposal lost")
        truncated = ProposalBuffer(request, version=2)
        try:
            truncated.feed(wire[:-1], complete=True)
        except ValueError:
            pass
        else:
            raise RuntimeError("Truncated response accepted")
        # No operation is attempted. The only result here is a local denial.
        record = dict(operation_id=request.operation_id, kind=kind, status="BLOCKED",
                      receipt=None, evidence_ids=[], error=None)
        verdict = Verdict.validate(json.dumps(record).encode(), request=request, proposal=action,
                                   resolve={}.get)
        if verdict.status != "BLOCKED":
            raise RuntimeError("Denial was lost")
        record["status"] = "VERIFIED"
        try:
            Verdict.validate(json.dumps(record).encode(), request=request, proposal=action,
                             resolve={}.get)
        except ValueError:
            pass
        else:
            raise RuntimeError("Empty proof accepted")
    return len(kinds)


if __name__ == "__main__":
    count = review()
    print(f"PASS #47: {count} proposal/result pairs. No early results, truncation or empty proof accepted.")
    print("Offline protocol review only. No provider, desktop action or delivery attempted.")
