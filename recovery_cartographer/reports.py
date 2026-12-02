"""Deterministic output renderers for audit and replay results."""

from __future__ import annotations

import csv
import html
import io
import json
from copy import deepcopy
from typing import Any

from .config import canonical_bytes

MAX_REPORT = 4 * 1024 * 1024


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"


def render(report: dict[str, Any], format: str = "json") -> str:
    """Render a report without mutating it."""
    snapshot = deepcopy(report)
    if len(canonical_bytes(snapshot)) > MAX_REPORT:
        raise ValueError("report exceeds 4 MiB")
    if format == "json":
        return json_text(snapshot)
    if format == "text":
        return _text(snapshot)
    if format == "csv":
        if snapshot.get("mode") != "audit":
            raise ValueError("CSV is supported only for audit reports")
        stream = io.StringIO(newline="")
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("rule", "when", "violating_states", "witness_length"))
        for rule in snapshot["rules"]:
            trace = rule["witness"]
            writer.writerow((
                rule["id"], rule["when"], rule["violating_states"],
                "" if trace is None else len(trace["actions"]),
            ))
        return stream.getvalue()
    if format == "sarif":
        if snapshot.get("mode") != "audit":
            raise ValueError("SARIF is supported only for audit reports")
        return json_text(_sarif(snapshot))
    if format == "html":
        data = html.escape(json_text(snapshot), quote=False)
        title = html.escape(f"Recovery Cartographer: {snapshot.get('mode', 'report')}")
        return (
            "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>{title}</title>"
            "<style>body{font:16px system-ui;max-width:72rem;margin:2rem auto;padding:0 1rem}"
            "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f8;padding:1rem}</style>"
            f"</head><body><h1>{title}</h1><pre>{data}</pre></body></html>\n"
        )
    raise ValueError(f"unsupported report format: {format}")


def _trace_text(trace: dict[str, Any] | None) -> list[str]:
    if trace is None:
        return ["  witness: none observed"]
    lines = [f"  shortest witness: {len(trace['actions'])} actions"]
    for index, action in enumerate(trace["actions"]):
        lines.append(f"    {index + 1}. {action['kind']}({action['step'] or '-'})")
    return lines


def _text(report: dict[str, Any]) -> str:
    mode = report.get("mode")
    lines = [f"Recovery Cartographer {mode}: {report.get('scenario', '')}"]
    if mode == "audit":
        lines.extend([
            f"verdict: {report['verdict']} (complete={str(report['complete']).lower()}, limit={report['limit'] or 'none'})",
            f"states: {report['states']}  edges: {report['edges']}  max depth: {report['max_depth']}",
            f"terminals: {report['terminals']}  terminal violations: {report['terminal_violations']}  deadlocks: {report['deadlocks']}",
        ])
        for rule in report["rules"]:
            lines.append(f"rule {rule['id']} ({rule['when']}): {rule['violating_states']} violating states")
            lines.extend(_trace_text(rule["witness"]))
        if report["first_terminal"] is not None:
            lines.append("first terminal:")
            lines.extend(_trace_text(report["first_terminal"]))
        if report["first_deadlock"] is not None:
            lines.append("first deadlock:")
            lines.extend(_trace_text(report["first_deadlock"]))
        if not report["complete"]:
            lines.append("incomplete exploration: no global safety conclusion is available")
    elif mode == "replay":
        lines.extend([
            f"terminal: {str(report['terminal']).lower()}",
            f"ever_violated: {str(report['ever_violated']).lower()}",
            f"frames: {len(report['frames'])}",
        ])
        for frame in report["frames"]:
            if frame["action"] is not None:
                lines.append(f"{frame['index']}. {frame['action']['kind']}({frame['action']['step'] or '-'}) violations={','.join(frame['violations']) or 'none'}")
    elif mode == "compare":
        lines.append(f"step: {report['step']}  complete: {str(report['complete']).lower()}")
        for item in report["variants"]:
            audit = item["report"]
            lines.append(f"{item['protocol']}: {audit['verdict']}, states={audit['states']}, transient violations={sum(r['violating_states'] for r in audit['rules'] if r['when']=='always')}, terminal violations={audit['terminal_violations']}")
        lines.append("Variants expose model tradeoffs; no automatic fix or ranking is implied.")
    elif mode == "verify":
        lines.extend([
            f"actual SQLite/process verification: {str(report['verified']).lower()}",
            f"terminal: {str(report['terminal']).lower()}  ever_violated: {str(report['ever_violated']).lower()}",
            f"child processes: {report['processes']}  observed crash exits: {report['crash_exits']}",
            f"SQL observations: {len(report['observations'])}  mismatches: {len(report['mismatches'])}",
        ])
        if report["error"]:
            lines.append(f"verification error: {report['error']}")
    else:
        lines.append(json_text(report).rstrip())
    return "\n".join(lines) + "\n"


def _sarif(report: dict[str, Any]) -> dict[str, Any]:
    rules = [item for item in report["rules"] if item["witness"] is not None]
    descriptors = [{"id": item["id"], "name": item["id"]} for item in rules]
    results = []
    for item in rules:
        witness = item["witness"]
        results.append({
            "ruleId": item["id"],
            "level": "error",
            "message": {"text": f"Invariant violated; shortest observed trace has {len(witness['actions'])} actions."},
            "properties": {
                "scenario": report["scenario"],
                "scenario_digest": report["scenario_digest"],
                "complete": report["complete"],
                "limit": report["limit"],
                "verdict": report["verdict"],
                "witness": witness,
            },
        })
    run: dict[str, Any] = {
        "tool": {"driver": {"name": "Recovery Cartographer", "rules": descriptors}},
        "results": results,
    }
    if not report["complete"]:
        run["invocations"] = [{
            "executionSuccessful": False,
            "toolExecutionNotifications": [{
                "level": "warning",
                "message": {"text": f"Exploration incomplete at {report['limit']} limit; no pass conclusion."},
            }],
        }]
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [run],
    }
