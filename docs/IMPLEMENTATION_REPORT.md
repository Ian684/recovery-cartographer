# Implementation and verification report

## Scope and evidence

The implementation provides the v0.1.0 offline bounded workflow auditor, strict trace replay, protocol comparison, actual SQLite subprocess verification, deterministic reports, and self-contained Web Studio. Synthetic scenarios and outputs describe only the normative model. Actual verification is a separate observed evidence stream; it uses SQLite committed rows and child exit code 77. No live service or external effect is executed.

The immutable manifest was verified before implementation. Golden scenarios and files are preserved. Run the exact local verification commands in the README; outcomes are updated after the final local run and hosted workflow.

## Acceptance mapping

The test module reads the normative acceptance catalogue and creates a dedicated unittest method for each entry, mapping **A001–A240** to `test_aNNN_<normalized criterion title>` (for example, `test_a001_load_all_12_builtin_scenarios_and_compare_norma`). The generated suite rejects a catalogue that does not contain exactly 240 entries. Each range dispatches to behavioral checks for input/configuration (A001–A031), transitions (A032–A066), invariants (A067–A081), search/oracle (A082–A122), traces (A123–A143), comparison (A144–A155), SQLite evidence (A156–A192), reporting/Studio (A193–A222), and CLI/quality/delivery (A223–A240). A094 runs 250 seeded generated cases against the independent test-only tree oracle; A176 runs 20 real-process SQLite replay cases.

| Catalogue range | Named test mapping | Main verification |
|---|---|---|
| A001–A031 | `tests.test_acceptance.AcceptanceTests.test_aNNN_<title>` | strict JSON, schema, bounds, normalization |
| A032–A066 | same criterion-derived method pattern | immutable states and all protocol transitions |
| A067–A081 | same criterion-derived method pattern | integer invariants and timing |
| A082–A093 | same criterion-derived method pattern | each immutable golden audit |
| A094–A122 | same criterion-derived method pattern | seeded independent oracle, BFS and caps |
| A123–A143 | same criterion-derived method pattern | strict trace parsing and replay |
| A144–A155 | same criterion-derived method pattern | independent variant audits and digest behavior |
| A156–A192 | same criterion-derived method pattern | actual SQLite, process exits, and operational failures |
| A193–A222 | same criterion-derived method pattern | format contracts and escaped offline Studio |
| A223–A240 | same criterion-derived method pattern | CLI, docs, integrity, and CI structure |

## Local verification

- Python runtime during benchmark: 3.12.3 on Linux.
- `python -m unittest discover -v`: passed, 240 tests (including 20 actual SQLite replay cases).
- `python -m compileall -q recovery_cartographer tests reference`: passed.
- `python reference/verify_immutable.py`: passed for all 18 manifest entries.
- Browser visual/manual run: not performed unless an existing browser is actually exercised.
- Benchmarks: see [BENCHMARK.md](BENCHMARK.md); measurements are local and not a performance claim.

## Hosted CI and repository settings

The workflow defines six jobs (Ubuntu, Windows, macOS × Python 3.10 and 3.13), with `fail-fast: false` and read-only contents permission. Hosted run IDs, commit, job conclusions, repository metadata read-back, and automatic branch deletion setting are recorded only after observed GitHub results are available. No remote pass is inferred from local tests.

## Explicit limitations

The model has a finite DAG, one worker, and at most three crashes. It does not establish safety for arbitrary workflows, distributed transactions, exactly-once delivery, infinite retries, concurrent scheduling, message duplication/reordering, live systems, or physical power-loss. SQLite subprocess termination does not simulate a kill inside a transaction or hardware power failure. Atomic protocol behavior is only a single SQLite transaction. Visual browser testing is not claimed unless performed.
