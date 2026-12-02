"""Offline bounded workflow recovery auditing."""

from .compare import compare
from .config import ScenarioError, load_scenario, validate_scenario
from .model import enabled_actions, initial_state, rule_violations, transition
from .reports import render
from .search import audit
from .sqlite_harness import verify
from .traces import replay

__all__ = [
    "ScenarioError",
    "audit",
    "compare",
    "enabled_actions",
    "initial_state",
    "load_scenario",
    "render",
    "replay",
    "rule_violations",
    "transition",
    "validate_scenario",
    "verify",
]

__version__ = "0.1.0"
