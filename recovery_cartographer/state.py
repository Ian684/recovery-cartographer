"""Immutable state and action values used by the workflow model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class State:
    ids: tuple[str, ...]
    done: tuple[bool, ...]
    applied: tuple[int, ...]
    reversed: tuple[int, ...]
    crashes: int = 0
    phase: str = "idle"
    active: str | None = None

    def key(self) -> tuple[Any, ...]:
        return (self.done, self.applied, self.reversed, self.crashes, self.phase, self.active)

    def to_json(self) -> dict[str, Any]:
        return {
            "done": [sid for sid, value in zip(self.ids, self.done) if value],
            "applied": dict(zip(self.ids, self.applied)),
            "reversed": dict(zip(self.ids, self.reversed)),
            "crashes": self.crashes,
            "phase": self.phase,
            "active": self.active,
        }


@dataclass(frozen=True, slots=True)
class Action:
    kind: str
    step: str | None

    def to_json(self) -> dict[str, Any]:
        return {"kind": self.kind, "step": self.step}


def state_from_json(value: Any, ids: tuple[str, ...]) -> State:
    fields = {"done", "applied", "reversed", "crashes", "phase", "active"}
    if not isinstance(value, dict) or set(value) != fields:
        raise ValueError("final_state must have exactly the required state fields")
    if not isinstance(value["done"], list) or any(type(x) is not str for x in value["done"]):
        raise ValueError("state.done must be an array of step ids")
    if value["done"] != sorted(set(value["done"])) or not set(value["done"]) <= set(ids):
        raise ValueError("state.done must contain sorted unique known step ids")
    for name in ("applied", "reversed"):
        counts = value[name]
        if not isinstance(counts, dict) or set(counts) != set(ids):
            raise ValueError(f"state.{name} must map every step id")
        if any(type(number) is not int or number < 0 for number in counts.values()):
            raise ValueError(f"state.{name} values must be nonnegative integers")
    if type(value["crashes"]) is not int or value["crashes"] < 0:
        raise ValueError("state.crashes must be a nonnegative integer")
    if value["phase"] not in ("idle", "before", "effected", "marked", "compensated", "both", "down"):
        raise ValueError("state.phase is invalid")
    if value["active"] is not None and type(value["active"]) is not str:
        raise ValueError("state.active must be a step id or null")
    return State(
        ids,
        tuple(sid in value["done"] for sid in ids),
        tuple(value["applied"][sid] for sid in ids),
        tuple(value["reversed"][sid] for sid in ids),
        value["crashes"],
        value["phase"],
        value["active"],
    )
