"""Strict trace validation, construction, and replay."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any

from .config import MAX_INPUT, ScenarioError, _scan_json, canonical_bytes, digest_scenario, validate_scenario
from .model import enabled_actions, initial_state, is_terminal, rule_violations, transition
from .state import State, state_from_json


def _trace_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScenarioError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_trace(source: Any) -> dict[str, Any]:
    if isinstance(source, dict):
        trace = copy.deepcopy(source)
    elif isinstance(source, (str, os.PathLike)):
        path = Path(source)
        try:
            if not path.is_file():
                raise ScenarioError("trace input must be a regular file")
            with path.open("rb") as stream:
                raw = stream.read(MAX_INPUT + 1)
        except OSError as exc:
            raise ScenarioError(f"cannot read trace: {exc.strerror or exc}") from exc
        if len(raw) > MAX_INPUT:
            raise ScenarioError("trace exceeds 128 KiB")
        try:
            trace = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_trace_pairs)
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
            raise ScenarioError(f"invalid trace JSON: {exc}") from exc
    elif isinstance(source, bytes):
        if len(source) > MAX_INPUT:
            raise ScenarioError("trace exceeds 128 KiB")
        try:
            trace = json.loads(source.decode("utf-8-sig"), object_pairs_hook=_trace_pairs)
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
            raise ScenarioError(f"invalid trace JSON: {exc}") from exc
    else:
        raise ScenarioError("trace source must be a path, bytes, or object")
    _scan_json(trace)
    if len(canonical_bytes(trace)) > MAX_INPUT:
        raise ScenarioError("trace exceeds 128 KiB")
    if not isinstance(trace, dict) or set(trace) != {
        "schema_version", "scenario", "scenario_digest", "actions", "final_state"
    }:
        raise ScenarioError("trace must contain exactly the required fields")
    if type(trace["schema_version"]) is not int or trace["schema_version"] != 1:
        raise ScenarioError("unsupported trace schema_version")
    if type(trace["scenario"]) is not str or type(trace["scenario_digest"]) is not str:
        raise ScenarioError("trace scenario and digest must be strings")
    if not isinstance(trace["actions"], list) or len(trace["actions"]) > 128:
        raise ScenarioError("trace.actions must contain at most 128 actions")
    for action in trace["actions"]:
        if not isinstance(action, dict) or set(action) != {"kind", "step"}:
            raise ScenarioError("each trace action must contain exactly kind and step")
        if type(action["kind"]) is not str or (
            action["step"] is not None and type(action["step"]) is not str
        ):
            raise ScenarioError("trace action kind/step has invalid type")
    return trace


def make_trace(scenario: dict[str, Any], actions: list[dict[str, Any]], final_state: State) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    return {
        "schema_version": 1,
        "scenario": scenario["id"],
        "scenario_digest": digest_scenario(scenario),
        "actions": copy.deepcopy(actions),
        "final_state": final_state.to_json(),
    }


def replay(scenario: dict[str, Any], trace_source: Any) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    trace = load_trace(trace_source)
    digest = digest_scenario(scenario)
    if trace["scenario"] != scenario["id"] or trace["scenario_digest"] != digest:
        raise ScenarioError("trace scenario id or digest does not match normalized scenario")
    ids = tuple(step["id"] for step in scenario["steps"])
    try:
        declared_final = state_from_json(trace["final_state"], ids)
        state = initial_state(scenario)
        frames = [{
            "index": 0,
            "action": None,
            "state": state.to_json(),
            "violations": list(rule_violations(scenario, state)),
        }]
        for index, raw_action in enumerate(trace["actions"], 1):
            state = transition(scenario, state, raw_action)
            frames.append({
                "index": index,
                "action": {"kind": raw_action["kind"], "step": raw_action["step"]},
                "state": state.to_json(),
                "violations": list(rule_violations(scenario, state)),
            })
    except (ValueError, TypeError, KeyError) as exc:
        raise ScenarioError(f"invalid trace replay: {exc}") from exc
    if state != declared_final or state.to_json() != trace["final_state"]:
        raise ScenarioError("trace final_state does not match replayed state")
    return {
        "schema_version": 1,
        "mode": "replay",
        "scenario": scenario["id"],
        "scenario_digest": digest,
        "trace": trace,
        "frames": frames,
        "terminal": is_terminal(state),
        "ever_violated": any(frame["violations"] for frame in frames),
    }


def extract_witness(
    scenario: dict[str, Any], rule_id: str | None = None, terminal: bool = False
) -> dict[str, Any]:
    from .search import audit

    report = audit(scenario)
    if not report["complete"]:
        raise ScenarioError("cannot extract a witness from incomplete search")
    if terminal:
        trace = report["first_terminal"]
    else:
        rule = next((item for item in report["rules"] if item["id"] == rule_id), None)
        if rule is None:
            raise ScenarioError(f"unknown rule: {rule_id}")
        trace = rule["witness"]
    if trace is None:
        raise ScenarioError("requested witness does not exist")
    return trace
