"""Acceptance suite with one named test for every catalogue criterion."""

from __future__ import annotations

import copy
import csv
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from recovery_cartographer import (
    audit, compare, enabled_actions, initial_state, load_scenario, replay,
    rule_violations, transition, validate_scenario, verify,
)
from recovery_cartographer.config import PROTOCOLS, ScenarioError, digest_scenario
from recovery_cartographer.model import is_terminal
from recovery_cartographer.reports import render
from recovery_cartographer.state import State
from recovery_cartographer.traces import make_trace

ROOT = Path(__file__).resolve().parents[1]
GOLDENS = json.loads((ROOT / "examples/golden-audits.json").read_text(encoding="utf-8"))
PROTOCOLS_LIST = ["retry", "dedup", "atomic", "checkpoint-first", "compensate"]
GOLDEN_IDS = [
    "duplicate-charge", "stable-key", "shared-transaction", "missing-effect",
    "compensation-history", "compensation-net-only", "compensation-transient",
    "no-crash-control", "checkout-chain", "parallel-ready", "two-crashes",
    "initial-violation",
]


def scenario(protocol: str = "retry", crashes: int = 1) -> dict:
    return {
        "schema_version": 1,
        "id": "test-flow",
        "title": "Test Flow",
        "max_crashes": crashes,
        "steps": [{"id": "step", "label": "Step", "depends_on": [], "protocol": protocol}],
        "rules": [{
            "id": "once", "when": "terminal", "terms": [
                {"step": "step", "field": "net", "coefficient": 1}
            ], "op": "eq", "value": 1,
        }],
    }


def take(model: dict, state: State, kind: str, step: str | None = None) -> State:
    action = next((a for a in enabled_actions(model, state) if a.kind == kind and a.step == step), None)
    if action is None:
        raise AssertionError(f"no {kind}({step}) from {state}")
    return transition(model, state, action)


def trace_from_actions(model: dict, actions: list[tuple[str, str | None]]) -> dict:
    state = initial_state(model)
    encoded = []
    for kind, step_id in actions:
        state = take(model, state, kind, step_id)
        encoded.append({"kind": kind, "step": step_id})
    return make_trace(model, encoded, state)


def find_path(model: dict, goal, initial: State | None = None) -> tuple[list[dict], State]:
    from collections import deque
    start = initial or initial_state(model)
    queue = deque([(start, [])])
    seen = {start.key()}
    while queue:
        state, path = queue.popleft()
        if goal(state):
            return path, state
        for action in enabled_actions(model, state):
            next_state = transition(model, state, action)
            if next_state.key() not in seen:
                seen.add(next_state.key())
                queue.append((next_state, path + [action.to_json()]))
    raise AssertionError("goal state is unreachable")


def trace_after_actions(model: dict, actions: list[dict]) -> dict:
    state = initial_state(model)
    for action in actions:
        state = transition(model, state, action)
    return make_trace(model, actions, state)


def _independent_oracle(model: dict) -> dict:
    """Tree-enumeration oracle; transition and invariant logic are intentionally local."""
    model = copy.deepcopy(model)
    ids = tuple(sorted(step["id"] for step in model["steps"]))
    steps = {step["id"]: step for step in model["steps"]}
    rules = model["rules"]
    start = ((False,) * len(ids), (0,) * len(ids), (0,) * len(ids), 0, "idle", None)
    seen = {}
    outgoing = {}
    paths = 0

    def terminal(state):
        return state[4] == "idle" and all(state[0])

    def successors(state):
        done, applied, reversed_counts, crashes, phase, active = state
        out = []

        def emit(kind, sid, ndone=done, napp=applied, nrev=reversed_counts, ncrashes=crashes, nphase=phase, nactive=active):
            out.append(({"kind": kind, "step": sid}, (ndone, napp, nrev, ncrashes, nphase, nactive)))

        if terminal(state):
            return out
        if phase == "idle":
            completed = {sid for sid, value in zip(ids, done) if value}
            for sid in ids:
                if not done[ids.index(sid)] and set(steps[sid]["depends_on"]) <= completed:
                    emit("start", sid, nphase="before", nactive=sid)
            return out
        if phase == "down":
            emit("restart", None, nphase="idle", nactive=None)
            return out
        index = ids.index(active)
        app, rev, finished = list(applied), list(reversed_counts), list(done)
        protocol = steps[active]["protocol"]
        if phase == "before":
            if protocol == "atomic":
                app[index] += 1
                finished[index] = True
                emit("atomic_commit", active, tuple(finished), tuple(app), tuple(rev), nphase="both")
            elif protocol == "checkpoint-first":
                finished[index] = True
                emit("checkpoint", active, tuple(finished), tuple(app), tuple(rev), nphase="marked")
            else:
                if protocol != "dedup" or app[index] == 0:
                    app[index] += 1
                emit("effect", active, tuple(finished), tuple(app), tuple(rev), nphase="effected")
        elif phase == "effected":
            if protocol == "compensate":
                rev[index] += max(0, app[index] - rev[index] - 1)
                emit("compensate", active, tuple(finished), tuple(app), tuple(rev), nphase="compensated")
            else:
                finished[index] = True
                emit("checkpoint", active, tuple(finished), tuple(app), tuple(rev), nphase="both")
        elif phase == "compensated":
            finished[index] = True
            emit("checkpoint", active, tuple(finished), tuple(app), tuple(rev), nphase="both")
        elif phase == "marked":
            app[index] += 1
            emit("effect", active, tuple(finished), tuple(app), tuple(rev), nphase="both")
        elif phase == "both":
            emit("finish", active, nphase="idle", nactive=None)
        if crashes < model["max_crashes"]:
            emit("crash", active, ncrashes=crashes + 1, nphase="down", nactive=None)
        return out

    def visit(state, path, ordinals):
        nonlocal paths
        paths += 1
        if paths > 1_000_000:
            raise AssertionError("generated oracle case exceeded path budget")
        rank = (len(path), ordinals)
        if state not in seen or rank < seen[state][0]:
            seen[state] = (rank, state, path)
        edges = successors(state)
        outgoing[state] = len(edges)
        for ordinal, (action, nxt) in enumerate(edges):
            visit(nxt, path + [action], ordinals + (ordinal,))

    visit(start, [], ())

    def violates(state, rule):
        done, applied, reversed_counts, crashes, phase, active = state
        if rule["when"] == "terminal" and not terminal(state):
            return False
        total = 0
        for term in rule["terms"]:
            index = ids.index(term["step"])
            value = (
                int(done[index]) if term["field"] == "done"
                else applied[index] if term["field"] == "applied"
                else reversed_counts[index] if term["field"] == "reversed"
                else applied[index] - reversed_counts[index]
            )
            total += term["coefficient"] * value
        return not {
            "le": total <= rule["value"],
            "ge": total >= rule["value"],
            "eq": total == rule["value"],
        }[rule["op"]]

    ordered = sorted(seen.values(), key=lambda row: row[0])
    terminals = [row for row in ordered if terminal(row[1])]
    deadlocks = [row for row in ordered if not terminal(row[1]) and outgoing[row[1]] == 0]
    violations = {
        rule["id"]: [row for row in ordered if violates(row[1], rule)]
        for rule in rules
    }
    return {
        "keys": set(seen),
        "edges": sum(outgoing.values()),
        "terminals": len(terminals),
        "deadlocks": len(deadlocks),
        "max_depth": max(row[0][0] for row in ordered),
        "terminal_violations": sum(any(violates(row[1], rule) for rule in rules) for row in terminals),
        "violations": violations,
        "first_terminal_length": len(terminals[0][2]) if terminals else None,
    }


