"""Protocol variant comparison."""

from __future__ import annotations

import copy
from typing import Any, Iterable

from .config import PROTOCOLS, validate_scenario
from .search import audit


def compare(
    scenario: dict[str, Any],
    step_id: str,
    protocols: Iterable[str],
    max_states: int = 50_000,
    max_edges: int = 200_000,
) -> dict[str, Any]:
    base = validate_scenario(scenario)
    if type(step_id) is not str or step_id not in {step["id"] for step in base["steps"]}:
        raise ValueError(f"unknown step: {step_id}")
    selected = list(protocols)
    if not 2 <= len(selected) <= 5 or len(set(selected)) != len(selected):
        raise ValueError("choose 2..5 unique protocols")
    if any(type(protocol) is not str or protocol not in PROTOCOLS for protocol in selected):
        raise ValueError("unsupported protocol")
    order = {protocol: index for index, protocol in enumerate(PROTOCOLS)}
    variants = []
    for protocol in sorted(selected, key=order.__getitem__):
        variant = copy.deepcopy(base)
        for step in variant["steps"]:
            if step["id"] == step_id:
                step["protocol"] = protocol
                break
        variants.append({
            "protocol": protocol,
            "report": audit(variant, max_states=max_states, max_edges=max_edges),
        })
    return {
        "schema_version": 1,
        "mode": "compare",
        "scenario": base["id"],
        "step": step_id,
        "variants": variants,
        "complete": all(item["report"]["complete"] for item in variants),
    }
