"""Independent SQLite action interpreter; intentionally does not import the model."""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from typing import Any


def _snapshot(connection: sqlite3.Connection) -> dict[str, Any]:
    rows = connection.execute(
        "SELECT id, done, applied, reversed FROM steps ORDER BY id"
    ).fetchall()
    return {
        "done": [row[0] for row in rows if row[1]],
        "applied": {row[0]: row[2] for row in rows},
        "reversed": {row[0]: row[3] for row in rows},
    }


def _apply(connection: sqlite3.Connection, payload: dict[str, Any], action: dict[str, Any], volatile: dict[str, Any]) -> None:
    steps = {step["id"]: step for step in payload["scenario"]["steps"]}
    kind, step_id = action["kind"], action["step"]
    phase, active = volatile["phase"], volatile["active"]
    if kind == "start":
        if phase != "idle" or step_id not in steps:
            raise ValueError("worker rejected start precondition")
        row = connection.execute("SELECT done FROM steps WHERE id=?", (step_id,)).fetchone()
        if row is None or row[0]:
            raise ValueError("worker rejected completed or unknown step")
        dependencies = steps[step_id]["depends_on"]
        for dependency in dependencies:
            dep = connection.execute("SELECT done FROM steps WHERE id=?", (dependency,)).fetchone()
            if dep is None or not dep[0]:
                raise ValueError("worker rejected unmet dependency")
        volatile.update(phase="before", active=step_id)
        return
    if kind == "restart":
        if phase != "down":
            raise ValueError("worker rejected restart precondition")
        volatile.update(phase="idle", active=None)
        return
    if kind == "crash":
        if phase not in ("before", "effected", "marked", "compensated", "both") or step_id != active:
            raise ValueError("worker rejected crash precondition")
        volatile.update(phase="down", active=None)
        return
    if step_id != active or active not in steps:
        raise ValueError("worker rejected active step")
    protocol = steps[active]["protocol"]

    def transaction(sql: str, params: tuple[Any, ...]) -> None:
        connection.execute("BEGIN IMMEDIATE")
        try:
            connection.execute(sql, params)
            connection.commit()
        except BaseException:
            connection.rollback()
            raise

    if kind == "effect":
        if (phase == "before" and protocol in ("retry", "dedup", "compensate")):
            if protocol == "dedup":
                transaction("UPDATE steps SET applied=applied+1 WHERE id=? AND applied=0", (active,))
            else:
                transaction("UPDATE steps SET applied=applied+1 WHERE id=?", (active,))
            volatile["phase"] = "effected"
        elif phase == "marked" and protocol == "checkpoint-first":
            transaction("UPDATE steps SET applied=applied+1 WHERE id=?", (active,))
            volatile["phase"] = "both"
        else:
            raise ValueError("worker rejected effect precondition")
    elif kind == "checkpoint":
        if phase == "before" and protocol == "checkpoint-first":
            transaction("UPDATE steps SET done=1 WHERE id=?", (active,))
            volatile["phase"] = "marked"
        elif phase == "effected" and protocol in ("retry", "dedup"):
            transaction("UPDATE steps SET done=1 WHERE id=?", (active,))
            volatile["phase"] = "both"
        elif phase == "compensated" and protocol == "compensate":
            transaction("UPDATE steps SET done=1 WHERE id=?", (active,))
            volatile["phase"] = "both"
        else:
            raise ValueError("worker rejected checkpoint precondition")
    elif kind == "compensate" and phase == "effected" and protocol == "compensate":
        transaction(
            "UPDATE steps SET reversed=reversed+MAX(0, applied-reversed-1) WHERE id=?",
            (active,),
        )
        volatile["phase"] = "compensated"
    elif kind == "atomic_commit" and phase == "before" and protocol == "atomic":
        connection.execute("BEGIN IMMEDIATE")
        try:
            connection.execute("UPDATE steps SET applied=applied+1, done=1 WHERE id=?", (active,))
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        volatile["phase"] = "both"
    elif kind == "finish" and phase == "both":
        volatile.update(phase="idle", active=None)
    else:
        raise ValueError("worker rejected action precondition")


def main() -> int:
    payload = json.loads(sys.stdin.buffer.read(1_048_577).decode("utf-8"))
    if set(payload) != {"database", "scenario", "actions"}:
        raise ValueError("invalid worker request")
    connection = sqlite3.connect(payload["database"], timeout=5)
    connection.execute("PRAGMA synchronous=FULL")
    volatile = {"phase": "idle", "active": None}
    for entry in payload["actions"]:
        action, index = entry["action"], entry["index"]
        _apply(connection, payload, action, volatile)
        snapshot = _snapshot(connection)
        sys.stdout.write(json.dumps(
            {"index": index, "action": action, "snapshot": snapshot},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        ) + "\n")
        sys.stdout.flush()
        if action["kind"] == "crash":
            os._exit(77)
    connection.close()
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        sys.stderr.write(f"worker error: {exc}\n")
        raise SystemExit(70)