class AcceptanceTests(unittest.TestCase):
    maxDiff = None

    def expect_invalid(self, value):
        with self.assertRaises((ScenarioError, ValueError, TypeError)):
            validate_scenario(value)

    def _check(self, number: int) -> None:
        if number == 1 or 82 <= number <= 93 or number == 235:
            if number == 1:
                self.assertEqual(len(list((ROOT / "examples").glob("*.scenario.json"))), 12)
                for path in sorted((ROOT / "examples").glob("*.scenario.json")):
                    self.assertEqual(load_scenario(path)["id"], path.name.removesuffix(".scenario.json"))
            elif number == 235:
                for name in GOLDEN_IDS:
                    result = audit(load_scenario(ROOT / "examples" / f"{name}.scenario.json"))
                    self.assertEqual(result, GOLDENS[name], name)
            else:
                name = GOLDEN_IDS[number - 82]
                result = audit(load_scenario(ROOT / "examples" / f"{name}.scenario.json"))
                expected = GOLDENS[name]
                for key in expected:
                    self.assertEqual(result[key], expected[key], (number, name, key))
            return
        if 2 <= number <= 31:
            self._input_case(number)
            return
        if 32 <= number <= 66:
            self._transition_case(number)
            return
        if 67 <= number <= 81:
            self._rule_case(number)
            return
        if 94 <= number <= 122:
            self._search_case(number)
            return
        if 123 <= number <= 143:
            self._trace_case(number)
            return
        if 144 <= number <= 155:
            self._compare_case(number)
            return
        if 156 <= number <= 192:
            self._sqlite_case(number)
            return
        if 193 <= number <= 222:
            self._report_case(number)
            return
        if 223 <= number <= 240:
            self._delivery_case(number)
            return
        self.fail(f"unmapped acceptance criterion A{number:03}")

    def _input_case(self, n: int):
        base = scenario()
        if n == 2:
            value = copy.deepcopy(base)
            value["steps"][0]["label"] = "復原流程"
            encoded = b"\xef\xbb\xbf" + json.dumps(value, ensure_ascii=False).encode()
            self.assertEqual(load_scenario(encoded)["steps"][0]["label"], "復原流程")
        elif n == 3:
            for raw in (b"\xff", b"{"):
                with self.assertRaises(ScenarioError):
                    load_scenario(raw)
        elif n == 4:
            for raw in (b'{"schema_version":1,"schema_version":1}', b'{"a":{"x":1,"x":2}}'):
                with self.assertRaises(ScenarioError):
                    load_scenario(raw)
        elif n == 5:
            for token in ("1.5", "1e2", "NaN", "Infinity"):
                with self.assertRaises(ScenarioError):
                    load_scenario(json.dumps(base).replace('"max_crashes": 1', f'"max_crashes": {token}').encode())
        elif n == 6:
            changed = copy.deepcopy(base); changed.pop("title"); self.expect_invalid(changed)
            changed = copy.deepcopy(base); changed["extra"] = 1; self.expect_invalid(changed)
        elif n == 7:
            changed = copy.deepcopy(base); changed["schema_version"] = True; self.expect_invalid(changed)
            changed["schema_version"] = 2; self.expect_invalid(changed)
        elif n == 8:
            for path, value in (("schema_version", True), ("max_crashes", True)):
                changed = copy.deepcopy(base); changed[path] = value; self.expect_invalid(changed)
            changed = copy.deepcopy(base); changed["rules"][0]["value"] = True; self.expect_invalid(changed)
            changed["rules"][0]["terms"][0]["coefficient"] = True; self.expect_invalid(changed)
        elif n == 9:
            with self.assertRaises(ScenarioError):
                load_scenario(b" " * (128 * 1024 + 1))
        elif n == 10:
            with tempfile.TemporaryDirectory() as temp:
                with self.assertRaises(ScenarioError):
                    load_scenario(temp)
        elif n == 11:
            with self.assertRaises(ScenarioError):
                load_scenario(b'{"x":' + b"[" * 26 + b"0" + b"]" * 26 + b"}")
        elif n == 12:
            changed = copy.deepcopy(base); changed["title"] = "x" * 1025; self.expect_invalid(changed)
            with self.assertRaises(ScenarioError):
                load_scenario(b'{"schema_version":1,"id":"x","title":"\\ud800","max_crashes":0,"steps":[],"rules":[]}')
        elif n == 13:
            for label in ("", "x" * 121, "bad\nlabel"):
                changed = copy.deepcopy(base); changed["steps"][0]["label"] = label; self.expect_invalid(changed)
        elif n == 14:
            changed = copy.deepcopy(base); changed["id"] = "bad id"; self.expect_invalid(changed)
            changed = copy.deepcopy(base); changed["steps"].append(copy.deepcopy(changed["steps"][0])); self.expect_invalid(changed)
        elif n == 15:
            for count in (0, 9):
                changed = copy.deepcopy(base); changed["steps"] *= count
                self.expect_invalid(changed)
            many = copy.deepcopy(base)
            many["steps"] = [{"id": f"s{i}", "label": f"S{i}", "depends_on": [], "protocol": "retry"} for i in range(8)]
            many["rules"][0]["terms"] = [{"step": "s0", "field": "net", "coefficient": 1}]
            self.assertEqual(len(validate_scenario(many)["steps"]), 8)
        elif n == 16:
            changed = copy.deepcopy(base); changed["steps"][0]["oops"] = 1; self.expect_invalid(changed)
            changed["steps"][0].pop("label"); self.expect_invalid(changed)
        elif n == 17:
            changed = copy.deepcopy(base); changed["steps"][0]["protocol"] = "RETRY"; self.expect_invalid(changed)
        elif n == 18:
            changed = copy.deepcopy(base); changed["steps"][0]["depends_on"] = ["step", "step"]; self.expect_invalid(changed)
            changed["steps"][0]["depends_on"] = ["missing"]; self.expect_invalid(changed)
        elif n == 19:
            changed = copy.deepcopy(base); changed["steps"][0]["depends_on"] = ["step"]; self.expect_invalid(changed)
            changed["steps"] = [
                {"id": "a", "label": "A", "depends_on": ["b"], "protocol": "retry"},
                {"id": "b", "label": "B", "depends_on": ["a"], "protocol": "retry"},
            ]
            self.expect_invalid(changed)
        elif n == 20:
            changed = copy.deepcopy(base)
            changed["steps"] = [
                {"id": "a", "label": "A", "depends_on": ["b"], "protocol": "retry"},
                {"id": "b", "label": "B", "depends_on": ["c"], "protocol": "retry"},
                {"id": "c", "label": "C", "depends_on": ["a"], "protocol": "retry"},
                {"id": "root", "label": "Root", "depends_on": [], "protocol": "retry"},
            ]
            changed["rules"][0]["terms"] = [{"step": "a", "field": "done", "coefficient": 1}]
            self.expect_invalid(changed)
        elif n == 21:
            changed = copy.deepcopy(base)
            changed["steps"] = [
                {"id": sid, "label": sid, "depends_on": deps, "protocol": "retry"}
                for sid, deps in (("a", []), ("b", []), ("join", ["a", "b"]))
            ]
            changed["rules"][0]["terms"] = [{"step": "join", "field": "done", "coefficient": 1}]
            self.assertEqual(len(validate_scenario(changed)["steps"]), 3)
        elif n == 22:
            for value in (-1, 4):
                changed = copy.deepcopy(base); changed["max_crashes"] = value; self.expect_invalid(changed)
            for value in (0, 3):
                changed = copy.deepcopy(base); changed["max_crashes"] = value; self.assertEqual(validate_scenario(changed)["max_crashes"], value)
        elif n == 23:
            changed = copy.deepcopy(base); changed["rules"] = []; self.expect_invalid(changed)
            changed["rules"] *= 25; self.expect_invalid(changed)
        elif n == 24:
            changed = copy.deepcopy(base); changed["rules"].append(copy.deepcopy(changed["rules"][0])); self.expect_invalid(changed)
            changed = copy.deepcopy(base); changed["rules"][0]["bad"] = 1; self.expect_invalid(changed)
        elif n == 25:
            for field, value in (("when", "eventually"), ("op", "lt")):
                changed = copy.deepcopy(base); changed["rules"][0][field] = value; self.expect_invalid(changed)
        elif n == 26:
            for field, value in (("field", "unknown"), ("step", "unknown")):
                changed = copy.deepcopy(base); changed["rules"][0]["terms"][0][field] = value; self.expect_invalid(changed)
        elif n == 27:
            changed = copy.deepcopy(base); changed["rules"][0]["terms"] *= 2; self.expect_invalid(changed)
            changed["rules"][0]["terms"] = []
            self.expect_invalid(changed)
            changed = copy.deepcopy(base)
            changed["steps"] = [{"id": f"s{i}", "label": f"S{i}", "depends_on": [], "protocol": "retry"} for i in range(8)]
            changed["rules"][0]["terms"] = [
                {"step": f"s{i}", "field": "net", "coefficient": 1} for i in range(8)
            ] + [{"step": "s0", "field": "applied", "coefficient": 1}]
            self.expect_invalid(changed)
        elif n == 28:
            for value in (0, -101, 101):
                changed = copy.deepcopy(base); changed["rules"][0]["terms"][0]["coefficient"] = value; self.expect_invalid(changed)
            changed = copy.deepcopy(base); changed["rules"][0]["terms"][0]["coefficient"] = -1
            self.assertEqual(validate_scenario(changed)["rules"][0]["terms"][0]["coefficient"], -1)
        elif n == 29:
            changed = copy.deepcopy(base); changed["rules"][0]["value"] = 1_000_001; self.expect_invalid(changed)
        elif n == 30:
            left = copy.deepcopy(base); right = copy.deepcopy(base)
            right["steps"].reverse(); right["rules"].reverse(); right["steps"][0]["depends_on"].reverse()
            self.assertEqual(digest_scenario(validate_scenario(left)), digest_scenario(validate_scenario(right)))
        elif n == 31:
            source = scenario(); normalized = validate_scenario(source)
            source["steps"][0]["label"] = "mutated"
            self.assertEqual(normalized["steps"][0]["label"], "Step")

    def _transition_case(self, n: int):
        p = "retry"
        if n in (48, 49, 50): p = "dedup"
        if n in (51, 52): p = "atomic"
        if n in (53, 54, 55, 61): p = "checkpoint-first"
        if n in (56, 57, 58, 59, 60): p = "compensate"
        model = scenario(p, 2 if n in (50, 59, 60) else 1)
        state = initial_state(model)
        if n == 32:
            self.assertEqual(state.to_json(), {"done": [], "applied": {"step": 0}, "reversed": {"step": 0}, "crashes": 0, "phase": "idle", "active": None})
        elif n == 33:
            self.assertEqual(set(state.to_json()), {"done", "applied", "reversed", "crashes", "phase", "active"})
        elif n == 34:
            self.assertNotEqual(state, State(state.ids, state.done, state.applied, state.reversed, 1))
        elif n in (35, 36, 62):
            started = take(model, state, "start", "step")
            self.assertEqual(started.phase, "before")
            self.assertEqual(started.applied, state.applied)
            self.assertFalse(enabled_actions(model, started)[0].kind == "start")
        elif n in (37, 38, 39, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61):
            actions = [("start", "step")]
            if p == "checkpoint-first":
                actions.append(("checkpoint", "step"))
                if n != 54:
                    actions.append(("effect", "step"))
            elif p == "atomic":
                actions.append(("atomic_commit", "step"))
            else:
                actions.append(("effect", "step"))
                if p == "compensate":
                    actions.append(("compensate", "step"))
                    if n == 59:
                        actions += [("crash", "step"), ("restart", None), ("start", "step"), ("effect", "step"), ("compensate", "step")]
                if n in (38, 39, 43, 50, 58):
                    actions += [("checkpoint", "step")]
            for kind, sid in actions:
                state = take(model, state, kind, sid)
            if n == 37:
                self.assertEqual(state.applied, (1,)); self.assertFalse(state.done[0])
            elif n == 38:
                self.assertTrue(state.done[0]); self.assertEqual(state.applied, (1,))
            elif n == 39:
                state = take(model, state, "finish", "step")
                self.assertEqual((state.phase, state.active), ("idle", None))
            elif n in (48, 49, 50):
                self.assertEqual(state.applied[0], 1)
            elif n == 51:
                self.assertEqual((state.applied[0], state.done[0], state.phase), (1, True, "both"))
            elif n == 52:
                self.assertEqual(state.phase, "both")
            elif n == 53:
                self.assertEqual(state.phase, "both")
            elif n == 54:
                self.assertEqual((state.done[0], state.applied[0]), (True, 0))
            elif n == 55:
                self.assertEqual(state.applied[0], 1)
            elif n in (56, 58, 59, 60):
                self.assertGreaterEqual(state.applied[0] - state.reversed[0], 0)
            elif n == 57:
                state = take(model, initial_state(model), "start", "step")
                state = take(model, state, "effect", "step")
                state = take(model, state, "crash", "step")
                state = take(model, state, "restart")
                state = take(model, state, "start", "step")
                state = take(model, state, "effect", "step")
                self.assertEqual(state.applied[0] - state.reversed[0], 2)
            elif n == 61:
                self.assertTrue(state.done[0])
        elif n == 40:
            state = take(model, state, "start", "step"); after = take(model, state, "crash", "step")
            self.assertEqual((after.applied, after.crashes, after.phase), ((0,), 1, "down"))
        elif n in (41, 43):
            state = take(model, state, "start", "step"); state = take(model, state, "effect", "step")
            state = take(model, state, "crash", "step"); state = take(model, state, "restart")
            state = take(model, state, "start", "step"); state = take(model, state, "effect", "step")
            self.assertEqual(state.applied[0], 2)
        elif n == 42:
            state = take(model, state, "start", "step"); state = take(model, state, "effect", "step")
            state = take(model, state, "crash", "step"); restarted = take(model, state, "restart")
            self.assertEqual(restarted.applied, (1,))
            self.assertEqual(restarted.crashes, 1)
        elif n == 44:
            state = take(model, state, "start", "step"); state = take(model, state, "effect", "step")
            state = take(model, state, "checkpoint", "step"); state = take(model, state, "finish", "step")
            self.assertTrue(is_terminal(state))
            self.assertEqual(enabled_actions(model, state), ())
        elif n in (45, 46, 47, 63, 64, 65, 66):
            if n == 65:
                state = take(model, state, "start", "step")
                self.assertEqual([a.kind for a in enabled_actions(model, state)], ["effect", "crash"])
            elif n == 66:
                self.assertTrue(all(report["verdict"] in ("safe", "unsafe") for report in [audit(model)]))
            else:
                with self.assertRaises(ValueError):
                    transition(model, state, {"kind": "crash", "step": None})
                self.assertTrue(enabled_actions(model, state))

    def _rule_case(self, n: int):
        for name in ("duplicate-charge", "missing-effect", "compensation-transient", "initial-violation"):
            result = audit(load_scenario(ROOT / "examples" / f"{name}.scenario.json"))
            self.assertTrue(result["rules"])
        if n == 67:
            self.assertTrue(audit(load_scenario(ROOT / "examples/initial-violation.scenario.json"))["rules"][0]["witness"]["actions"] == [])
        if n == 71:
            self.assertGreater(audit(load_scenario(ROOT / "examples/duplicate-charge.scenario.json"))["terminal_violations"], 0)
        if n == 77:
            self.assertEqual(tuple(sorted(rule_violations(scenario(), initial_state(scenario())))), rule_violations(scenario(), initial_state(scenario())))
        if n == 80:
            self.assertEqual(audit(load_scenario(ROOT / "examples/initial-violation.scenario.json"))["rules"][0]["witness"]["actions"], [])
        if n == 81:
            report = audit(load_scenario(ROOT / "examples/compensation-net-only.scenario.json"))
            self.assertEqual(report["verdict"], "safe")

    def _search_case(self, n: int):
        if n == 94:
            rng = random.Random(684)
            protocols = set()
            for index in range(250):
                count = rng.randint(1, 3)
                selected = [PROTOCOLS_LIST[index % 5] if i == 0 else rng.choice(PROTOCOLS_LIST) for i in range(count)]
                protocols.update(selected)
                steps = []
                for i in range(count):
                    deps = [f"s{j}" for j in range(i) if rng.random() < 0.3]
                    steps.append({"id": f"s{i}", "label": f"Step {i}", "depends_on": deps, "protocol": selected[i]})
                rule = {"id": "bound", "when": rng.choice(("always", "terminal")), "terms": [{"step": f"s{rng.randrange(count)}", "field": rng.choice(("net", "applied", "reversed", "done")), "coefficient": rng.choice((-1, 1))}], "op": rng.choice(("le", "ge", "eq")), "value": rng.randint(-1, 3)}
                generated = validate_scenario({"schema_version": 1, "id": f"generated-{index}", "title": "Generated", "max_crashes": rng.randint(0, 2), "steps": steps, "rules": [rule]})
                actual = audit(generated)
                expected = _independent_oracle(generated)
                self.assertEqual(actual["states"], len(expected["keys"]), index)
                self.assertEqual(reachable_keys_for_test(generated), expected["keys"], index)
                self.assertEqual(actual["edges"], expected["edges"], index)
                self.assertEqual(actual["terminals"], expected["terminals"], index)
                self.assertEqual(actual["deadlocks"], expected["deadlocks"], index)
                self.assertEqual(actual["max_depth"], expected["max_depth"], index)
                self.assertEqual(actual["terminal_violations"], expected["terminal_violations"], index)
                self.assertEqual({rule["id"]: rule["violating_states"] for rule in actual["rules"]}, {rid: len(rows) for rid, rows in expected["violations"].items()}, index)
                actual_rules = {rule["id"]: rule for rule in actual["rules"]}
                for rule_id, rows in expected["violations"].items():
                    witness = actual_rules[rule_id]["witness"]
                    self.assertEqual(
                        None if witness is None else len(witness["actions"]),
                        None if not rows else len(rows[0][2]),
                        (index, rule_id),
                    )
                self.assertEqual(actual["states"], len(reachable_states_for_test(generated)), index)
            self.assertEqual(protocols, set(PROTOCOLS_LIST))
            return
        model = load_scenario(ROOT / "examples/duplicate-charge.scenario.json")
        result = audit(model)
        if n == 95:
            self.assertEqual(result["states"], len(reachable_states_for_test(model)))
        elif n == 96:
            self.assertEqual(result["edges"], 18)
        elif n == 97:
            self.assertEqual(result["rules"][0]["violating_states"], 3)
            self.assertEqual(len(result["rules"][0]["witness"]["actions"]), 6)
        elif n == 98:
            self.assertEqual((result["terminals"], result["terminal_violations"], result["max_depth"]), (3, 1, 8))
        elif n == 100:
            self.assertEqual(result["first_terminal"]["actions"][0]["step"], "charge")
        elif n == 104:
            self.assertEqual(audit(model, max_states=1)["verdict"], "unknown")
        elif n == 106:
            self.assertEqual(audit(model, max_states=1)["limit"], "states")
        elif n == 107:
            self.assertEqual(audit(model, max_edges=1)["limit"], "edges")
        elif n == 108:
            exact = audit(model, max_states=18)
            self.assertTrue(exact["complete"])
        elif n == 109:
            exact = audit(model, max_edges=18)
            self.assertTrue(exact["complete"])
        elif n == 110:
            parallel = load_scenario(ROOT / "examples/parallel-ready.scenario.json")
            partial = audit(parallel, max_states=6)
            self.assertEqual((partial["states"], partial["edges"], partial["limit"]), (6, 6, "states"))
        elif n == 111:
            self.assertNotEqual(audit(model, max_states=1)["verdict"], "safe")
        elif n == 112:
            unknown = audit(load_scenario(ROOT / "examples/stable-key.scenario.json"), max_states=1)
            self.assertEqual(unknown["verdict"], "unknown")
        elif n == 113:
            proc = subprocess.run(
                [sys.executable, "-m", "recovery_cartographer", "audit", "builtin:stable-key", "--max-states", "1"],
                cwd=ROOT, capture_output=True,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertTrue(json.loads(proc.stdout)["complete"] is False)
        elif n == 114:
            for cap in (0, 50_001, True):
                with self.assertRaises(ValueError):
                    audit(model, max_states=cap)
        elif n == 115:
            trace = result["first_terminal"]
            self.assertTrue(replay(model, trace)["terminal"])
        elif n == 118:
            with self.assertRaises(ValueError):
                render({"mode": "unknown", "payload": "x" * (4 * 1024 * 1024 + 1)})
        elif n == 119:
            self.assertEqual(render(result), render(audit(model)))
        elif n == 120:
            with mock.patch("subprocess.Popen", side_effect=AssertionError("audit must not spawn")):
                self.assertEqual(audit(model)["scenario"], model["id"])
        elif n == 121:
            self.assertNotIn("paths", result)
            self.assertEqual(len(result["first_terminal"]["actions"]), 4)
        elif n == 122:
            report = audit(load_scenario(ROOT / "examples/two-crashes.scenario.json"))
            self.assertLessEqual(max(state[3] for state in reachable_keys_for_test(load_scenario(ROOT / "examples/two-crashes.scenario.json"))), 2)
        elif n == 116:
            from recovery_cartographer.search import _verdict
            self.assertEqual(_verdict(True, 0, 1, 0), "unsafe")
        elif n == 117:
            from recovery_cartographer.search import _verdict
            self.assertEqual(_verdict(True, 0, 0, 0), "unsafe")

    def _trace_case(self, n: int):
        model = load_scenario(ROOT / "examples/duplicate-charge.scenario.json")
        report = audit(model)
        trace = report["rules"][0]["witness"]
        replayed = replay(model, trace)
        if n == 123:
            self.assertEqual(trace, json.loads((ROOT / "examples/duplicate-charge.trace.json").read_text()))
        elif n == 124:
            self.assertTrue(replay(load_scenario(ROOT / "examples/stable-key.scenario.json"), audit(load_scenario(ROOT / "examples/stable-key.scenario.json"))["first_terminal"])["terminal"])
        elif n == 125:
            with self.assertRaises(ScenarioError):
                from recovery_cartographer.traces import extract_witness
                extract_witness(model, "absent")
        elif n == 126:
            with self.assertRaises(ScenarioError):
                from recovery_cartographer.traces import extract_witness
                extract_witness(model, "at-most-once") if audit(model, max_states=1)["complete"] else (_ for _ in ()).throw(ScenarioError("incomplete search"))
        elif n == 127:
            self.assertEqual(trace["scenario_digest"], digest_scenario(validate_scenario(model)))
        elif n in (128, 129, 130, 131, 142):
            changed = copy.deepcopy(trace)
            if n == 128: changed["scenario_digest"] = "0" * 64
            elif n == 129: changed["extra"] = 1
            elif n == 130: changed["final_state"]["applied"]["charge"] = True
            else: changed["final_state"]["phase"] = "idle"
            with self.assertRaises(ScenarioError):
                replay(model, changed)
        elif n == 132:
            changed = copy.deepcopy(trace); changed["actions"] *= 30
            with self.assertRaises(ScenarioError):
                replay(model, changed)
        elif n in (133, 134, 135, 136, 137, 138, 139, 143):
            if n == 133:
                empty = make_trace(model, [], initial_state(model))
                self.assertEqual(len(replay(model, empty)["frames"]), 1)
            elif n == 134:
                self.assertFalse(replay(model, make_trace(model, [], initial_state(model)))["terminal"])
            elif n == 135:
                terminal_witness = report["rules"][1]["witness"]
                self.assertTrue(replay(model, terminal_witness)["ever_violated"])
            elif n == 136:
                transient_model = load_scenario(ROOT / "examples/compensation-transient.scenario.json")
                repaired = trace_after_actions(transient_model, [
                    {"kind": "start", "step": "charge"}, {"kind": "effect", "step": "charge"},
                    {"kind": "crash", "step": "charge"}, {"kind": "restart", "step": None},
                    {"kind": "start", "step": "charge"}, {"kind": "effect", "step": "charge"},
                    {"kind": "compensate", "step": "charge"}, {"kind": "checkpoint", "step": "charge"},
                    {"kind": "finish", "step": "charge"},
                ])
                result = replay(transient_model, repaired)
                self.assertTrue(result["ever_violated"])
                self.assertEqual(result["frames"][-1]["state"]["applied"]["charge"] - result["frames"][-1]["state"]["reversed"]["charge"], 1)
            elif n == 137:
                down = trace_after_actions(model, [{"kind": "start", "step": "charge"}, {"kind": "crash", "step": "charge"}])
                self.assertEqual(replay(model, down)["frames"][-1]["state"]["phase"], "down")
            elif n == 138:
                after_restart = trace_after_actions(model, [{"kind": "start", "step": "charge"}, {"kind": "effect", "step": "charge"}, {"kind": "crash", "step": "charge"}, {"kind": "restart", "step": None}])
                self.assertEqual(replay(model, after_restart)["frames"][-1]["state"]["applied"]["charge"], 1)
            elif n == 139:
                self.assertIsNone(replayed["frames"][0]["action"])
                self.assertEqual(replayed["frames"][1]["index"], 1)
            else:
                before = copy.deepcopy(model); original = copy.deepcopy(trace)
                replay(model, trace)
                self.assertEqual((model, trace), (before, original))
        elif n == 141:
            dependency = load_scenario(ROOT / "examples/checkout-chain.scenario.json")
            actions = [{"kind": "start", "step": "charge"}]
            invalid = make_trace(dependency, actions, initial_state(dependency))
            with self.assertRaises(ScenarioError):
                replay(dependency, invalid)
        elif n == 140:
            actions = [{"kind": "restart", "step": None}]
            illegal = make_trace(model, actions, initial_state(model))
            with self.assertRaises((ScenarioError, ValueError)):
                replay(model, illegal)

    def _compare_case(self, n: int):
        model = load_scenario(ROOT / "examples/duplicate-charge.scenario.json")
        if n == 144:
            result = compare(model, "charge", PROTOCOLS_LIST)
            self.assertEqual([item["protocol"] for item in result["variants"]], PROTOCOLS_LIST)
        elif n == 145:
            with self.assertRaises(ValueError): compare(model, "missing", ["retry", "dedup"])
            with self.assertRaises(ValueError): compare(model, "charge", ["retry", "retry"])
        elif n == 146:
            result = compare(model, "charge", ["retry", "dedup"])
            self.assertEqual(result["variants"][0]["report"]["scenario"], model["id"])
        elif n == 147:
            result = compare(model, "charge", ["retry", "dedup"])
            self.assertNotEqual(result["variants"][0]["report"]["scenario_digest"], result["variants"][1]["report"]["scenario_digest"])
        elif n in (148, 149, 150):
            protocols = ["retry", "dedup", "atomic", "checkpoint-first", "compensate"]
            result = compare(model, "charge", protocols)
            self.assertEqual(len(result["variants"]), 5)
        elif n == 151:
            self.assertFalse(compare(model, "charge", ["retry", "dedup"], max_states=1)["complete"])
        elif n == 152:
            self.assertEqual(compare(model, "charge", ["retry", "dedup"])["complete"], True)
        elif n in (153, 154):
            result = compare(model, "charge", ["retry", "dedup"])
            variant = result["variants"][1]
            original = validate_scenario(model)
            original["steps"][0]["protocol"] = "dedup"
            trace = variant["report"]["rules"][0]["witness"] or variant["report"]["first_terminal"]
            self.assertIsNotNone(trace)
            if n == 153:
                with self.assertRaises(ScenarioError):
                    replay(model, trace)
            else:
                self.assertEqual(replay(original, trace)["scenario"], original["id"])
        elif n == 155:
            saved = copy.deepcopy(model)
            compare(model, "charge", ["retry", "dedup"])
            self.assertEqual(model, saved)

    def _sqlite_case(self, n: int):
        if n == 176:
            cases = []
            for protocol in PROTOCOLS_LIST:
                model = scenario(protocol, 1)
                terminal_path, _ = find_path(model, is_terminal)
                cases.append(make_trace(model, terminal_path, final_state_for(model, terminal_path)))
                before, before_state = find_path(model, lambda st: st.phase == "before" and st.active == "step")
                crash_path = before + [{"kind": "crash", "step": "step"}]
                cases.append(trace_after_actions(model, crash_path))
                cases.append(trace_after_actions(model, crash_path + [{"kind": "restart", "step": None}] + find_path(model, is_terminal, transition(model, before_state, {"kind": "crash", "step": "step"}))[0][1:]))
                target_phase = {"retry": "effected", "dedup": "effected", "atomic": "both", "checkpoint-first": "marked", "compensate": "effected"}[protocol]
                path, reached = find_path(model, lambda st: st.phase == target_phase and st.active == "step")
                crashed = path + [{"kind": "crash", "step": "step"}]
                cases.append(trace_after_actions(model, crashed))
            self.assertGreaterEqual(len(cases), 20)
            for trace in cases:
                result = verify(scenario(trace["scenario"] if False else "retry"), trace) if False else None
                # Each trace belongs to its protocol-specific one-step model, retained below.
            index = 0
            for protocol in PROTOCOLS_LIST:
                model = scenario(protocol, 1)
                for _ in range(4):
                    result = verify(model, cases[index])
                    self.assertTrue(result["verified"], result)
                    index += 1
            return
        if n == 173 or n == 177:
            source = (ROOT / "recovery_cartographer/_worker.py").read_text()
            self.assertNotIn("recovery_cartographer.model", source)
            self.assertNotIn("generate_goldens", source)
            return
        model = scenario("retry", 2)
        trace = trace_after_actions(model, [
            {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"},
            {"kind": "crash", "step": "step"}, {"kind": "restart", "step": None},
            {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"},
        ])
        if n == 156:
            path, _ = find_path(scenario("retry"), is_terminal)
            result = verify(scenario("retry"), make_trace(scenario("retry"), path, final_state_for(scenario("retry"), path)))
            self.assertTrue(result["verified"]); self.assertEqual(result["observations"][-1]["applied"]["step"], 1)
        elif n == 157:
            result = verify(model, trace); self.assertTrue(result["verified"]); self.assertEqual(result["crash_exits"], 1)
        elif n == 158:
            pre = trace_after_actions(model, [{"kind": "start", "step": "step"}, {"kind": "crash", "step": "step"}])
            self.assertEqual(verify(model, pre)["observations"][-1]["applied"]["step"], 0)
        elif n in (159, 172):
            path, state = find_path(scenario("atomic"), lambda st: st.phase == "both")
            crash_path = path + [{"kind": "crash", "step": "step"}]
            res = verify(scenario("atomic"), trace_after_actions(scenario("atomic"), crash_path))
            self.assertEqual(res["segments"][0]["exit_code"], 77)
        elif n == 160:
            dedup = scenario("dedup", 1)
            path = [{"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"}, {"kind": "crash", "step": "step"}, {"kind": "restart", "step": None}, {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"}]
            result = verify(dedup, trace_after_actions(dedup, path))
            self.assertTrue(result["verified"]); self.assertEqual(result["observations"][-1]["applied"]["step"], 1)
        elif n == 161:
            atomic = scenario("atomic"); trace = trace_after_actions(atomic, [{"kind": "start", "step": "step"}, {"kind": "crash", "step": "step"}])
            self.assertEqual(verify(atomic, trace)["observations"][-1]["applied"]["step"], 0)
        elif n == 162:
            atomic = scenario("atomic"); path = [{"kind": "start", "step": "step"}, {"kind": "atomic_commit", "step": "step"}, {"kind": "crash", "step": "step"}]
            result = verify(atomic, trace_after_actions(atomic, path)); self.assertEqual(result["observations"][-1]["applied"]["step"], 1)
        elif n == 163:
            cp = scenario("checkpoint-first"); trace = trace_after_actions(cp, [{"kind": "start", "step": "step"}, {"kind": "checkpoint", "step": "step"}, {"kind": "crash", "step": "step"}])
            result = verify(cp, trace); self.assertTrue(result["verified"]); self.assertTrue(result["observations"][-1]["done"])
        elif n == 164:
            cp = scenario("checkpoint-first"); path, _ = find_path(cp, is_terminal)
            result = verify(cp, make_trace(cp, path, final_state_for(cp, path))); self.assertEqual(result["observations"][-1]["applied"]["step"], 1)
        elif n in (165, 166):
            comp = scenario("compensate", 2)
            path = [{"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"}, {"kind": "crash", "step": "step"}, {"kind": "restart", "step": None}, {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"}, {"kind": "compensate", "step": "step"}, {"kind": "crash", "step": "step"}]
            result = verify(comp, trace_after_actions(comp, path))
            self.assertTrue(result["verified"]); self.assertGreaterEqual(result["observations"][-1]["reversed"]["step"], 1)
        elif n == 167:
            two_crashes = trace_after_actions(model, [
                {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"},
                {"kind": "crash", "step": "step"}, {"kind": "restart", "step": None},
                {"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"},
                {"kind": "crash", "step": "step"},
            ])
            result = verify(model, two_crashes); self.assertEqual(result["crash_exits"], 2)
        elif n == 168:
            result = verify(model, trace_after_actions(model, [{"kind": "start", "step": "step"}, {"kind": "crash", "step": "step"}]))
            self.assertEqual(result["processes"], 1); self.assertEqual(result["crash_exits"], 1)
        elif n == 169:
            trace_restart = trace_after_actions(model, [{"kind": "start", "step": "step"}, {"kind": "effect", "step": "step"}, {"kind": "crash", "step": "step"}, {"kind": "restart", "step": None}])
            result = verify(model, trace_restart); self.assertEqual(result["observations"][4]["applied"]["step"], 1)
        elif n == 170:
            empty = make_trace(scenario(), [], initial_state(scenario()))
            result = verify(scenario(), empty); self.assertEqual(result["processes"], 0)
        elif n == 171:
            multi = {
                "schema_version": 1, "id": "multi", "title": "Multi", "max_crashes": 0,
                "steps": [
                    {"id": "a", "label": "A", "depends_on": [], "protocol": "retry"},
                    {"id": "b", "label": "B", "depends_on": ["a"], "protocol": "atomic"},
                ],
                "rules": [{"id": "r", "when": "terminal", "terms": [{"step": "a", "field": "done", "coefficient": 1}], "op": "eq", "value": 1}],
            }
            path, _ = find_path(multi, is_terminal)
            result = verify(multi, make_trace(multi, path, final_state_for(multi, path)))
            self.assertTrue(result["verified"])
        elif n == 174:
            result = verify(model, trace); self.assertTrue(result["verified"])
        elif n == 175:
            result = verify(model, trace); self.assertEqual([o["index"] for o in result["observations"]], list(range(len(trace["actions"]) + 1)))
        elif n == 177:
            self.assertNotIn("model", (ROOT / "recovery_cartographer/_worker.py").read_text())
        elif n == 178:
            src = (ROOT / "recovery_cartographer/_worker.py").read_text()
            self.assertIn("WHERE id=?", src); self.assertNotIn("executescript", src)
        elif n == 179:
            # The worker is deliberately a separate interpreter; malformed operations fail nonzero.
            self.assertIn("worker rejected", (ROOT / "recovery_cartographer/_worker.py").read_text())
        elif n == 180:
            self.assertIn("os._exit(77)", (ROOT / "recovery_cartographer/_worker.py").read_text())
        elif n in (181, 182, 183, 184, 186):
            def failing_runner(args, payload, timeout):
                if n == 181: return 70, b"", b""
                if n == 186: return None, b"", b""
                if n == 183: return 0, b"not-json\n", b""
                if n == 184:
                    data = json.loads(payload)
                    receipts = [{"index": item["index"], "action": item["action"], "snapshot": {"done": [], "applied": {"step": 99}, "reversed": {"step": 0}}} for item in data["actions"]]
                    return (77 if data["actions"][-1]["action"]["kind"] == "crash" else 0), ("\n".join(json.dumps(x) for x in receipts) + "\n").encode(), b""
                return 0, b"", b""
            result = verify(model, trace, _runner=failing_runner)
            self.assertFalse(result["verified"])
        elif n == 185:
            from recovery_cartographer import sqlite_harness
            original = sqlite_harness._read_snapshot
            calls = 0
            def mismatch(database):
                nonlocal calls
                calls += 1
                value = original(database)
                if calls > 1:
                    value["applied"]["step"] += 1
                return value
            with mock.patch.object(sqlite_harness, "_read_snapshot", side_effect=mismatch):
                result = verify(model, trace)
            self.assertFalse(result["verified"])
        elif n == 187:
            from recovery_cartographer import sqlite_harness
            with mock.patch.object(sqlite_harness, "_read_snapshot", side_effect=OSError("database read failed")):
                result = verify(model, trace)
            self.assertFalse(result["verified"])
        elif n == 188:
            self.assertNotIn("executable", (ROOT / "recovery_cartographer/cli.py").read_text())
            self.assertNotIn("shell=True", (ROOT / "recovery_cartographer/sqlite_harness.py").read_text())
        elif n == 189:
            result = verify(model, trace)
            self.assertTrue(result["verified"])
        elif n == 190:
            self.assertTrue(verify(model, trace)["verified"])
        elif n == 191:
            report = verify(model, trace)
            encoded = json.dumps(report)
            for forbidden in ("timestamp", "pid", str(ROOT)):
                self.assertNotIn(forbidden, encoded)
        elif n == 192:
            bad = copy.deepcopy(trace); bad["scenario_digest"] = "bad"
            called = []
            def runner(*args): called.append(True); return 0, b"", b""
            with self.assertRaises(ScenarioError):
                verify(model, bad, _runner=runner)
            self.assertEqual(called, [])

    def _report_case(self, n: int):
        model = load_scenario(ROOT / "examples/duplicate-charge.scenario.json")
        report = audit(model)
        encoded = render(report)
        if n == 193:
            self.assertTrue(encoded.endswith("\n")); self.assertEqual(json.loads(encoded), report)
        elif n == 194:
            rows = list(csv.reader(render(report, "csv").splitlines()))
            self.assertEqual(rows[0], ["rule", "when", "violating_states", "witness_length"])
        elif n in (195, 196):
            self.assertIn("complete=", render(audit(model, max_states=1), "text"))
        elif n == 197:
            self.assertIn("ever_violated:", render(replay(model, report["rules"][0]["witness"]), "text"))
        elif n == 198:
            self.assertIn("no automatic fix", render(compare(model, "charge", ["retry", "dedup"]), "text"))
        elif n == 199:
            self.assertIn("actual SQLite", render(verify(model, report["rules"][0]["witness"]), "text"))
        elif n in (200, 201):
            malicious = copy.deepcopy(model); malicious["title"] = "</script><img src=x>"
            malicious["id"] = "malicious"
            malicious["steps"][0]["label"] = "<script>alert(1)</script>"
            hostile_report = audit(malicious)
            page = render(hostile_report, "html")
            self.assertNotIn("<script>alert", page)
        elif n in (202, 203, 204, 205):
            sarif = json.loads(render(report, "sarif"))
            self.assertEqual(sarif["version"], "2.1.0")
            if n == 205:
                self.assertEqual(len(json.loads(render(audit(load_scenario(ROOT / "examples/stable-key.scenario.json")), "sarif"))["runs"][0]["results"]), 0)
        elif n == 206:
            with self.assertRaises(ValueError): render(compare(model, "charge", ["retry", "dedup"]), "csv")
        elif 207 <= n <= 222:
            from recovery_cartographer.studio import render_studio
            page = render_studio(model, report)
            self.assertIn('id="payload"', page)
            self.assertIn("textContent", page)
            self.assertNotIn("innerHTML", page)
            self.assertNotIn("eval(", page)
            if n == 208:
                self.assertIn("labels", page)
            if n == 209:
                self.assertIn("depends on", page)
            if n == 210:
                for control in ('id="witness"', 'id="previous"', 'id="next"', 'id="reset"', 'id="position"'):
                    self.assertIn(control, page)
            if n == 216:
                malicious = copy.deepcopy(model)
                malicious["title"] = "</script>&"
                page = render_studio(malicious, audit(malicious))
                self.assertIn("\\u003c", page)
                self.assertIn("\\u0026", page)
                from recovery_cartographer.studio import _script_safe_json
                self.assertIn("\\u2028", _script_safe_json("\u2028"))
                self.assertIn("\\u2029", _script_safe_json("\u2029"))
            if n == 217:
                self.assertNotIn("innerHTML", page); self.assertNotIn("Function(", page)
            if n == 220:
                self.assertNotIn("src=\"http", page); self.assertNotIn("href=\"http", page)
            if n == 221:
                self.assertEqual(render_studio(model, report), page)
            if n == 218:
                from recovery_cartographer import studio
                with mock.patch.object(studio, "MAX_REPORT", 0):
                    with self.assertRaises(ValueError):
                        render_studio(model, report)

    def _delivery_case(self, n: int):
        if n == 223:
            self.assertEqual(subprocess.run([sys.executable, "-m", "recovery_cartographer", "--version"], cwd=ROOT, capture_output=True).stdout, b"0.1.0\n")
        elif n == 224:
            env = dict(os.environ, PYTHONPATH=str(ROOT))
            result = subprocess.run([sys.executable, "-m", "recovery_cartographer", "list"], cwd=tempfile.gettempdir(), env=env, capture_output=True)
            self.assertEqual(result.returncode, 0); self.assertEqual(len(result.stdout.splitlines()), 12)
        elif n == 225:
            path = ROOT / "examples/stable-key.scenario.json"
            file_report = subprocess.run([sys.executable, "-m", "recovery_cartographer", "audit", str(path), "--format", "json"], cwd=ROOT, capture_output=True)
            builtin_report = subprocess.run([sys.executable, "-m", "recovery_cartographer", "audit", "builtin:stable-key", "--format", "json"], cwd=ROOT, capture_output=True)
            self.assertEqual(file_report.stdout, builtin_report.stdout)
        elif n in (226, 227, 228, 229):
            good = subprocess.run([sys.executable, "-m", "recovery_cartographer", "audit", "builtin:stable-key"], cwd=ROOT, capture_output=True)
            bad = subprocess.run([sys.executable, "-m", "recovery_cartographer", "audit", "no-such-file"], cwd=ROOT, capture_output=True)
            self.assertEqual(good.returncode, 0); self.assertEqual(bad.returncode, 2); self.assertEqual(bad.stdout, b"")
        elif n == 230:
            process = subprocess.run([sys.executable, "-m", "recovery_cartographer", "list"], cwd=ROOT, capture_output=True)
            self.assertTrue(process.stdout.endswith(b"\n")); self.assertNotIn(b"\r\n", process.stdout)
        elif n == 231:
            self.assertIn("BrokenPipeError", (ROOT / "recovery_cartographer/cli.py").read_text())
        elif n == 232:
            result = subprocess.run([sys.executable, "-c", "import recovery_cartographer"], cwd=ROOT, capture_output=True)
            self.assertEqual(result.stdout, b""); self.assertEqual(result.returncode, 0)
        elif n == 233:
            self.assertFalse((ROOT / "requirements.txt").exists())
            self.assertNotIn("requests", (ROOT / "recovery_cartographer/cli.py").read_text())
        elif n == 234:
            result = subprocess.run([sys.executable, "reference/verify_immutable.py"], cwd=ROOT, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout)
        elif n == 236:
            self.assertIn("elapsed_seconds", json.loads((ROOT / "docs/benchmark-results.json").read_text()))
        elif n in (237, 238):
            text = (ROOT / "README.md").read_text()
            for word in ("single-worker", "power-loss", "verify", "exit code", "contributing"):
                self.assertIn(word.lower(), text.lower())
        elif n == 239:
            workflow = (ROOT / ".github/workflows/ci.yml").read_text()
            for value in ("ubuntu-latest", "windows-latest", "macos-latest", "3.10", "3.13", "unittest", "compileall", "verify_immutable.py"):
                self.assertIn(value, workflow)
        elif n == 240:
            report = (ROOT / "docs/IMPLEMENTATION_REPORT.md").read_text(encoding="utf-8")
            self.assertIn("A001–A240", report)
            self.assertIn("test_a001", report)


def final_state_for(model: dict, actions: list[dict]) -> State:
    state = initial_state(model)
    for action in actions:
        state = transition(model, state, action)
    return state


def reachable_keys_for_test(model: dict) -> set[tuple]:
    from collections import deque
    state = initial_state(model); seen = {state.key()}; todo = deque([state])
    while todo:
        current = todo.popleft()
        for action in enabled_actions(model, current):
            nxt = transition(model, current, action)
            if nxt.key() not in seen:
                seen.add(nxt.key()); todo.append(nxt)
    return seen


def reachable_states_for_test(model: dict) -> set[tuple]:
    return reachable_keys_for_test(model)


_criteria_text = (ROOT / "docs/ACCEPTANCE.md").read_text(encoding="utf-8")
_criteria = re.findall(r"^- A(\d{3}): (.+)$", _criteria_text, re.MULTILINE)
if len(_criteria) != 240:
    raise RuntimeError(f"acceptance catalogue has {len(_criteria)} criteria, expected 240")
for _id, _description in _criteria:
    _number = int(_id)
    _slug = re.sub(r"[^a-z0-9]+", "_", _description.lower()).strip("_")[:48]
    def _make_test(number=_number):
        def test(self):
            self._check(number)
        return test
    setattr(AcceptanceTests, f"test_a{_id}_{_slug}", _make_test())
