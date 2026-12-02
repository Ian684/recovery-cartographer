"""Actual child-process and SQLite replay verification."""

from __future__ import annotations

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

from .config import ScenarioError, validate_scenario
from .traces import replay

MAX_STREAM = 1_048_576
TIMEOUT_SECONDS = 10.0


def _read_snapshot(database: Path) -> dict[str, Any]:
    connection = sqlite3.connect(database, timeout=5)
    try:
        rows = connection.execute(
            "SELECT id, done, applied, reversed FROM steps ORDER BY id"
        ).fetchall()
        return {
            "done": [row[0] for row in rows if row[1]],
            "applied": {row[0]: row[2] for row in rows},
            "reversed": {row[0]: row[3] for row in rows},
        }
    finally:
        connection.close()


def _state_snapshot(state: dict[str, Any]) -> dict[str, Any]:
    return {name: state[name] for name in ("done", "applied", "reversed")}


def _invoke(args: list[str], payload: bytes, timeout: float) -> tuple[int | None, bytes, bytes]:
    child_env = {"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    for key in ("SYSTEMROOT", "WINDIR"):
        if key in os.environ:
            child_env[key] = os.environ[key]
    process = subprocess.Popen(
        args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        shell=False, cwd=Path(__file__).resolve().parents[1], env=child_env,
    )
    try:
        stdout, stderr = process.communicate(payload, timeout=timeout)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            stdout, stderr = process.communicate(timeout=1)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
        return None, stdout, stderr
    return process.returncode, stdout, stderr


def verify(
    scenario: dict[str, Any],
    trace_source: Any,
    *,
    _runner: Callable[[list[str], bytes, float], tuple[int | None, bytes, bytes]] | None = None,
    _timeout: float = TIMEOUT_SECONDS,
) -> dict[str, Any]:
    scenario = validate_scenario(scenario)
    replayed = replay(scenario, trace_source)
    trace = replayed["trace"]
    actions = trace["actions"]
    observations: list[dict[str, Any]] = []
    segments: list[dict[str, Any]] = []
    mismatches: list[dict[str, Any]] = []
    processes = crash_exits = 0
    error: str | None = None
    verified = True
    runner = _runner or _invoke
    expected_frames = replayed["frames"]
    with tempfile.TemporaryDirectory(prefix="recovery-cartographer-") as directory:
        database = Path(directory) / "replay.sqlite3"
        try:
            connection = sqlite3.connect(database)
            try:
                connection.execute("PRAGMA journal_mode=DELETE")
                connection.execute("PRAGMA synchronous=FULL")
                connection.execute(
                    "CREATE TABLE steps(id TEXT PRIMARY KEY, done INTEGER NOT NULL "
                    "CHECK(done IN(0,1)), applied INTEGER NOT NULL CHECK(applied>=0), "
                    "reversed INTEGER NOT NULL CHECK(reversed>=0 AND reversed<=applied))"
                )
                connection.executemany(
                    "INSERT INTO steps(id,done,applied,reversed) VALUES(?,0,0,0)",
                    [(step["id"],) for step in scenario["steps"]],
                )
                connection.commit()
            finally:
                connection.close()
        except Exception as exc:
            return {
                "schema_version": 1,
                "mode": "verify",
                "scenario": scenario["id"],
                "scenario_digest": trace["scenario_digest"],
                "verified": False,
                "terminal": replayed["terminal"],
                "ever_violated": replayed["ever_violated"],
                "processes": 0,
                "crash_exits": 0,
                "observations": [],
                "segments": [],
                "mismatches": [],
                "error": str(exc),
            }
        current_segment: list[dict[str, Any]] = []

        def run_segment(segment: list[dict[str, Any]]) -> None:
            nonlocal processes, crash_exits, verified, error
            if not segment:
                return
            payload_object = {
                "database": str(database),
                "scenario": scenario,
                "actions": segment,
            }
            payload = json.dumps(payload_object, sort_keys=True, separators=(",", ":")).encode("utf-8")
            args = [sys.executable, "-m", "recovery_cartographer._worker"]
            code, stdout, stderr = runner(args, payload, _timeout)
            processes += 1
            if len(stdout) > MAX_STREAM or len(stderr) > MAX_STREAM:
                raise RuntimeError("worker output exceeded bounded capture")
            last_is_crash = segment[-1]["action"]["kind"] == "crash"
            expected_code = 77 if last_is_crash else 0
            segments.append({
                "start_index": segment[0]["index"],
                "end_index": segment[-1]["index"],
                "exit_code": code,
            })
            if code is None:
                raise RuntimeError("worker timed out and was terminated/reaped")
            if code != expected_code:
                raise RuntimeError(f"worker exited {code}; expected {expected_code}")
            if stderr:
                raise RuntimeError("worker wrote unexpected stderr")
            lines = stdout.decode("utf-8").splitlines()
            if len(lines) != len(segment):
                raise RuntimeError("worker receipt count does not match action count")
            for entry, line in zip(segment, lines):
                receipt = json.loads(line)
                if set(receipt) != {"index", "action", "snapshot"}:
                    raise RuntimeError("worker receipt has unexpected fields")
                if type(receipt["index"]) is not int or receipt["index"] != entry["index"] or receipt["action"] != entry["action"]:
                    raise RuntimeError("worker receipt does not match requested action")
                observed = receipt["snapshot"]
                expected_ids = {step["id"] for step in scenario["steps"]}
                if not isinstance(observed, dict) or set(observed) != {"done", "applied", "reversed"}:
                    raise RuntimeError("worker snapshot has unexpected fields")
                if (
                    not isinstance(observed["done"], list)
                    or any(type(step_id) is not str for step_id in observed["done"])
                    or observed["done"] != sorted(set(observed["done"]))
                    or not set(observed["done"]) <= expected_ids
                    or any(not isinstance(observed[name], dict) or set(observed[name]) != expected_ids
                           for name in ("applied", "reversed"))
                    or any(type(value) is not int or value < 0
                           for name in ("applied", "reversed") for value in observed[name].values())
                ):
                    raise RuntimeError("worker snapshot has invalid values")
                frame = expected_frames[entry["index"]]
                expected = _state_snapshot(frame["state"])
                observations.append({"index": entry["index"], **observed})
                if observed != expected:
                    mismatches.append({
                        "index": entry["index"], "field": "snapshot",
                        "expected": expected, "observed": observed,
                    })
            final_index = segment[-1]["index"]
            independently_observed = _read_snapshot(database)
            final_expected = _state_snapshot(expected_frames[final_index]["state"])
            if independently_observed != final_expected:
                mismatches.append({
                    "index": final_index, "field": "independent_final_select",
                    "expected": final_expected, "observed": independently_observed,
                })
            if code == 77:
                crash_exits += 1

        try:
            observed_initial = _read_snapshot(database)
            observations.append({"index": 0, **observed_initial})
            if observed_initial != _state_snapshot(expected_frames[0]["state"]):
                mismatches.append({
                    "index": 0, "field": "snapshot",
                    "expected": _state_snapshot(expected_frames[0]["state"]),
                    "observed": observed_initial,
                })
            for index, action in enumerate(actions, 1):
                if action["kind"] == "restart":
                    run_segment(current_segment)
                    current_segment = []
                    observed = _read_snapshot(database)
                    observations.append({"index": index, **observed})
                    expected = _state_snapshot(expected_frames[index]["state"])
                    if observed != expected:
                        mismatches.append({
                            "index": index, "field": "snapshot",
                            "expected": expected, "observed": observed,
                        })
                    continue
                current_segment.append({"index": index, "action": action})
                if action["kind"] == "crash":
                    run_segment(current_segment)
                    current_segment = []
            run_segment(current_segment)
            observations.sort(key=lambda item: item["index"])
            if len(observations) != len(actions) + 1:
                raise RuntimeError("actual observation count does not match replay frames")
            if mismatches:
                verified = False
                error = "independent SQLite observations do not match model replay"
        except Exception as exc:
            verified = False
            error = str(exc)
    # Every process must have supplied evidence; no model-only fallback is reported as verified.
    return {
        "schema_version": 1,
        "mode": "verify",
        "scenario": scenario["id"],
        "scenario_digest": trace["scenario_digest"],
        "verified": verified,
        "terminal": replayed["terminal"],
        "ever_violated": replayed["ever_violated"],
        "processes": processes,
        "crash_exits": crash_exits,
        "observations": observations,
        "segments": segments,
        "mismatches": mismatches,
        "error": error,
    }
