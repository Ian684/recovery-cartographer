"""Deterministic bounded breadth-first model checking."""

from __future__ import annotations

from collections import deque
from typing import Any

from .config import digest_scenario, validate_scenario
from .model import enabled_actions, initial_state, is_terminal, rule_violations, transition
from .state import Action, State

DEFAULT_MAX_STATES = 50_000
DEFAULT_MAX_EDGES = 200_000


def _check_cap(value: Any, name: str, maximum: int) -> int:
    if type(value) is not int or not 1 <= value <= maximum:
        raise ValueError(f"{name} must be an integer from 1 through {maximum}")
    return value


def _verdict(complete: bool, terminals: int, deadlocks: int, violations: int) -> str:
    if deadlocks or violations or (complete and not terminals):
        return "unsafe"
    return "safe" if complete and terminals else "unknown"


def audit(
    scenario: dict[str, Any],
    max_states: int = DEFAULT_MAX_STATES,
    max_edges: int = DEFAULT_MAX_EDGES,
) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    max_states = _check_cap(max_states, "max_states", DEFAULT_MAX_STATES)
    max_edges = _check_cap(max_edges, "max_edges", DEFAULT_MAX_EDGES)
    initial = initial_state(scenario)
    states: dict[tuple[Any, ...], State] = {initial.key(): initial}
    predecessor: dict[tuple[Any, ...], tuple[tuple[Any, ...], Action] | None] = {initial.key(): None}
    depths = {initial.key(): 0}
    queue = deque([initial.key()])
    edge_count = 0
    complete, limit = True, None
    rule_counts = {rule["id"]: 0 for rule in scenario["rules"]}
    rule_first: dict[str, tuple[Any, ...] | None] = dict.fromkeys(rule_counts)
    terminals: list[tuple[Any, ...]] = []
    terminal_violations = 0
    deadlocks: list[tuple[Any, ...]] = []
    max_depth = 0
    violations_by_state: dict[tuple[Any, ...], tuple[str, ...]] = {}

    def discover(key: tuple[Any, ...], state: State) -> None:
        nonlocal terminal_violations, max_depth
        violations = rule_violations(scenario, state)
        violations_by_state[key] = violations
        for rid in violations:
            rule_counts[rid] += 1
            if rule_first[rid] is None:
                rule_first[rid] = key
        if is_terminal(state):
            terminals.append(key)
            terminal_violations += bool(violations)
        elif not enabled_actions(scenario, state):
            deadlocks.append(key)

    def trace_for(key: tuple[Any, ...]) -> dict[str, Any]:
        actions: list[dict[str, Any]] = []
        cursor = key
        while predecessor[cursor] is not None:
            previous, action = predecessor[cursor]  # type: ignore[misc]
            actions.append(action.to_json())
            cursor = previous
        actions.reverse()
        return {
            "schema_version": 1,
            "scenario": scenario["id"],
            "scenario_digest": digest_scenario(scenario),
            "actions": actions,
            "final_state": states[key].to_json(),
        }

    discover(initial.key(), initial)
    while queue and complete:
        key = queue.popleft()
        state = states[key]
        actions = enabled_actions(scenario, state)
        if not actions:
            continue
        for action in actions:
            next_state = transition(scenario, state, action)
            next_key = next_state.key()
            known = next_key in states
            if edge_count >= max_edges:
                complete, limit = False, "edges"
                break
            if not known and len(states) >= max_states:
                complete, limit = False, "states"
                break
            edge_count += 1
            if known:
                continue
            states[next_key] = next_state
            predecessor[next_key] = (key, action)
            depths[next_key] = depths[key] + 1
            max_depth = max(max_depth, depths[next_key])
            discover(next_key, next_state)
            queue.append(next_key)

    verdict = _verdict(complete, len(terminals), len(deadlocks), sum(rule_counts.values()))
    report = {
        "schema_version": 1,
        "mode": "audit",
        "scenario": scenario["id"],
        "scenario_digest": digest_scenario(scenario),
        "max_crashes": scenario["max_crashes"],
        "limits": {"states": max_states, "edges": max_edges},
        "complete": complete,
        "limit": limit,
        "verdict": verdict,
        "states": len(states),
        "edges": edge_count,
        "max_depth": max_depth,
        "terminals": len(terminals),
        "terminal_violations": terminal_violations,
        "deadlocks": len(deadlocks),
        "first_terminal": trace_for(terminals[0]) if terminals else None,
        "first_deadlock": trace_for(deadlocks[0]) if deadlocks else None,
        "rules": [
            {
                "id": rule["id"],
                "when": rule["when"],
                "violating_states": rule_counts[rule["id"]],
                "witness": trace_for(rule_first[rule["id"]]) if rule_first[rule["id"]] is not None else None,
            }
            for rule in scenario["rules"]
        ],
    }
    return report


def reachable_states(scenario: dict[str, Any]) -> set[tuple[Any, ...]]:
    """Return production reachable keys for independent test-oracle comparisons."""
    scenario = validate_scenario(scenario)
    initial = initial_state(scenario)
    found = {initial.key()}
    queue = deque([initial])
    while queue:
        state = queue.popleft()
        for action in enabled_actions(scenario, state):
            nxt = transition(scenario, state, action)
            if nxt.key() not in found:
                found.add(nxt.key())
                queue.append(nxt)
    return found
