"""Deterministic transitions and invariant evaluation."""

from __future__ import annotations

from typing import Any, Iterable

from .config import PROTOCOLS
from .state import Action, State

PHASES = ("idle", "before", "effected", "marked", "compensated", "both", "down")


def _step_index(scenario: dict[str, Any]) -> dict[str, int]:
    return {step["id"]: index for index, step in enumerate(scenario["steps"])}


def initial_state(scenario: dict[str, Any]) -> State:
    ids = tuple(step["id"] for step in scenario["steps"])
    return State(ids, (False,) * len(ids), (0,) * len(ids), (0,) * len(ids))


def is_terminal(state: State) -> bool:
    return state.phase == "idle" and all(state.done)


def enabled_actions(scenario: dict[str, Any], state: State) -> tuple[Action, ...]:
    if is_terminal(state):
        return ()
    by_id = {step["id"]: step for step in scenario["steps"]}
    if state.phase == "idle":
        done = {sid for sid, value in zip(state.ids, state.done) if value}
        return tuple(
            Action("start", sid)
            for sid in state.ids
            if not state.done[state.ids.index(sid)] and set(by_id[sid]["depends_on"]) <= done
        )
    if state.phase == "down":
        return (Action("restart", None),)
    assert state.active is not None
    step = by_id[state.active]
    protocol = step["protocol"]
    normal: Action
    if state.phase == "before":
        normal = Action("atomic_commit" if protocol == "atomic" else
                        "checkpoint" if protocol == "checkpoint-first" else "effect", state.active)
    elif state.phase == "effected":
        normal = Action("compensate" if protocol == "compensate" else "checkpoint", state.active)
    elif state.phase == "compensated":
        normal = Action("checkpoint", state.active)
    elif state.phase == "marked":
        normal = Action("effect", state.active)
    elif state.phase == "both":
        normal = Action("finish", state.active)
    else:
        raise ValueError(f"invalid active phase {state.phase!r}")
    actions = [normal]
    if state.crashes < scenario["max_crashes"]:
        actions.append(Action("crash", state.active))
    return tuple(actions)


def transition(scenario: dict[str, Any], state: State, action: Action | dict[str, Any]) -> State:
    if isinstance(action, dict):
        if set(action) != {"kind", "step"} or type(action["kind"]) is not str:
            raise ValueError("action must have exactly kind and step")
        action = Action(action["kind"], action["step"])
    if not isinstance(action, Action):
        raise ValueError("action must be an Action or action object")
    if action not in enabled_actions(scenario, state):
        raise ValueError(f"illegal action {action.to_json()}")
    if action.kind == "start":
        return State(state.ids, state.done, state.applied, state.reversed, state.crashes, "before", action.step)
    if action.kind == "restart":
        return State(state.ids, state.done, state.applied, state.reversed, state.crashes, "idle", None)
    if action.kind == "crash":
        return State(state.ids, state.done, state.applied, state.reversed, state.crashes + 1, "down", None)
    assert action.step is not None
    i = state.ids.index(action.step)
    done, applied, reversed_counts = list(state.done), list(state.applied), list(state.reversed)
    step = next(item for item in scenario["steps"] if item["id"] == action.step)
    if action.kind == "effect":
        if step["protocol"] != "dedup" or applied[i] == 0:
            applied[i] += 1
        phase = "both" if state.phase == "marked" else "effected"
    elif action.kind == "atomic_commit":
        applied[i] += 1
        done[i] = True
        phase = "both"
    elif action.kind == "checkpoint":
        done[i] = True
        phase = "marked" if state.phase == "before" else "both"
    elif action.kind == "compensate":
        reversed_counts[i] += max(0, applied[i] - reversed_counts[i] - 1)
        phase = "compensated"
    elif action.kind == "finish":
        return State(state.ids, state.done, state.applied, state.reversed, state.crashes, "idle", None)
    else:
        raise ValueError(f"unsupported action {action.kind!r}")
    return State(
        state.ids, tuple(done), tuple(applied), tuple(reversed_counts), state.crashes, phase, state.active
    )


def rule_violations(scenario: dict[str, Any], state: State) -> tuple[str, ...]:
    violations = []
    for rule in scenario["rules"]:
        if rule["when"] == "terminal" and not is_terminal(state):
            continue
        total = 0
        for term in rule["terms"]:
            index = state.ids.index(term["step"])
            field = term["field"]
            value = (
                int(state.done[index]) if field == "done"
                else state.applied[index] if field == "applied"
                else state.reversed[index] if field == "reversed"
                else state.applied[index] - state.reversed[index]
            )
            total += term["coefficient"] * value
        ok = {"le": total <= rule["value"], "ge": total >= rule["value"], "eq": total == rule["value"]}[rule["op"]]
        if not ok:
            violations.append(rule["id"])
    return tuple(sorted(violations))
