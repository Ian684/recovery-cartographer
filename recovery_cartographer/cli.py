"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .compare import compare
from .config import ID_RE, ScenarioError, load_scenario
from .reports import MAX_REPORT, render
from .search import audit
from .sqlite_harness import verify
from .studio import render_studio
from .traces import extract_witness, load_trace, replay

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def _scenario(value: str) -> dict[str, Any]:
    if value.startswith("builtin:"):
        builtin = value.partition(":")[2]
        if not ID_RE.fullmatch(builtin):
            raise ScenarioError(f"invalid built-in scenario id: {builtin}")
        path = EXAMPLES / f"{builtin}.scenario.json"
        if not path.is_file():
            raise ScenarioError(f"unknown built-in scenario: {builtin}")
        return load_scenario(path)
    return load_scenario(value)


def _limits(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--max-states", type=int, default=50_000)
    parser.add_argument("--max-edges", type=int, default=200_000)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="recovery-cartographer")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("audit", "studio"):
        item = sub.add_parser(name)
        item.add_argument("scenario")
        _limits(item)
        item.add_argument("--format", choices=("text", "json", "csv", "html", "sarif") if name == "audit" else ("html",), default="json" if name == "audit" else "html")
    trace = sub.add_parser("trace")
    trace.add_argument("scenario")
    choice = trace.add_mutually_exclusive_group(required=True)
    choice.add_argument("--rule")
    choice.add_argument("--terminal", action="store_true")
    trace.add_argument("--format", choices=("json",), default="json")
    replay_parser = sub.add_parser("replay")
    replay_parser.add_argument("scenario")
    replay_parser.add_argument("trace")
    replay_parser.add_argument("--format", choices=("text", "json", "html"), default="json")
    compare_parser = sub.add_parser("compare")
    compare_parser.add_argument("scenario")
    compare_parser.add_argument("--step", required=True)
    compare_parser.add_argument("--protocols", required=True)
    _limits(compare_parser)
    compare_parser.add_argument("--format", choices=("text", "json", "html"), default="json")
    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("scenario")
    verify_parser.add_argument("trace")
    verify_parser.add_argument("--format", choices=("text", "json", "html"), default="json")
    listing = sub.add_parser("list")
    listing.add_argument("--format", choices=("text",), default="text")
    return parser


def _write(text: str) -> None:
    sys.stdout.buffer.write(text.encode("utf-8"))
    sys.stdout.buffer.flush()


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        configure = getattr(stream, "reconfigure", None)
        if configure is not None:
            configure(encoding="utf-8", newline="\n")
    parser = _parser()
    try:
        args = parser.parse_args(argv)
        if args.command == "list":
            ids = sorted(path.name.removesuffix(".scenario.json") for path in EXAMPLES.glob("*.scenario.json"))
            _write("".join(f"{item}\n" for item in ids))
            return 0
        scenario = _scenario(args.scenario)
        if args.command == "audit":
            report = audit(scenario, args.max_states, args.max_edges)
            rendered = render(report, args.format)
            _write(rendered)
            return 2 if not report["complete"] else 1 if report["verdict"] == "unsafe" else 0
        if args.command == "studio":
            report = audit(scenario, args.max_states, args.max_edges)
            output = render_studio(scenario, report)
            if len(output.encode("utf-8")) > MAX_REPORT * 2:
                raise ValueError("Studio HTML exceeds output limit")
            _write(output)
            return 2 if not report["complete"] else 1 if report["verdict"] == "unsafe" else 0
        if args.command == "trace":
            witness = extract_witness(scenario, args.rule, args.terminal)
            _write(render(witness, "json"))
            return 0
        if args.command == "replay":
            report = replay(scenario, args.trace)
            _write(render(report, args.format))
            return 1 if report["ever_violated"] else 0
        if args.command == "compare":
            protocols = args.protocols.split(",")
            report = compare(scenario, args.step, protocols, args.max_states, args.max_edges)
            _write(render(report, args.format))
            if not report["complete"]:
                return 2
            return 1 if any(item["report"]["verdict"] == "unsafe" for item in report["variants"]) else 0
        if args.command == "verify":
            report = verify(scenario, args.trace)
            _write(render(report, args.format))
            if not report["verified"]:
                return 2
            return 1 if report["ever_violated"] else 0
        parser.error("unsupported command")
    except (ScenarioError, ValueError, OSError, sqlite3.Error, json.JSONDecodeError) as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    except BrokenPipeError:
        try:
            sys.stdout.close()
        except OSError:
            pass
        sys.stderr.write("error: output pipe closed\n")
        return 2
    return 2
