# Recovery Cartographer

Recovery Cartographer 0.1.0 is an offline bounded auditor for finite, single-worker workflow DAGs. It exhaustively explores the declared scheduling and crash choices, reports invariant violations with shortest counterexamples, replays traces strictly, compares recovery protocols, and can independently exercise selected traces with real SQLite transactions and child-process termination.

It is a model-based engineering tool, not a workflow orchestrator, a proof about arbitrary software, or a production fault injector. It never contacts services or performs real external effects. It uses Python 3.10+ and the standard library only.

## Quick start

Run these commands from a source checkout:

```sh
python -m recovery_cartographer list
python -m recovery_cartographer audit builtin:stable-key
python -m recovery_cartographer audit builtin:duplicate-charge
python -m recovery_cartographer trace builtin:duplicate-charge --rule at-most-once > duplicate.trace.json
python -m recovery_cartographer replay builtin:duplicate-charge duplicate.trace.json
python -m recovery_cartographer verify builtin:duplicate-charge duplicate.trace.json
python -m recovery_cartographer compare builtin:duplicate-charge --step charge --protocols retry,dedup,atomic,checkpoint-first,compensate
python -m recovery_cartographer studio builtin:duplicate-charge > recovery-studio.html
```

Audit results are JSON by default. Choose `--format text|json|csv|html|sarif` for `audit`; `replay`, `compare`, and `verify` support `text|json|html`. Studio is standalone HTML and requires no server, browser launch, package install, CDN, or network. `list` locates fixtures relative to the source package.

Exit codes are intentional: `0` means the requested check completed without an observed invariant violation; `1` means a complete model found an invariant violation (or a verified replay includes one); `2` means invalid input, an operational error, or incomplete bounded exploration. An incomplete audit prints its structured report but returns 2, even if it already observed a violation. A nonterminal replay is not described as a completed workflow.

## Model and boundaries

Inputs describe 1–8 DAG steps and 1–24 integer invariants. Each step uses one of five protocols: `retry`, `dedup`, `atomic`, `checkpoint-first`, or `compensate`. The immutable state distinguishes durable `done`, `applied`, and `reversed` counters from volatile phase/active-step state. Rules can be checked at every state or only at a completed idle terminal. FIFO breadth-first search preserves complete state identity, counts edges including revisits, and reports the first shortest witness per violated rule.

Crash exploration is globally bounded to 0–3 crashes. The default search limits are 50,000 states and 200,000 edges. An incomplete run is never called safe. These are counts of model states and transitions, not probabilities or timing estimates. State-space growth can be rapid.

`dedup` assumes a persistent receiver key stable for that step; it does not prove exactly-once delivery. `atomic` assumes the side effect and checkpoint share one transaction domain. Compensation preserves historical applied effects while recording reversals. `checkpoint-first` can mark work complete before its effect. The model has one worker, no concurrent execution, clock, retries hidden outside the modeled steps, message duplication/reordering, network, or external system.

## Actual SQLite verification

`verify` first validates and replays the trace with the model, then creates a temporary SQLite database and launches the fixed internal worker in real child processes. Transactions commit actual rows, the crash path flushes a receipt and calls `os._exit(77)`, and the parent independently queries SQLite after each segment. Model results and observed SQLite evidence are reported separately. Operational failure or disagreement is `verified: false`, never a safe fallback.

This demonstrates real process termination and SQLite commit/reopen behavior only. It does not test physical power-loss, corruption, interruption inside an abstract atomic transaction, real external effects, a production service, or arbitrary user code. The verifier accepts no executable or database path from the scenario.

## Input and output safeguards

Scenario and trace JSON is bounded to 128 KiB; duplicate keys, nonfinite/floating values, malformed UTF-8, unknown fields, invalid IDs, excessive nesting/counts, and malformed states/actions are rejected. Reports are deterministic UTF-8 with LF endings and are capped at 4 MiB. The Studio embeds escaped data and renders user-controlled strings with DOM text nodes. No runtime third-party packages are used.

## Development and verification

```sh
python -m unittest discover -v
python -m compileall -q recovery_cartographer tests reference
python reference/verify_immutable.py
```

The acceptance suite contains one named `test_aNNN_...` method per criterion in `docs/ACCEPTANCE.md`, including an independent generated tree oracle and real subprocess replay cases. The shipped specs, criteria, examples, golden reports, trace, oracle, and SHA-256 manifest are immutable inputs. The oracle is reference code only; production audits do not import it.

See [the normative specification](docs/SPEC.md), [acceptance catalogue](docs/ACCEPTANCE.md), [implementation report](docs/IMPLEMENTATION_REPORT.md), and [measured benchmark report](docs/BENCHMARK.md) for precise semantics, evidence, and limitations.

## Contributing

Contributions should preserve the normative contract and immutable fixture hashes, keep the SQLite worker independent of model transition code, and include focused tests for behavior changes. Run all commands above before submitting changes. This project is licensed under the MIT License; see [LICENSE](LICENSE).
