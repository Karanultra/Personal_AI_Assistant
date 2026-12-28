"""Strict, inert model proposals. No dispatch, authorization or provider calls."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
import json
from types import MappingProxyType
from typing import Annotated, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, create_model


MAX_PROPOSAL_BYTES = 32 * 1024
Id = Annotated[str, Field(min_length=1, max_length=160)]
Goals = Annotated[list[Id], Field(min_length=1, max_length=40)]


class _Strict(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", hide_input_in_errors=True)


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


@dataclass(frozen=True, slots=True)
class ActionEnvelope:
    """A suggestion only. Version and reference authority come from the controller."""

    version: ClassVar[int] = 2
    observation_id: str
    goal_id: str
    kind: str
    arguments: Mapping[str, str | int | tuple[str, ...]] = field(repr=False)

    @classmethod
    def parse(cls, payload: bytes, *, version: int, observation_id: str, goal_id: str,
              known: Callable[[str, str, str], bool],
              current: Callable[[], bool]) -> ActionEnvelope:
        """Validate complete bytes against one pending local request.

        current checks its expiry, revisions, owner, scope and cancellation.
        known(kind, field, id) must resolve into that request's live local
        records. Never use model-provided IDs as paths or permissions.
        """
        if (type(version) is not int or version != cls.version
                or type(payload) is not bytes or not 0 < len(payload) <= MAX_PROPOSAL_BYTES):
            raise ValueError("Unsupported proposal version or size")
        if current() is not True:
            raise ValueError("Inactive request")
        try:
            data = json.loads(payload.decode("utf-8"), object_pairs_hook=_object,
                              parse_constant=_reject_number, parse_float=_reject_number)
            # Reject lone escaped surrogates, including in object keys.
            json.dumps(data, ensure_ascii=False).encode("utf-8")
            proposal = _Proposal.model_validate(data)
            kind = proposal.action.kind
            args = _ARGUMENTS[kind].model_validate(proposal.action.arguments).model_dump()
        except (ValueError, RecursionError, KeyError):
            # Never echo provider data or nested validation errors.
            raise ValueError("Invalid proposal") from None
        if (proposal.observation_id != observation_id or proposal.goal_id != goal_id
                or not observation_id.strip() or not goal_id.strip()):
            raise ValueError("Proposal outside pending request")
        if "goal_ids" in args:
            goals = tuple(args["goal_ids"])
            if len(set(goals)) != len(goals):
                raise ValueError("Repeated goal")
            args["goal_ids"] = goals
        for name, value in args.items():
            if name.endswith("_id") or name == "goal_ids":
                refs = value if name == "goal_ids" else (value,)
                if any(not ref.strip() or known(kind, name, ref) is not True for ref in refs):
                    raise ValueError("Unknown proposal reference")
        if current() is not True:
            raise ValueError("Inactive request")
        return cls(observation_id, goal_id, kind, MappingProxyType(args))
