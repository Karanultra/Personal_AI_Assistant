"""Strict, inert model proposals. No dispatch, authorization or provider calls."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
import json
from time import perf_counter_ns
from types import MappingProxyType
from typing import Annotated, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model


MAX_PROPOSAL_BYTES = 32 * 1024
Id = Annotated[str, Field(min_length=1, max_length=160)]
Goals = Annotated[list[Id], Field(min_length=1, max_length=40)]


class _Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", frozen=True, hide_input_in_errors=True)


class _Action(_Strict):
    kind: str
    arguments: dict[str, object]


class _Proposal(_Strict):
    observation_id: Id
    goal_id: Id
    action: _Action


# Model proposal v2 in docs/planning/06_AGENT_INTELLIGENCE.md. All fields
# are required. The discriminator chooses exactly one closed argument model.
_FIELDS = {
    "point": dict(
        target_id=Id,
        message=Annotated[str, Field(min_length=1, max_length=300)],
    ),
    "click": dict(target_id=Id),
    "double_click": dict(target_id=Id),
    "right_click": dict(target_id=Id),
    "type_text": dict(
        target_id=Id,
        text=Annotated[str, Field(max_length=4096)],
        mode=Literal["insert", "replace_selection"],
    ),
    "scroll": dict(
        target_id=Id,
        axis=Literal["vertical", "horizontal"],
        steps=Annotated[int, Field(ge=-10, le=10)],
    ),
    "press_key": dict(
        target_id=Id,
        key=Literal["TAB", "ENTER", "ESCAPE", "BACKSPACE", "DELETE", "LEFT", "RIGHT",
                    "UP", "DOWN", "HOME", "END", "PAGEUP", "PAGEDOWN"],
    ),
    "hotkey": dict(
        target_id=Id,
        chord_id=Annotated[str, Field(min_length=1, max_length=60)],
    ),
    "drag_and_drop": dict(
        source_id=Id,
        destination_id=Id,
        duration_ms=Annotated[int, Field(ge=100, le=2000)],
    ),
    "open_application": dict(
        application_id=Annotated[str, Field(min_length=1, max_length=100)],
    ),
    "switch_window": dict(window_id=Id),
    "wait": dict(predicate_id=Id, maximum_ms=Annotated[int, Field(ge=1, le=5000)]),
    "verify": dict(predicate_id=Id),
    "request_confirmation": dict(candidate_id=Id),
    "complete_task": dict(goal_ids=Goals),
    "stop": dict(reason=Annotated[str, Field(min_length=1, max_length=300)]),
    "move_pointer": dict(target_id=Id),
    "select_text": dict(target_id=Id, range_id=Id),
    "clipboard": dict(
        operation=Literal["copy", "cut", "paste"],
        target_id=Id,
        transfer_id=Id,
    ),
    "close_application": dict(application_id=Id, window_id=Id),
    "manage_window": dict(
        window_id=Id,
        operation=Literal["minimize", "maximize", "restore", "move", "resize"],
        layout_id=Id,
    ),
    "manage_tab": dict(
        operation=Literal["open", "switch", "close"],
        context_id=Id,
        subject_id=Id,
    ),
    "inspect_screen": dict(scope_id=Id),
    "find_element": dict(scope_id=Id, query_id=Id),
    "clarify": dict(question_id=Id),
    "manage_file": dict(
        operation=Literal["search", "open", "create_file", "create_folder", "rename",
                          "copy", "move", "save", "recycle"],
        item_id=Id,
        plan_id=Id,
    ),
    "navigate": dict(tab_id=Id, destination_id=Id),
    "transfer_file": dict(
        direction=Literal["upload", "download"],
        item_id=Id,
        endpoint_id=Id,
    ),
    "system_control": dict(
        control_id=Id,
        operation=Literal["inspect", "set_volume", "set_brightness"],
        request_id=Id,
    ),
}
_ARGUMENTS = {
    kind: create_model(kind, __base__=_Strict, **{k: (v, ...) for k, v in fields.items()})
    for kind, fields in _FIELDS.items()
}


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON member")
    return result


def _reject_number(_):
    raise ValueError("Only JSON integers are supported")


def _decode(payload: bytes):
    if type(payload) is not bytes or not 0 < len(payload) <= MAX_PROPOSAL_BYTES:
        raise ValueError("Invalid record size")
    data = json.loads(payload.decode("utf-8"), object_pairs_hook=_object,
                      parse_constant=_reject_number, parse_float=_reject_number)
    # Reject lone escaped surrogates, including in object keys.
    json.dumps(data, ensure_ascii=False).encode("utf-8")
    return data


@dataclass(frozen=True, slots=True)
class PendingRequest:
    """Controller state, never accepted on the model wire.

    current checks expiry, instruction, cancellation, owner, scope, target
    and layout revisions. known resolves typed IDs in this request only.
    Neither can substitute the latest captured frame for model awareness.
    """

    operation_id: str
    observation_id: str
    goal_id: str
    predicate_id: str
    known: Callable[[str, str, str], bool] = field(repr=False)
    current: Callable[[], bool] = field(repr=False)
    issued_ns: int = field(default_factory=perf_counter_ns, init=False)

    def __post_init__(self):
        if any(type(v) is not str or not v.strip() or len(v) > 160
               for v in (self.operation_id, self.observation_id, self.goal_id, self.predicate_id)):
            raise ValueError("Invalid pending request")

    def check(self) -> None:
        if self.current() is not True:
            raise ValueError("Inactive request")


@dataclass(frozen=True, slots=True)
class ActionEnvelope:
    """A suggestion only. Version and reference authority come from the controller."""

    version: ClassVar[int] = 2
    observation_id: str
    goal_id: str
    kind: str
    arguments: Mapping[str, str | int | tuple[str, ...]] = field(repr=False)
    operation_id: str

    @classmethod
    def parse(cls, payload: bytes, *, version: int, complete: bool,
              request: PendingRequest) -> ActionEnvelope:
        """Only the adapter can signal a clean end of output, outside the JSON."""
        if type(version) is not int or version != cls.version or complete is not True:
            raise ValueError("Unsupported version or incomplete response")
        request.check()
        try:
            proposal = _Proposal.model_validate(_decode(payload))
            kind = proposal.action.kind
            args = _ARGUMENTS[kind].model_validate(proposal.action.arguments).model_dump()
        except (ValueError, RecursionError, KeyError):
            # Never echo provider data or nested validation errors.
            raise ValueError("Invalid proposal") from None
        if kind == "scroll" and args["steps"] == 0:
            raise ValueError("Empty scroll")
        if "goal_ids" in args:
            goals = tuple(args["goal_ids"])
            if len(set(goals)) != len(goals):
                raise ValueError("Repeated goal")
            args["goal_ids"] = goals
        action = cls(proposal.observation_id, proposal.goal_id, kind, MappingProxyType(args),
                     request.operation_id)
        action.check_references(request)
        return action

    def check_references(self, request: PendingRequest) -> None:
        if (self.observation_id != request.observation_id or self.goal_id != request.goal_id
                or self.operation_id != request.operation_id):
            raise ValueError("Proposal outside pending request")
        if self.arguments.get("predicate_id", request.predicate_id) != request.predicate_id:
            raise ValueError("Unknown proposal reference")
        for name, value in self.arguments.items():
            if name.endswith("_id") or name == "goal_ids":
                refs = value if name == "goal_ids" else (value,)
                if any(not ref.strip() or request.known(self.kind, name, ref) is not True for ref in refs):
                    raise ValueError("Unknown proposal reference")
        request.check()



class ProposalBuffer:
    """A bounded single-response receiver. No lookup or parse on a fragment."""

    def __init__(self, request: PendingRequest, *, version: int):
        self._request = request
        self._version = version
        self._data = bytearray()
        self._closed = False

    def cancel(self) -> None:
        self._closed = True
        self._data.clear()

    def feed(self, chunk: bytes, *, complete: bool) -> ActionEnvelope | None:
        """Only signal complete on normal provider termination. Cancel on disconnect."""
        if self._closed:
            raise ValueError("Response closed")
        try:
            self._request.check()
            if (type(chunk) is not bytes or type(complete) is not bool
                    or len(chunk) + len(self._data) > MAX_PROPOSAL_BYTES):
                raise ValueError("Invalid response fragment")
            self._data.extend(chunk)
            if not complete:
                return None
            payload = bytes(self._data)
        except Exception:
            self.cancel()
            raise
        self.cancel()
        return ActionEnvelope.parse(payload, version=self._version, request=self._request, complete=True)


class Receipt(_Strict):
    backend: Literal["UIA", "SENDINPUT", "BROWSER", "LAUNCH", "LOCAL_CONTROL", "WINDOW",
                     "CLIPBOARD", "FILE", "SYSTEM", "OBSERVATION"]
    admitted_ns: int = Field(ge=0, le=9007199254740991)
    completed_ns: Annotated[int, Field(ge=0)] | None
    events_sent: int = Field(ge=0, le=8192)


class LocalError(_Strict):
    stage: str = Field(min_length=1, max_length=80)
    code: str = Field(min_length=1, max_length=80)
    raw_message: str = Field(max_length=4096, repr=False)


Status = Literal["VERIFIED", "FAILED", "BLOCKED", "CANCELLED", "UNKNOWN"]


class _Result(_Strict):
    operation_id: Id
    kind: str
    status: Status
    receipt: Receipt | None
    evidence_ids: list[Id] = Field(max_length=40)
    error: LocalError | None


@dataclass(frozen=True, slots=True)
class Evidence:
    """Local resolver output only. The resolver verifies current identity and comparison."""

    operation_id: str
    kind: str
    predicate_id: str
    channel: str
    source_ns: int
    matched: bool


# Every other kind requires a completed delivery with at least one event.
_NO_INPUT = frozenset({
    "point", "wait", "verify", "request_confirmation", "complete_task", "stop",
    "inspect_screen", "find_element", "clarify",
})


@dataclass(frozen=True, slots=True)
class Verdict:
    """Local result validation. Provider output never enters this channel."""

    operation_id: str
    kind: str
    status: Status
    receipt: Receipt | None
    evidence_ids: tuple[str, ...]
    error: LocalError | None = field(repr=False)

    @classmethod
    def validate(cls, payload: bytes, *, request: PendingRequest, proposal: ActionEnvelope,
                 resolve: Callable[[str], Evidence | None]) -> Verdict:
        """Validate a controller-authored record using its independent evidence ledger.

        resolve must withhold stale, foreign or superseded evidence and use
        original observation time. A transport acknowledgement is not proof.
        """
        request.check()
        try:
            result = _Result.model_validate(_decode(payload))
        except (ValueError, RecursionError):
            raise ValueError("Invalid local result") from None
        kind, status = result.kind, result.status
        if (kind not in _ARGUMENTS or kind != proposal.kind
                or request.operation_id != result.operation_id):
            raise ValueError("Unexpected result binding")
        proposal.check_references(request)
        ids = tuple(result.evidence_ids)
        if len(set(ids)) != len(ids) or any(not ref.strip() for ref in ids):
            raise ValueError("Invalid evidence references")
        receipt = result.receipt
        after = request.issued_ns
        now = perf_counter_ns()
        if receipt is not None:
            end = receipt.completed_ns
            if (not after <= receipt.admitted_ns <= now
                    or (end is not None and not receipt.admitted_ns <= end <= now)):
                raise ValueError("Invalid receipt timing")
            if end is None and status != "UNKNOWN":
                raise ValueError("Unresolved delivery")
            after = end if end is not None else receipt.admitted_ns
        if status == "VERIFIED":
            if not ids or result.error is not None:
                raise ValueError("Verification requires evidence and no error")
            read_only = (kind in _NO_INPUT
                         or (kind == "manage_file" and proposal.arguments["operation"] == "search")
                         or (kind == "system_control" and proposal.arguments["operation"] == "inspect"))
            if not read_only and (receipt is None or receipt.events_sent == 0
                                  or receipt.backend in ("OBSERVATION", "LOCAL_CONTROL")):
                raise ValueError("Missing delivery")
        for ref in ids:
            proof = resolve(ref)
            if (not isinstance(proof, Evidence) or proof.operation_id != request.operation_id
                    or proof.kind != kind or proof.predicate_id != request.predicate_id
                    or not proof.channel.strip() or type(proof.source_ns) is not int
                    or not after < proof.source_ns <= now
                    or (status == "VERIFIED" and proof.matched is not True)):
                raise ValueError("Missing, stale or mismatched evidence")
        proposal.check_references(request)
        return cls(request.operation_id, kind, status, receipt, ids, result.error)
