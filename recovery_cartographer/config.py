"""Strict scenario loading, validation, normalization, and hashing."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import stat
from pathlib import Path
from typing import Any, Mapping

MAX_INPUT = 128 * 1024
PROTOCOLS = ("retry", "dedup", "atomic", "checkpoint-first", "compensate")
FIELDS = ("applied", "reversed", "net", "done")
ID_RE = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,31}\Z", re.ASCII)


class ScenarioError(ValueError):
    """Raised when scenario input violates the normative schema."""


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False
    ).encode("ascii")


def digest_scenario(scenario: Mapping[str, Any]) -> str:
    return hashlib.sha256(canonical_bytes(scenario)).hexdigest()


def _reject_float(value: str) -> None:
    raise ScenarioError(f"floating-point number is not permitted: {value}")


def _reject_constant(value: str) -> None:
    raise ScenarioError(f"non-finite number is not permitted: {value}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScenarioError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _scan_json(value: Any) -> None:
    count = 0

    def visit(item: Any, depth: int) -> None:
        nonlocal count
        count += 1
        if count > 8000:
            raise ScenarioError("JSON contains more than 8000 values")
        if depth > 24:
            raise ScenarioError("JSON nesting exceeds 24 levels")
        if isinstance(item, str):
            if len(item) > 1024:
                raise ScenarioError("JSON string exceeds 1024 characters")
            try:
                item.encode("utf-8")
            except UnicodeEncodeError as exc:
                raise ScenarioError("unpaired surrogate in JSON string") from exc
        elif isinstance(item, dict):
            for key, child in item.items():
                visit(key, depth + 1)
                visit(child, depth + 1)
        elif isinstance(item, list):
            for child in item:
                visit(child, depth + 1)

    visit(value, 0)


def _integer(value: Any, name: str, low: int, high: int) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ScenarioError(f"{name} must be an integer from {low} through {high}")
    return value


def _keys(value: Any, expected: set[str], name: str) -> None:
    if not isinstance(value, dict):
        raise ScenarioError(f"{name} must be an object")
    missing, extra = expected - value.keys(), value.keys() - expected
    if missing or extra:
        bits = []
        if missing:
            bits.append("missing " + ", ".join(sorted(missing)))
        if extra:
            bits.append("unknown " + ", ".join(sorted(extra)))
        raise ScenarioError(f"{name}: {'; '.join(bits)}")


def _identifier(value: Any, name: str) -> str:
    if not isinstance(value, str) or not ID_RE.fullmatch(value):
        raise ScenarioError(f"{name} must match [A-Za-z][A-Za-z0-9_-]{{0,31}}")
    return value


def _label(value: Any, name: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= 120 or not value.isprintable():
        raise ScenarioError(f"{name} must contain 1..120 printable characters")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ScenarioError(f"{name} contains an unpaired surrogate") from exc
    return value


def validate_scenario(value: Mapping[str, Any]) -> dict[str, Any]:
    """Return a validated defensive normalized copy of a scenario mapping."""
    if not isinstance(value, Mapping):
        raise ScenarioError("scenario must be an object")
    source = copy.deepcopy(dict(value))
    _scan_json(source)
    _keys(source, {"schema_version", "id", "title", "max_crashes", "steps", "rules"}, "scenario")
    if _integer(source["schema_version"], "schema_version", 1, 1) != 1:
        raise ScenarioError("unsupported schema_version")
    scenario_id = _identifier(source["id"], "id")
    title = _label(source["title"], "title")
    crashes = _integer(source["max_crashes"], "max_crashes", 0, 3)
    steps = source["steps"]
    if not isinstance(steps, list) or not 1 <= len(steps) <= 8:
        raise ScenarioError("steps must contain 1..8 entries")
    normalized_steps: list[dict[str, Any]] = []
    ids: set[str] = set()
    for index, item in enumerate(steps):
        name = f"steps[{index}]"
        _keys(item, {"id", "label", "depends_on", "protocol"}, name)
        sid = _identifier(item["id"], f"{name}.id")
        if sid in ids:
            raise ScenarioError(f"duplicate step id: {sid}")
        ids.add(sid)
        label = _label(item["label"], f"{name}.label")
        protocol = item["protocol"]
        if not isinstance(protocol, str) or protocol not in PROTOCOLS:
            raise ScenarioError(f"{name}.protocol is unsupported")
        deps = item["depends_on"]
        if not isinstance(deps, list):
            raise ScenarioError(f"{name}.depends_on must be an array")
        checked_deps = [_identifier(dep, f"{name}.depends_on") for dep in deps]
        if len(set(checked_deps)) != len(checked_deps):
            raise ScenarioError(f"{name}.depends_on contains duplicates")
        normalized_steps.append(
            {"id": sid, "label": label, "depends_on": checked_deps, "protocol": protocol}
        )
    for item in normalized_steps:
        for dep in item["depends_on"]:
            if dep not in ids:
                raise ScenarioError(f"unknown dependency {dep!r} in step {item['id']}")
            if dep == item["id"]:
                raise ScenarioError(f"step {item['id']} depends on itself")
        item["depends_on"].sort()
    indegree = {sid: 0 for sid in ids}
    followers = {sid: [] for sid in ids}
    for item in normalized_steps:
        indegree[item["id"]] = len(item["depends_on"])
        for dep in item["depends_on"]:
            followers[dep].append(item["id"])
    ready = sorted(sid for sid, degree in indegree.items() if degree == 0)
    visited = 0
    while ready:
        sid = ready.pop(0)
        visited += 1
        for child in followers[sid]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    if visited != len(ids):
        raise ScenarioError("step dependencies must form a DAG")

    rules = source["rules"]
    if not isinstance(rules, list) or not 1 <= len(rules) <= 24:
        raise ScenarioError("rules must contain 1..24 entries")
    normalized_rules: list[dict[str, Any]] = []
    rule_ids: set[str] = set()
    for index, item in enumerate(rules):
        name = f"rules[{index}]"
        _keys(item, {"id", "when", "terms", "op", "value"}, name)
        rid = _identifier(item["id"], f"{name}.id")
        if rid in rule_ids:
            raise ScenarioError(f"duplicate rule id: {rid}")
        rule_ids.add(rid)
        when, op = item["when"], item["op"]
        if when not in ("always", "terminal"):
            raise ScenarioError(f"{name}.when is unsupported")
        if op not in ("le", "ge", "eq"):
            raise ScenarioError(f"{name}.op is unsupported")
        terms = item["terms"]
        if not isinstance(terms, list) or not 1 <= len(terms) <= 8:
            raise ScenarioError(f"{name}.terms must contain 1..8 entries")
        normalized_terms: list[dict[str, Any]] = []
        seen_terms: set[tuple[str, str]] = set()
        for tindex, term in enumerate(terms):
            tname = f"{name}.terms[{tindex}]"
            _keys(term, {"step", "field", "coefficient"}, tname)
            step = _identifier(term["step"], f"{tname}.step")
            field = term["field"]
            if step not in ids:
                raise ScenarioError(f"{tname}.step is unknown")
            if field not in FIELDS:
                raise ScenarioError(f"{tname}.field is unsupported")
            key = (step, field)
            if key in seen_terms:
                raise ScenarioError(f"{name}.terms contains a duplicate step/field pair")
            seen_terms.add(key)
            coefficient = _integer(term["coefficient"], f"{tname}.coefficient", -100, 100)
            if coefficient == 0:
                raise ScenarioError(f"{tname}.coefficient cannot be zero")
            normalized_terms.append({"step": step, "field": field, "coefficient": coefficient})
        normalized_terms.sort(key=lambda t: (t["step"], t["field"]))
        normalized_rules.append(
            {
                "id": rid,
                "when": when,
                "terms": normalized_terms,
                "op": op,
                "value": _integer(item["value"], f"{name}.value", -1_000_000, 1_000_000),
            }
        )
    normalized_steps.sort(key=lambda step: step["id"])
    normalized_rules.sort(key=lambda rule: rule["id"])
    return {
        "schema_version": 1,
        "id": scenario_id,
        "title": title,
        "max_crashes": crashes,
        "steps": normalized_steps,
        "rules": normalized_rules,
    }


def load_scenario(source: Any) -> dict[str, Any]:
    """Load scenario JSON from a path, bytes, or mapping and normalize it."""
    if isinstance(source, Mapping):
        return validate_scenario(source)
    if isinstance(source, (str, os.PathLike)):
        path = Path(source)
        try:
            info = path.stat()
            if not stat.S_ISREG(info.st_mode):
                raise ScenarioError("scenario input must be a regular file")
            with path.open("rb") as stream:
                raw = stream.read(MAX_INPUT + 1)
        except OSError as exc:
            raise ScenarioError(f"cannot read scenario: {exc.strerror or exc}") from exc
    elif isinstance(source, bytes):
        raw = source
    else:
        raise ScenarioError("scenario source must be a path, bytes, or mapping")
    if len(raw) > MAX_INPUT:
        raise ScenarioError("scenario exceeds 128 KiB")
    try:
        text = raw.decode("utf-8-sig")
        value = json.loads(
            text,
            object_pairs_hook=_pairs,
            parse_float=_reject_float,
            parse_constant=_reject_constant,
        )
    except ScenarioError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        raise ScenarioError(f"invalid scenario JSON: {exc}") from exc
    return validate_scenario(value)
