# AGENTS.md — Recovery Cartographer v0.1.0

## Mission / non-negotiable scope
Deliver a finished, usable, offline bounded recovery auditor with a real SQLite crash-replay verification harness and self-contained interactive Studio. The user wants useful outcomes, not a token benchmark. Estimated 8,000–12,000 lines including tests and frontend; this is planning only, not an acceptance target. Use Python 3.10+ standard library, SQLite, vanilla HTML/CSS/JS. No runtime package installs, external services, AI API, shell execution of user data, arbitrary production fault injection, actual payments or device controls. No fabricated claims. Model and actual SQLite evidence must remain separate. Implement all 240 acceptance IDs and 12 immutable scenarios. For any contradictory prose, docs/SPEC.md is normative, then docs/ACCEPTANCE.md; resolve ambiguity conservatively and document, never change mathematical or golden inputs to make tests pass.

## Repository setup and authority
Repository `recovery-cartographer`, version 0.1.0. Description: `An offline bounded workflow recovery auditor with shortest counterexamples, real SQLite crash replay, and an interactive recovery atlas.` MIT license for new project code. Topics: `fault-injection`, `model-checking`, `idempotency`, `workflow`, `distributed-systems`, `sqlite`, `reliability-engineering`, `python`, `cli`, `zero-dependencies`. Configure description and topics automatically using only existing authorized metadata access; preserve other relevant topics, verify via read-back. Enable automatic deletion of merged head branches where permissions allow. Never bypass 403, request credentials or extra permission, or fake metadata success. Use exactly ONE development branch and ONE PR for implementation, fixes, testing, and documentation. If environment already created branch/PR, reuse them; do not create another. Do not merge PR, directly push main, create tags/releases, or access any other repository or user's local computer. Do not touch unrelated files. Never delete default/protected/active/unmerged branches. After owner merge, if execution context permits and existing permissions allow, verify automatic cleanup; otherwise report owner action. Do not delete your working branch before merge. If metadata denied, list intended values and exact blocker in PR. No issues needed.

## Execution plan with exit gates (finish in same PR)
1. **Read and integrity.** Inspect starter archive, safely extract only in this repository, read spec and acceptance; verify SHA256 manifest. Record actual baseline and immutable inputs. Do not install packages. If only AGENTS.md is present, recreate embedded files verbatim under their stated paths (remove one Markdown fence newline only if required; use LF as shipped), then verify hashes. Embedded content is the exact starter source; no golden output may be regenerated to match production. If a conflicting existing file exists, inspect and preserve unrelated work; report genuine blockers.
2. **Config and IR.** Implement strict JSON loader, normalized DAG, immutable state/action types, exact rule schema and canonical hashes. Gate: input acceptance tests and all fixtures load; errors clean, no side effects.
3. **Model semantics.** Implement enabled actions, five protocols, durable/volatile state, crash/restart, explicit terminal/always rules. Gate: deterministic one-step unit cases, compensation historical-vs-net behavior, checkpoint-first missing effect. Keep worker independent.
4. **BFS and counterexamples.** Full state identity, deterministic FIFO, predecessor trace, all counts, strict caps, incomplete semantics, no false safe. Gate: all 12 full golden reports match and independently generated >=250 small cases; compare actual reachable state sets, edges and shortest violation lengths. The shipped oracle is intentionally slow, reference only. Add independent test logic for generated cases; do not import production transition/rule functions into expected-value oracle.
5. **Trace and comparison.** Strict trace digest and replay, frame validation, variant policy comparison. Gate: tampered traces reject, all witnesses replay, no false completion, original scenario unchanged.
6. **Actual SQLite harness.** Separate worker interpreter, explicit transactions, real child process os._exit(77) after durable commit, independent parent SQL reads, restart without resetting durable state. Verify >=20 actual subprocess scenarios; simulate runner failure only for negative tests, never replace actual evidence. Gate: unsafe duplicate and missing-effect witnesses matched, dedup and atomic controls, compensation, timeout/reaping/cleanup, receipts. Record actual exits. A known limitation is no mid-transaction kill or physical power loss testing. No live endpoints or user-provided executable.
7. **Reports and Studio.** Deterministic text/JSON/CSV/SARIF/HTML; self-contained browser interface with DAG, witness navigation, step slider and durable counters. Gate: format schemas, safe escaping, accessible labels, no network, meaningful empty and incomplete display. No fabricated browser verification. Browser testing optional if an engine is already available; document actual coverage.
8. **Quality review.** Run all tests, review invariants, negative cases, limit semantics, integrity, subprocess isolation, output escaping. Measure small/medium search workloads and report actual environment and measured counts/timings separately. Do not make unsupported performance, scientific, security or production-readiness claims. No dummy code or duplicated tests to hit counts. Fix defects in same branch. `python -m unittest discover -v`, `python -m compileall -q recovery_cartographer tests reference`, `python reference/verify_immutable.py`, `git diff --check`. Record exact results. No skipped mandatory tests. Report actual failing tests, not fabricated pass.
9. **Documentation and CI.** README with working quickstart, safe/unsafe exit codes, screenshots only if actually captured, model semantics, exact limits, verification distinction, example commands for audit/trace/replay/verify/compare/studio, contribution and attribution. MIT LICENSE, CHANGELOG.md, docs/IMPLEMENTATION_REPORT.md, benchmark note. Workflow matrix Ubuntu/Windows/macOS × Python 3.10/3.13, fail-fast false, read-only contents permission, run unittest/compileall/manifest. Use standard GitHub Actions checkout/setup-python; no custom secret. Report observed CI run IDs, per-job conclusions and commit SHA. Use report as historical snapshot with workflow link; do not repeatedly amend report solely to chase newer CI or create another PR for post-merge CI results. If approval-required/no logs, state that. Never claim remote pass from local pass.
10. **Final closeout.** Remove redundant ZIP; preserve spec, acceptance, fixtures, reference, hashes, AGENTS.md, .github instructions. No build DB/logs/cache/virtualenv committed. Keep .gitignore and LF .gitattributes for shipped immutable inputs. Verify metadata and branch cleanup setting when allowed. Push final changes to SAME PR; final PR body lists features, tests, actual CI results, limitations, metadata verification, outstanding owner action. Do not merge yourself. No additional branch or PR. Do not stop at a plan.

## Final deliverable checklist
- Package and CLI implementing every public API and command in spec; actual runnable Studio and harness.
- >=240 named acceptance methods plus independent generated tests, immutable fixtures unchanged.
- Six hosted CI environments, all feasible local tests, actual evidence not inferred.
- README, MIT LICENSE, CHANGELOG, docs/IMPLEMENTATION_REPORT.md with A001–A240 mapping; docs/BENCHMARK.md; manifest.
- Clean single PR, metadata and cleanup settings where allowed, no release/tag.
- Distinguish model results, reference results, real SQLite observations, browser tests (if any), and current blockers. Never imply safety of an arbitrary workflow or production exactly-once delivery.

## Expected example outcomes (independent reference, not production tests)
| Scenario | Verdict | States | Edges | Terminals | Terminal violations |
|---|---|---:|---:|---:|---:|
| duplicate-charge | unsafe | 18 | 18 | 3 | 1 |
| stable-key | safe | 15 | 16 | 2 | 0 |
| shared-transaction | safe | 10 | 10 | 2 | 0 |
| missing-effect | unsafe | 14 | 14 | 3 | 1 |
| compensation-history | unsafe | 21 | 22 | 3 | 1 |
| compensation-net-only | safe | 21 | 22 | 3 | 0 |
| compensation-transient | unsafe | 21 | 22 | 3 | 0 |
| no-crash-control | safe | 5 | 4 | 1 | 0 |
| checkout-chain | unsafe | 37 | 42 | 3 | 1 |
| parallel-ready | safe | 52 | 66 | 2 | 0 |
| two-crashes | unsafe | 38 | 41 | 6 | 3 |
| initial-violation | unsafe | 10 | 10 | 2 | 0 |

The following embedded files are included to make this single AGENTS.md sufficient even without the ZIP. Do not treat them as production code. Reconstruct exact contents (UTF-8 LF, final LF) if missing.


## Embedded file: `README.md`

````markdown
# Recovery Cartographer — development starter

This is a task package, not a working product yet. Implement v0.1.0 according to AGENTS.md and docs/SPEC.md. Do not represent starter fixtures or the independent reference generator as a finished model checker or an actual SQLite test result.

Goal: an offline bounded workflow recovery auditor with deterministic counterexamples, strategy comparisons, actual isolated SQLite child-process crash replay, and standalone interactive HTML Studio.

See `docs/ACCEPTANCE.md` for 240 mandatory criteria; `examples/` for twelve synthetic scenarios, full independent oracle audit reports and replay traces; `reference/` for a small specification oracle and hash verification. No external dependency, service, credentials, or hardware required.

Replace this starter README with real commands, observed results, limitations, MIT license information, and honest validation evidence as part of the single PR.
````

## Embedded file: `START_HERE.md`

````markdown
# Start here

1. Work only in the current GitHub repository and cloud environment. The repository owner may upload this ZIP as its initial commit.
2. If ZIP is present, inspect its entries and safely extract at repository root: reject absolute paths, traversal, symlinks, collisions with unrelated existing files, and unbounded archives. Do not execute archived content automatically. Read AGENTS.md and all normative docs first.
3. Run `python reference/verify_immutable.py` before implementation. In a temporary scratch copy only, the oracle can regenerate golden examples for comparison. Preserve the original manifest and fixtures.
4. Follow AGENTS.md phases. Complete all feasible work on one working branch and one PR. Never merge, create a tag, release, or access a second repository. Request no elevated permissions.
5. Remove only the redundant starter ZIP (and optionally START_HERE after README supersedes it). Do not delete original specification, tests' fixtures, reference or manifest. Final review must include actual CI evidence and any blockers.
````

## Embedded file: `.github/copilot-instructions.md`

````markdown
# Copilot instructions
Read root AGENTS.md completely, then docs/SPEC.md and docs/ACCEPTANCE.md. They are authoritative. Preserve immutable fixtures and manifest. Work in one branch and one PR, no merge/tag/release. Prioritize correctness and deliverability, not code size or token spend. Never access other repositories, local user devices, secrets, or external services. Complete hosted tests where permissions allow and report real blockers. Do not claim a simulated crash is actual SQLite/process evidence.
````

## Embedded file: `docs/SPEC.md`

````markdown
# Recovery Cartographer v0.1.0 — normative specification

## 1. Purpose and boundary
An offline, bounded workflow recovery auditor, not a workflow orchestrator, production fault injector, or proof about arbitrary software. A scenario describes a finite DAG of single-worker steps. Explore every permitted scheduling and crash choice, identify shortest counterexamples, replay them, compare recovery strategies, and independently reproduce selected traces with actual child-process exits and SQLite commits. No live payments, mail, devices, services, network, arbitrary commands, plugins, expressions, or user code. Python 3.10+ standard library; vanilla HTML/CSS/JS. All model scores are counts, not probabilities; every claim is conditional on the declared model and crash bound. No wall-clock times or machine paths in deterministic model outputs.

## 2. Input and limits
UTF-8 JSON, optional BOM, max 128 KiB; read max+1 bytes from regular file. Reject duplicate keys at any depth, invalid UTF-8/JSON, floats (including exponent), nonfinite values, unpaired surrogates, nesting >24, >8000 JSON values, strings >1024 characters, unknown or missing fields, bool in integer fields. IDs ASCII `[A-Za-z][A-Za-z0-9_-]{0,31}` case-sensitive. Labels 1..120 printable Unicode characters (no controls, surrogates); preserve exact text. Integers in inputs are within +/-1,000,000 unless smaller range specified. No external references. Canonical bytes for hashes: json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii'). SHA256 lowercase hex. Normalize scenario after validation: sort steps by id, deps by id, rules by id, terms by (step id, field); digest the normalized scenario, not the original file bytes. Input is never mutated.

Exact top-level keys:
```
{"schema_version":1,"id":"checkout","title":"Checkout","max_crashes":1,
 "steps":[{"id":"charge","label":"Charge","depends_on":[],"protocol":"retry"}],
 "rules":[{"id":"once","when":"always","terms":[{"step":"charge","field":"applied","coefficient":1}],"op":"le","value":1}]}
```
- max_crashes 0..3; steps 1..8, unique IDs; each has exactly id,label,depends_on,protocol. Dependency list unique known IDs, no self edge, DAG. Step protocols: `retry`, `dedup`, `atomic`, `checkpoint-first`, `compensate`.
- rules 1..24 unique IDs, exact id,when,terms,op,value. when `always` or `terminal`; op `le`, `ge`, `eq`; terms 1..8, unique (step,field) pairs (sort by (step,field)), known step; field `applied`, `reversed`, `net`, `done`; coefficient nonzero integer -100..100; value signed integer within above bound. Sum(coefficient * field) compared with value. All arithmetic exact integers. `done` is 0/1. No expression evaluator. `always` checked at EVERY reachable state including initial, crash and terminal. `terminal` checked only at completed idle state, not down or active. Violations do not halt search. Rule ids never imply safety by themselves; no rule means no useful audit, so reject empty rules.

## 3. Exact state and transitions
Sorted step ids establish vector indices. State immutable key is `(done_tuple, applied_tuple, reversed_tuple, crashes, phase, active)` with boolean done, integer applied/reversed, crashes integer, phase one of `idle`, `before`, `effected`, `marked`, `compensated`, `both`, `down`; active is step ID or null. Initial all false/zero, crashes=0, idle/null. Durable fields done/applied/reversed persist across crash; active and phase are volatile. Net = applied - reversed (never negative). Applied records every actual external effect, not attempted calls; reversed counts compensation units, not historical erasure. Terminal iff idle and all done. No actions from terminal. Exactly one in-flight step. No clock, concurrency, hidden retries or attempt counters. Crash budget global, not per step. Crashes only while active; no crash in idle/down. Every enabled transition has unit search cost.

Action object exactly `{"kind": <kind>, "step": <id or null>}`. `start` has step; other step-specific actions require current active ID; crash requires active ID; restart uses null. Enabled order: at idle, start all ready not-done steps in sorted ID order (all dependencies done). At down only restart. For active phase, first the normal action below, then crash if crashes < max_crashes. No other choices. Crash increments crashes, drops active, sets down, changes no durable fields. Restart sets idle/null. Normal transitions:

| protocol | phase | action | updates | next phase |
|---|---|---|---|---|
| any ready | idle | start | active=step | before |
| retry | before | effect | applied +=1 | effected |
| dedup | before | effect | applied +=1 iff applied==0 (stable per-step key) | effected |
| compensate | before | effect | applied +=1 | effected |
| retry/dedup | effected | checkpoint | done=true | both |
| compensate | effected | compensate | reversed += max(0,net-1) | compensated |
| compensate | compensated | checkpoint | done=true | both |
| atomic | before | atomic_commit | applied +=1 and done=true atomically | both |
| checkpoint-first | before | checkpoint | done=true | marked |
| checkpoint-first | marked | effect | applied +=1 | both |
| all | both | finish | active=null | idle |

Crash is allowed at before (before durable writes), effected (after effect before checkpoint), marked (after checkpoint before effect), compensated (after compensation before checkpoint), both (after both operations before finish). No crash inside abstract atomic transition. Checkpoint-first deliberately allows crash-after-mark to skip the effect on restart. Dedup deliberately assumes a persistent receiver with stable per-step key; this is not exactly-once delivery. Compensation deliberately preserves historical duplicate applied count; a temporary net violation may remain even if terminal net is repaired. Atomic assumes effect and checkpoint share one transaction domain. Dependencies only require done flags, not business success; a checkpoint-first bug may unlock descendants incorrectly. The model is bounded, not proof of infinite-retry liveness. Terminal reachability and deadlocks are reported separately; DAG and finite crash bound should preclude nonterminal deadlock in conforming models.

State JSON exact keys `done` (sorted array of completed IDs), `applied` and `reversed` (objects mapping all IDs to ints), `crashes`, `phase`, `active`. Do not include net redundantly in serialized state; compute from counts. Hash state using canonical state bytes; use full immutable key for visited equality, never hash alone. Rule evaluation reads exact derived fields. All phases/actions validated; illegal trace cannot be coerced.

## 4. Exhaustive bounded search
BFS FIFO from initial, deterministic successor order above. First discovery records predecessor and action; reconstruct by backtracking. Deduplicate by ENTIRE state including crash count, phase, active, durable counts. Do not merge states based only on done set. Evaluate rules for every discovered state exactly once; search continues after violations. Count edges for every generated legal transition even if target visited. Record first violation per rule (BFS shortest, stable tie), count distinct violating states per rule, first terminal witness, first deadlock witness, total terminal states, terminal violating states (any rule applicable at that state), total deadlocks, maximum discovered depth. Initial violation length 0. Never call absence of terminal violations safe if transient violations exist.

Defaults `--max-states 50000` `--max-edges 200000`; allowed 1..50000 and 1..200000. Count initial state. Before enumerating another edge, if edge cap would be exceeded, stop with `complete=false`, `limit="edges"`. If the next edge targets an undiscovered state and state cap would be exceeded, stop with `complete=false`, `limit="states"` without counting that edge or target. Exactly reaching a cap is not incomplete if no additional work is required. BFS still processes queued states when possible. Return observed counts, not estimates; do not claim missing witness or global safety when incomplete. Do not use heuristic pruning, random sampling, or timeouts as proof. A full search is complete even if no terminal reachable; deadlock is unsafe. Model verdict: `unsafe` if observed rule violation or deadlock, else `safe` iff complete and at least one terminal, else `unknown` (complete/no terminal also unsafe). CLI exit 2 whenever incomplete, even if observed unsafe; complete safe 0, complete unsafe 1. Input/config/I/O errors exit 2 with no stdout; incomplete report is structured stdout and diagnostic optional. Cap report canonical size at 4 MiB, output limit error exit 2 with no partial stdout. Store predecessors not full paths per node. Count terminal/deadlock on discovery (terminal predicate, deadlock iff nonterminal and no enabled actions); depth is discovery distance. A finite DAG with at most 3 crashes allows all modeled paths to terminate absent caps; don't add an arbitrary depth bound.

## 5. Reports and trace contract
Audit report exact keys:
```
{schema_version:1,mode:"audit",scenario:id,scenario_digest:hex,
 max_crashes:int,limits:{states:int,edges:int},complete:bool,limit:null|"states"|"edges",
 verdict:"safe"|"unsafe"|"unknown",states:int,edges:int,max_depth:int,
 terminals:int,terminal_violations:int,deadlocks:int,
 first_terminal: trace|null,first_deadlock:trace|null,
 rules:[{id,when,violating_states:int,witness:trace|null}]}
```
Rules sorted by id. A trace exact keys `{schema_version:1,scenario:id,scenario_digest:hex,actions:[action,...],final_state:state}`. Max 128 actions; actual model path length <128 under bounds. Trace includes no embedded arbitrary script. First terminal and rule witnesses use BFS tie order. Trace may end anywhere; empty trace permitted. Replay validates digest, schema and final state exactly (bool/int distinct); re-executes every action independently through model transitions. Replay output exact `{schema_version:1,mode:"replay",scenario,scenario_digest,trace,frames:[{index:int,action:action|null,state:state,violations:[sorted ids]}],terminal:bool,ever_violated:bool}`. Frame 0 is initial/null. Replay exit 1 if any violation, 0 otherwise; nonterminal is not called safe or successful workflow. Invalid action or final state mismatch exit 2 with clean error. `trace` file max 128 KiB. For audit witness extraction CLI `trace SCENARIO --rule ID` or `--terminal` (exclusive) runs default audit and prints trace JSON only; unknown or absent witness / incomplete search exit 2. Valid trace extracted even when audit unsafe, exit 0.

Compare `compare SCENARIO --step ID --protocols retry,dedup,atomic,checkpoint-first,compensate`: choose 2..5 unique supported protocols, sort in given canonical order (as listed). Deep copy normalized scenario, replace ONLY that step protocol; keep scenario id/title, all rules/deps/crash budget unchanged. Recompute digest. Each variant audit gets same independent limits; overall report `{schema_version:1,mode:"compare",scenario,step,variants:[{protocol,report:<audit>}],complete:bool}`. No ranking or auto-fix claims; expose tradeoffs (transient vs terminal violations, historical vs net effects). Exit 2 if any incomplete; else 1 if any unsafe; else 0. Same 4 MiB canonical report limit. Trace for a variant must be replayed against the variant scenario, not original; document how to save changed scenario explicitly.

SARIF v2.1.0 export for audit only: one result per observed violated rule, ruleId=rule id, level error, message.text includes shortest trace length, no fabricated source locations; `properties` carries scenario id/digest, complete, limit, verdict, witness. Incomplete audit includes notification warning about cap; never claim pass. JSON deterministic. Text summarizes counts and all rule witnesses, trace actions, limitations. CSV audit columns `rule,when,violating_states,witness_length` sorted; compare/replay formats JSON/text/HTML only; unsupported combinations exit 2. JSON indent 2, ensure_ascii=False, sort_keys=True, one LF. CSV LF and UTF-8; neutralize formula injection if exporting unrestricted text (here only restricted IDs/enums). HTML complete report via escaped JSON and safe JS as below. Never include secrets or file paths in reports. Errors on stderr with no traceback; output bytes UTF-8 LF across platforms. Broken pipe clean error, no false success.

## 6. SQLite subprocess verification — actual independent evidence
`verify SCENARIO TRACE [--format text|json|html]` validates trace via model replay first; then independently executes it with real child processes using standard library sqlite3. Use TemporaryDirectory created by tool; fixed generated db name; no user-supplied DB path, no real service, no arbitrary executable, no shell. Child invoked as `[sys.executable,'-m','recovery_cartographer._worker', ...]` with fixed module and strictly validated JSON payload via stdin; use absolute package import path or documented module launch from repo, no user module names. Parent timeout bounded per segment (e.g. 10s) and total segments <=4 (max crashes +1). Capture stdout/stderr with hard bounded reads (e.g. 1 MiB per stream per segment, use reader threads or equivalent bounded capture), terminate and reap on timeout. No inherited secrets needed; no external network. SQLite uses journal_mode=DELETE, synchronous=FULL, parameterized SQL, explicit transaction and commit; schema `steps(id TEXT PRIMARY KEY, done INTEGER NOT NULL CHECK(done IN(0,1)), applied INTEGER NOT NULL CHECK(applied>=0), reversed INTEGER NOT NULL CHECK(reversed>=0 AND reversed<=applied))`. Insert every step row with zeros once, before launching first child. Use actual SELECT ordered by id for snapshots. Only one database and one worker at a time, simulating independent external commits versus checkpoint commits; atomic protocol is one shared DB transaction, not distributed atomicity. No attach, journal manipulation, OS power failure or corruption simulation. Do not run real external effects.

Split explicit validated trace into segments ending in crash or final action; restart is represented by new process and emitted by parent (no DB modification); consecutive impossible restart rejected by model replay. If trace ends down, do not spawn fictitious restart. Initial and after each segment, parent opens independent connection and reads durable rows. Worker maintains volatile active/phase itself; it MUST NOT import model transition function, copy predicted counts into DB, or use golden results as execution. For every step/action, validate independent state precondition from SQL rows and local phase; implement normal transitions with SQL updates: effect increments applied, dedup only if applied=0 via conditional update (stable step id), checkpoint sets done, compensate updates reversed by max(0,applied-reversed-1), atomic commits both in one transaction. `start`/`finish` don't persist phase. Before each mutating op open explicit transaction, commit before emitting snapshot. Snapshot after every executed action from SELECT (done/applied/reversed). Crash action flushes receipt then immediately `os._exit(77)` without normal cleanup; parent MUST observe code 77 and independently read DB, not merely trust worker's JSON. Normal segment exit code 0. Restart resets phase to idle and parent reads persisted fields; no SQL reset. Validate segment expected count and step sequence. Parent compares every observed durable snapshot to model frame, and compares independent final segment reads to expected state; count all discrepancies. Parent also tracks actual process launches and exits, no fabricated receipts. If worker times out, exits unexpectedly, emits malformed/missing/extra receipts, DB query fails, or harness mismatch: `verified=false`, exit 2 (not modeled unsafe). On a matched but unsafe trace, verified=true and exit 1; verified safe replay exit 0. An empty trace uses initialized DB and zero child launches. Restart-only final segment may launch zero workers, report actual launches. Trace ending after crash may verify as nonterminal, not complete workflow. Temporary dir cleanup in finally, close connections before removal on Windows. No timestamps, PIDs or absolute paths in stable receipt. Raw nondeterministic timings may be separate optional diagnostics, never part of goldens. Receipt exact `{schema_version:1,mode:"verify",scenario,scenario_digest,verified:bool,terminal:bool,ever_violated:bool,processes:int,crash_exits:int,observations:[{index,done,applied,reversed}],segments:[{start_index,end_index,exit_code}],mismatches:[{index,field,expected,observed}],error:null|string}`. On operational error allowed partial observations with verified=false; never claim verified from model only. For restart frames use parent SELECT. For initial frame use parent SELECT. `segments` contains only actual child invocations, inclusive action indices (1-based), excludes restart; exit_code null on timeout. Trace frames use original action index. All observations ordered by index. Each matched normal trace has one observation per frame. Demonstrate actual crash return codes, not just logging simulated crashes. Test worker failure using internal injected runner/test double, never expose arbitrary child executable CLI.

## 7. Offline Web Studio
`studio SCENARIO [--max-states ... --max-edges ...]` prints self-contained HTML to stdout (redirect to file and open browser); no HTTP server required, no npm, no CDN, no network. Same audit exit semantics. Include embedded audit JSON, scenario and precomputed replay frames for first terminal and every rule witness (deduplicate identical action lists; cap combined canonical payload at 4 MiB, fail closed). Render workflow DAG as accessible SVG or HTML with textual dependency list; show protocols, crash bound, states/edges, completeness and rule violations. Select witness via button/select, step forward/back, range slider and reset; show current action, phase, active step, crash count, per-step done/applied/reversed/net, violated rules; show terminal status only when applicable. Keyboard-operable controls, descriptive labels, accessible tables, responsive styling, empty and incomplete state handling. Static report HTML for audit/replay/compare/verify may reuse component; no JS required for non-Studio report. Studio uses embedded JSON escaped for script context (`<`, `>`, `&`, U+2028/2029 to Unicode escapes), parse textContent; no innerHTML with user data, eval, Function, external scripts, network or inline event attributes. Dynamic user strings via textContent/createTextNode. Optional CSP meta default-src none, allow exact inline script/style hashes or documented restrictive inline policy. JSON data script not executable. No auto-open browser. Test escaping, payload parsing, control wiring; if no browser engine available, state that visual/manual browser test not run, don't fabricate. Optional browser testing only using already available environment, no runtime dependency.

## 8. Public API, CLI and architecture
Package `recovery_cartographer`: config.py (load/normalize), state.py (immutable state/actions), model.py (enabled/apply/rules), search.py (BFS), traces.py (trace/replay), compare.py, sqlite_harness.py, _worker.py (independent interpreter), reports.py (JSON/text/CSV/SARIF/HTML), studio.py, cli.py, __main__, __init__. May split further. Public `load_scenario`, `validate_scenario`, `initial_state`, `enabled_actions`, `transition`, `audit`, `replay`, `compare`, `verify`, `render`; document signatures. Avoid cyclic imports and side effects. Model search never starts SQLite worker; verification explicitly opt-in. CLI `python -m recovery_cartographer <command>` commands audit, trace, replay, compare, verify, studio, list, --version. `list` prints built-in scenario ids sorted, files under examples relative to package repo, not current cwd; documented source checkout run (no install required); CLI scenario argument is path or `builtin:<id>`. No scanning arbitrary dirs. Audit formats text,json,csv,html,sarif. trace JSON only. replay/compare/verify text,json,html. studio HTML only. list text only. version 0.1.0. Unknown flags invalid; validate all caps before starting search. JSON scenario/trace input files read only. stdout reports only; `verify` temporary writes isolated. Standard library only. CLI uses argparse and UTF-8 byte output. Use type hints/docstrings where useful. Provide commands for quickstart and expected exits (unsafe=1 deliberate).

## 9. Evidence and benchmarks
Immutable scenarios and reference summaries shipped; reference generator is a small independent specification oracle, not production package. Compare exact projected audit fields for all 12 scenarios; compare first violation action lists and final state; golden trace for unsafe duplicate charge; compare replay and actual SQLite snapshots. Add at least 250 deterministic generated small models (1..3 steps, all 5 protocols, DAGs, 0..2 crashes) to compare BFS against independently written explicit tree enumeration (do not call production transition/rule code in oracle; bound generated tree size). Compare reachable state sets/counts, edges via dedup, violation state counts, shortest lengths; add at least 20 independent real SQLite replay cases across protocols and failure points (including no-fault, post-effect, post-mark, post-both, compensation). Test exact limits and no false safe. Benchmark small/medium DAGs with repeatable model sizes and report measured states/edges, actual wall-clock timings separately with environment; no speed claims without measurements, no hard timing thresholds. Document bound, state explosion, single worker, no message duplication/reordering, no external service, no crash inside abstract atomic transaction, no power-loss validation, no causal/probability claims. References: https://sqlite.org/atomiccommit.html ; https://docs.temporal.io/activity-definition (inspiration only, no Temporal compatibility claim).
````

## Embedded file: `docs/ACCEPTANCE.md`

````markdown
# Mandatory acceptance catalogue

Every numbered criterion must map to a dedicated named unittest method (test_aNNN_...). Additional subtests encouraged. Assertions must verify observed behavior, not merely code presence unless criterion explicitly concerns architecture or documents. The independent oracle must not call production logic to derive expected values. No skips, xfails, weakened fixtures, or self-fulfilling tests. Documentation/CI checks do not replace behavioral tests; record actual hosted results separately.


## Input and configuration

- A001: Load all 12 built-in scenarios and compare normalized schemas.
- A002: Read UTF-8 BOM input with traditional Chinese label preserved exactly.
- A003: Reject invalid UTF-8 and malformed JSON cleanly.
- A004: Reject duplicate keys at root and nested levels.
- A005: Reject float, exponent, NaN and Infinity tokens.
- A006: Reject missing and unknown top-level fields.
- A007: Reject schema_version other than integer 1, including true.
- A008: Reject boolean values in every integer field family.
- A009: Reject over-limit input bytes, reading only bounded data.
- A010: Reject input directory and nonregular file without blocking.
- A011: Reject JSON exceeding 24 levels or 8000 values.
- A012: Reject strings exceeding 1024 and unpaired surrogates.
- A013: Reject empty, overlong, control-containing labels.
- A014: Reject invalid ASCII identifiers and duplicate step IDs.
- A015: Reject 0 and 9 steps, accept valid 1 and 8 steps.
- A016: Reject unknown step keys and missing step fields.
- A017: Reject unsupported protocol and case variants.
- A018: Reject duplicate dependency entries and unknown dependencies.
- A019: Reject self dependency and two-node cycle.
- A020: Reject longer cycle with an otherwise ready node.
- A021: Accept a DAG with multiple roots and converging dependencies.
- A022: Reject crashes outside 0..3 and accept both endpoints.
- A023: Reject zero rules and more than 24 rules.
- A024: Reject duplicate rule IDs and unknown/missing rule keys.
- A025: Reject unsupported when and op enums.
- A026: Reject invalid field names and terms referring to unknown steps.
- A027: Reject duplicate (step,field) terms and empty or >8 term lists.
- A028: Reject zero and out-of-range coefficients; accept negative coefficients.
- A029: Reject rule value outside allowed integer bounds.
- A030: Normalize different input orderings to same scenario digest and output.
- A031: Validate defensive copy; subsequent caller mutation cannot alter normalized model.

## State and transition semantics

- A032: Initial state has exactly all zero durable values, idle and no active step.
- A033: State serialization includes all step IDs, sorted done and exact fields.
- A034: State equality distinguishes different crashes, phases, active IDs and counts.
- A035: Idle starts only ready not-done steps, sorted by ID.
- A036: Start changes only active/phase, not durable data.
- A037: Retry effect increments applied but does not checkpoint.
- A038: Retry checkpoint changes done, not applied/reversed.
- A039: Finish clears active without changing durable values.
- A040: Before-effect crash retains durable values and increments crash counter.
- A041: Post-effect crash retains applied but not done for retry.
- A042: Restart resets only volatile phase and preserves counts/crash budget.
- A043: Retry after post-effect crash creates duplicate effect.
- A044: After-both crash retains done and prevents restarting that step.
- A045: No crash allowed in idle or down; restart only down.
- A046: No crash beyond global max_crashes, including after both.
- A047: No outgoing actions from terminal state.
- A048: Dedup first effect applies exactly once.
- A049: Dedup repeated effect is a no-op on durable applied count.
- A050: Dedup receiver remains stable over multiple crashes.
- A051: Atomic commit increments applied and sets done in same transition.
- A052: Atomic protocol exposes no after-effect-before-checkpoint phase.
- A053: Checkpoint-first marks done before effect.
- A054: Checkpoint-first crash at marked leaves missing effect and skips step.
- A055: Checkpoint-first normal execution reaches net one.
- A056: Compensation initially with net one reverses zero units.
- A057: Compensation retry can create transient net two.
- A058: Compensation restores net one while preserving applied history.
- A059: Compensation handles multiple retries and reverses all excess net units.
- A060: Crash after compensation preserves reversals and allows safe re-compensation of net.
- A061: Dependency unlocks from done, even if checkpoint-first missed effect.
- A062: No start when dependencies are unmet or step already done.
- A063: Illegal action kind, wrong step ID, wrong phase and terminal action rejected.
- A064: No mutation of input states or action dictionaries during transition.
- A065: Normal transition precedes crash in enabled action ordering.
- A066: Net cannot become negative for every reached valid state in generated cases.

## Rule engine

- A067: Always rule evaluated in initial state.
- A068: Always rule evaluated at crash/down state.
- A069: Always rule evaluated at active state after effect.
- A070: Terminal rule not evaluated in active or down states, even all done.
- A071: Terminal rule evaluated in completed idle state.
- A072: Exact le, ge, eq behavior at boundary and adjacent values.
- A073: Done field converted to integer 0/1, not truthiness of string.
- A074: Applied distinguishes historical effect from net after reversal.
- A075: Reversed counts actual compensation units.
- A076: Mixed signed terms compute exact sum across steps and fields.
- A077: Violation identifiers sorted deterministically.
- A078: Multiple simultaneous violations count once in terminal_violations.
- A079: A rule's violation count includes distinct states, not visits.
- A080: An initial violation produces zero-action witness.
- A081: A terminal-only net invariant can pass despite earlier duplicates.

## Search and bounded completeness

- A082: BFS golden full report for duplicate-charge.
- A083: BFS golden full report for stable-key.
- A084: BFS golden full report for shared-transaction.
- A085: BFS golden full report for missing-effect.
- A086: BFS golden full report for compensation-history.
- A087: BFS golden full report for compensation-net-only.
- A088: BFS golden full report for compensation-transient.
- A089: BFS golden full report for no-crash-control.
- A090: BFS golden full report for checkout-chain.
- A091: BFS golden full report for parallel-ready.
- A092: BFS golden full report for two-crashes.
- A093: BFS golden full report for initial-violation.
- A094: Independent tree oracle verifies at least 250 generated scenarios, all protocols represented, with deterministic seed.
- A095: Oracle compares reachable state keys, not only counts; use a test-only traversal hook or separately collect production enabled/transition reachable keys.
- A096: Oracle compares edge counts including edges to already visited states.
- A097: Oracle compares shortest violation lengths and violation-state counts for every rule.
- A098: Oracle compares terminal states, terminal violations and max discovery depth.
- A099: BFS predecessor reconstruction returns exact state and trace for witness.
- A100: BFS stable tie order chooses earlier ready ID and normal before crash.
- A101: Repeated states reached via different scheduling paths counted once.
- A102: Search does not stop on first rule violation.
- A103: Search detects missing effects even with no duplicate historical applied count.
- A104: Safe report requires complete exploration and reachable terminal.
- A105: Unsafe report includes transient violation even if all terminal rules pass.
- A106: State cap one reports incomplete before counting first new edge.
- A107: Edge cap one reports incomplete on attempted additional legal edge.
- A108: Exact state count cap completes when no further new states exist.
- A109: Exact edge count cap completes when no further transitions exist.
- A110: State cap permits edges to visited states when no new-state discovery required.
- A111: Incomplete report preserves observed violation and does not claim safe.
- A112: Incomplete without observed violation yields unknown.
- A113: Both incomplete cap modes exit 2 regardless of verdict.
- A114: Reject invalid caps and bool cap inputs before exploration.
- A115: First terminal witness is shortest and replayable.
- A116: Deadlock classification unit-tested with injected graph (valid DAG model has none).
- A117: Synthetic complete/no-terminal search classification unit-tested as unsafe.
- A118: Report size cap rejects oversize without partial success output.
- A119: Deterministic reports across repeated runs and hash randomization.
- A120: Search never launches subprocess or creates SQLite database.
- A121: Search stores predecessor chain rather than full trace per visited node; inspect data structure and test reconstruction.
- A122: Maximum configured crash count honored on all explored paths.

## Trace and replay

- A123: Extract golden duplicate-charge witness exactly.
- A124: Extract terminal witness from safe model.
- A125: Reject unknown rule or rule with no witness.
- A126: Reject witness extraction from incomplete search.
- A127: Trace digest computed from normalized scenario, equal across input field ordering.
- A128: Reject tampered digest and different scenario ID.
- A129: Reject unknown trace keys, schema version and malformed actions.
- A130: Reject unknown state keys, missing step counts and boolean/int mismatch.
- A131: Reject incorrect final applied, reversed, done, phase, active or crash count.
- A132: Reject >128 actions and over-limit trace file.
- A133: Replay zero actions yields one frame at initial state.
- A134: Replay nonterminal valid trace without falsely calling workflow complete.
- A135: Replay witness with terminal-only violation exits 1.
- A136: Replay transient violation remains ever_violated even if later repaired.
- A137: Replay trace ending down yields nonterminal final state.
- A138: Replay trace ending after restart correctly preserves durable fields.
- A139: Replay frame indices, null initial action and sorted violation IDs are exact.
- A140: Replay rejects impossible crash or repeated restart.
- A141: Replay rejects start of wrong dependency order.
- A142: Replay rejects incorrect final state even with valid action sequence.
- A143: Replay doesn't mutate scenario or trace.

## Strategy comparison

- A144: Compare all five protocols on same scenario, canonical protocol order.
- A145: Reject unknown step and duplicate, unsupported or fewer than two protocols.
- A146: Only selected step protocol changes; all rules and other steps unchanged.
- A147: Variant digests differ for different normalized protocols.
- A148: Compare exposes historical vs net compensation distinction.
- A149: Compare exposes checkpoint-first missing effect failure.
- A150: Compare exposes retry vs dedup and atomic on same scenario.
- A151: Variant limits independent, incomplete variant makes overall incomplete.
- A152: Compare exit 1 if any complete unsafe variant, 0 if all safe.
- A153: Variant witness rejected when replayed against mismatching original scenario.
- A154: Variant witness replay succeeds against explicitly changed scenario.
- A155: Original scenario and variant reports are independent defensive values.

## Actual SQLite verification

- A156: Real no-fault retry trace yields committed applied=1/done=true.
- A157: Real post-effect crash child exits 77; next process produces duplicate effect.
- A158: Real pre-effect crash does not commit effect before restart.
- A159: Real post-both crash preserves done and no repeat.
- A160: Real dedup post-effect crash uses persistent key and avoids duplicate.
- A161: Real atomic crash-before-commit leaves both unchanged.
- A162: Real atomic crash-after-commit persists both.
- A163: Real checkpoint-first post-mark crash persists done and missing effect.
- A164: Real checkpoint-first no-fault trace completes effect.
- A165: Real compensation duplicate trace retains applied count and commits reversals.
- A166: Real crash after compensation preserves reversal before restart.
- A167: Real trace with two crashes actually launches multiple processes and sees two exit codes 77.
- A168: Real trace ending down does not manufacture restart.
- A169: Real trace ending after restart produces observation without fictitious durable writes.
- A170: Real empty trace initializes database without launching worker.
- A171: Real multi-step DAG trace uses ready dependency order and distinct step rows.
- A172: Real normal segment exit code zero; crash segment exit code 77 recorded.
- A173: Worker snapshots read actual SQL rows, not model-derived values (test via independent fixture and inspect implementation).
- A174: Parent independently reopens DB after process exit; compare snapshot to model.
- A175: Initial and every replay frame have ordered durable observations when verified.
- A176: At least 20 real-process replay cases across protocols/failure points; parameterized subcases permitted in this criterion.
- A177: Worker never imports model transition or reference oracle; architecture test.
- A178: Worker SQL uses parameters and fixed schema, no user SQL.
- A179: Worker reject illegal action independently from parent model (direct internal worker test).
- A180: Worker crash uses os._exit(77) after committed operations and flushed receipt.
- A181: Unexpected exit code yields verified=false and exit 2.
- A182: Missing or extra receipt yields verified=false and exit 2.
- A183: Malformed receipt or wrong index/action yields verified=false and exit 2.
- A184: Injected actual snapshot mismatch yields verified=false with expected/observed field.
- A185: Injected final independent SELECT mismatch yields verified=false.
- A186: Injected timeout terminates/reaps child and reports verified=false.
- A187: DB query error yields verified=false, not a safe result.
- A188: No arbitrary executable, shell, DB path or external endpoint accepted by CLI.
- A189: Temporary DB cleanup on success and failure, including Windows close ordering.
- A190: Verified unsafe trace exits 1; verified nonviolating trace exits 0.
- A191: Receipt deterministic with no process IDs, timings or machine paths.
- A192: Verify validates malformed/tampered trace before starting child process.

## Reporting and Studio

- A193: JSON exact keys, sorted keys, UTF-8, final LF and no NaN.
- A194: Audit CSV exact header, one row per rule and correct empty witness length.
- A195: Text audit clearly includes completeness, verdict, rule counts and witnesses.
- A196: Text incomplete report clearly distinguishes unknown/observed unsafe from pass.
- A197: Replay text includes terminal and ever_violated independently.
- A198: Compare text includes variant protocol and observed results without auto-fix claim.
- A199: Verify text distinguishes real process evidence from model verdict.
- A200: HTML report contains complete escaped JSON for audit/replay/compare/verify.
- A201: HTML hostile scenario labels and strings cannot inject markup/script.
- A202: SARIF v2.1.0 structure, one result per observed violated rule.
- A203: SARIF includes witness, digest and completeness without fake source locations.
- A204: SARIF incomplete notification is warning, never success claim.
- A205: SARIF safe audit has zero results.
- A206: Unsupported format/mode combination rejected before executing workflow.
- A207: Studio embeds scenario, audit and precomputed witness frame data.
- A208: Studio witness dedup uses identical action list, preserving all rule labels.
- A209: Studio contains DAG and readable textual dependency list.
- A210: Studio controls: select witness, previous, next, reset and range slider.
- A211: Studio action, phase, active ID, crash count and frame rule status displayed.
- A212: Studio per-step table contains done, applied, reversed and net.
- A213: Studio distinguishes terminal, nonterminal and incomplete.
- A214: Studio zero-action witness can display frame zero safely.
- A215: Studio no-witness and missing-terminal state handled without JS error.
- A216: Studio JSON escaping prevents </script>, ampersand and U+2028/2029 injection.
- A217: Studio uses textContent/createTextNode and no innerHTML/eval/Function/network.
- A218: Studio payload >4 MiB fails closed without partial report.
- A219: Studio accessible labels, native controls, semantic tables and responsive CSS.
- A220: Studio HTML is self-contained; no external scripts, fonts or styles.
- A221: Studio deterministic generated bytes for same inputs.
- A222: No renderer mutates report; no renderer writes files.

## CLI, quality and delivery

- A223: CLI help/version succeed without simulation, version 0.1.0.
- A224: CLI list returns all 12 built-in IDs in sorted order from arbitrary cwd.
- A225: CLI path and builtin scenario produce identical report.
- A226: CLI safe audit exits 0, unsafe audit exits 1, invalid input exits 2.
- A227: CLI replay/compare/verify exit semantics match specification.
- A228: CLI bad arguments and invalid caps have clean stderr and empty stdout.
- A229: CLI missing/unreadable file and malformed trace have clean error.
- A230: CLI UTF-8 LF bytes on all platforms including Unicode labels.
- A231: CLI broken pipe handled without traceback or fake successful report.
- A232: Public imports silent, no filesystem writes, no worker or browser launch.
- A233: Runtime requires standard library only; no external network calls.
- A234: Original fixture/spec/reference files match immutable SHA256 manifest.
- A235: All 12 golden reports matched by production audit in automated suite.
- A236: Benchmark small and medium scenarios with actual observed states/edges and timings; no timing assertion or synthetic performance claim (document receipt test verifies fields, actual measurements separately reported).
- A237: README includes quickstart safe/unsafe expected exit codes, replay and verify examples, model semantics, limits and contribution guidance (test documentation presence and key terms).
- A238: README documents single-worker scope and no real external systems, power-loss or unbounded proof claims.
- A239: CI workflow six OS/version jobs, unittest, compileall and immutable hash verification; validate file content in test without extra parser dependency.
- A240: Implementation report maps every criterion to named test and separates local tests, hosted CI, and optional browser check status (verify mapping in CI, avoid self-referential report result assertion).

Total: 240 mandatory criteria.
````

## Embedded file: `examples/checkout-chain.scenario.json`

````json
{
  "id": "checkout-chain",
  "max_crashes": 1,
  "rules": [
    {
      "id": "charge-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    },
    {
      "id": "notice-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "notify"
        }
      ],
      "value": 1,
      "when": "always"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "order",
      "label": "Order",
      "protocol": "atomic"
    },
    {
      "depends_on": [
        "order"
      ],
      "id": "charge",
      "label": "Charge",
      "protocol": "dedup"
    },
    {
      "depends_on": [
        "charge"
      ],
      "id": "notify",
      "label": "Notify",
      "protocol": "retry"
    }
  ],
  "title": "Checkout Chain"
}
````

## Embedded file: `examples/compensation-history.scenario.json`

````json
{
  "id": "compensation-history",
  "max_crashes": 1,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "compensate"
    }
  ],
  "title": "Compensation History"
}
````

## Embedded file: `examples/compensation-net-only.scenario.json`

````json
{
  "id": "compensation-net-only",
  "max_crashes": 1,
  "rules": [
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "compensate"
    }
  ],
  "title": "Compensation Net Only"
}
````

## Embedded file: `examples/compensation-transient.scenario.json`

````json
{
  "id": "compensation-transient",
  "max_crashes": 1,
  "rules": [
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    },
    {
      "id": "net-limit",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "compensate"
    }
  ],
  "title": "Compensation Transient"
}
````

## Embedded file: `examples/duplicate-charge.scenario.json`

````json
{
  "id": "duplicate-charge",
  "max_crashes": 1,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "retry"
    }
  ],
  "title": "Duplicate Charge"
}
````

## Embedded file: `examples/duplicate-charge.trace.json`

````json
{
  "actions": [
    {
      "kind": "start",
      "step": "charge"
    },
    {
      "kind": "effect",
      "step": "charge"
    },
    {
      "kind": "crash",
      "step": "charge"
    },
    {
      "kind": "restart",
      "step": null
    },
    {
      "kind": "start",
      "step": "charge"
    },
    {
      "kind": "effect",
      "step": "charge"
    }
  ],
  "final_state": {
    "active": "charge",
    "applied": {
      "charge": 2
    },
    "crashes": 1,
    "done": [],
    "phase": "effected",
    "reversed": {
      "charge": 0
    }
  },
  "scenario": "duplicate-charge",
  "scenario_digest": "2f83aa4e9aa2f7d2643c329e8741313bf145cd2d1e0936f205071cd19da05719",
  "schema_version": 1
}
````

## Embedded file: `examples/golden-audits.json`

````json
{
  "checkout-chain": {
    "complete": true,
    "deadlocks": 0,
    "edges": 42,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "order"
        },
        {
          "kind": "atomic_commit",
          "step": "order"
        },
        {
          "kind": "finish",
          "step": "order"
        },
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        },
        {
          "kind": "start",
          "step": "notify"
        },
        {
          "kind": "effect",
          "step": "notify"
        },
        {
          "kind": "checkpoint",
          "step": "notify"
        },
        {
          "kind": "finish",
          "step": "notify"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1,
          "notify": 1,
          "order": 1
        },
        "crashes": 0,
        "done": [
          "charge",
          "notify",
          "order"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0,
          "notify": 0,
          "order": 0
        }
      },
      "scenario": "checkout-chain",
      "scenario_digest": "7b34193685e136b580b131ceb4eedf95a230d6bad94a5dfb86d752fbf5fb6e20",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 15,
    "mode": "audit",
    "rules": [
      {
        "id": "charge-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      },
      {
        "id": "notice-once",
        "violating_states": 3,
        "when": "always",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "order"
            },
            {
              "kind": "atomic_commit",
              "step": "order"
            },
            {
              "kind": "finish",
              "step": "order"
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "checkpoint",
              "step": "charge"
            },
            {
              "kind": "finish",
              "step": "charge"
            },
            {
              "kind": "start",
              "step": "notify"
            },
            {
              "kind": "effect",
              "step": "notify"
            },
            {
              "kind": "crash",
              "step": "notify"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "notify"
            },
            {
              "kind": "effect",
              "step": "notify"
            }
          ],
          "final_state": {
            "active": "notify",
            "applied": {
              "charge": 1,
              "notify": 2,
              "order": 1
            },
            "crashes": 1,
            "done": [
              "charge",
              "order"
            ],
            "phase": "effected",
            "reversed": {
              "charge": 0,
              "notify": 0,
              "order": 0
            }
          },
          "scenario": "checkout-chain",
          "scenario_digest": "7b34193685e136b580b131ceb4eedf95a230d6bad94a5dfb86d752fbf5fb6e20",
          "schema_version": 1
        }
      }
    ],
    "scenario": "checkout-chain",
    "scenario_digest": "7b34193685e136b580b131ceb4eedf95a230d6bad94a5dfb86d752fbf5fb6e20",
    "schema_version": 1,
    "states": 37,
    "terminal_violations": 1,
    "terminals": 3,
    "verdict": "unsafe"
  },
  "compensation-history": {
    "complete": true,
    "deadlocks": 0,
    "edges": 22,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "compensate",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "compensation-history",
      "scenario_digest": "430ec2bf1ba6e8610bd4b6923d8e534e6a9d2f46a856836f84b5611cd3915a4f",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 9,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 4,
        "when": "always",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": "charge",
            "applied": {
              "charge": 2
            },
            "crashes": 1,
            "done": [],
            "phase": "effected",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "compensation-history",
          "scenario_digest": "430ec2bf1ba6e8610bd4b6923d8e534e6a9d2f46a856836f84b5611cd3915a4f",
          "schema_version": 1
        }
      },
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "compensation-history",
    "scenario_digest": "430ec2bf1ba6e8610bd4b6923d8e534e6a9d2f46a856836f84b5611cd3915a4f",
    "schema_version": 1,
    "states": 21,
    "terminal_violations": 1,
    "terminals": 3,
    "verdict": "unsafe"
  },
  "compensation-net-only": {
    "complete": true,
    "deadlocks": 0,
    "edges": 22,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "compensate",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "compensation-net-only",
      "scenario_digest": "d00b30f658cff3e4813310114a3955250c1dd1ded57311a1b1a61538475dd4c8",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 9,
    "mode": "audit",
    "rules": [
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "compensation-net-only",
    "scenario_digest": "d00b30f658cff3e4813310114a3955250c1dd1ded57311a1b1a61538475dd4c8",
    "schema_version": 1,
    "states": 21,
    "terminal_violations": 0,
    "terminals": 3,
    "verdict": "safe"
  },
  "compensation-transient": {
    "complete": true,
    "deadlocks": 0,
    "edges": 22,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "compensate",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "compensation-transient",
      "scenario_digest": "7472d13b05d13d0c1c50050ce483e87585cc1e701e2a8f2ef0d6668d3a319830",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 9,
    "mode": "audit",
    "rules": [
      {
        "id": "net-limit",
        "violating_states": 1,
        "when": "always",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": "charge",
            "applied": {
              "charge": 2
            },
            "crashes": 1,
            "done": [],
            "phase": "effected",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "compensation-transient",
          "scenario_digest": "7472d13b05d13d0c1c50050ce483e87585cc1e701e2a8f2ef0d6668d3a319830",
          "schema_version": 1
        }
      },
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "compensation-transient",
    "scenario_digest": "7472d13b05d13d0c1c50050ce483e87585cc1e701e2a8f2ef0d6668d3a319830",
    "schema_version": 1,
    "states": 21,
    "terminal_violations": 0,
    "terminals": 3,
    "verdict": "unsafe"
  },
  "duplicate-charge": {
    "complete": true,
    "deadlocks": 0,
    "edges": 18,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "duplicate-charge",
      "scenario_digest": "2f83aa4e9aa2f7d2643c329e8741313bf145cd2d1e0936f205071cd19da05719",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 8,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 3,
        "when": "always",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": "charge",
            "applied": {
              "charge": 2
            },
            "crashes": 1,
            "done": [],
            "phase": "effected",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "duplicate-charge",
          "scenario_digest": "2f83aa4e9aa2f7d2643c329e8741313bf145cd2d1e0936f205071cd19da05719",
          "schema_version": 1
        }
      },
      {
        "id": "net-once",
        "violating_states": 1,
        "when": "terminal",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "checkpoint",
              "step": "charge"
            },
            {
              "kind": "finish",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": null,
            "applied": {
              "charge": 2
            },
            "crashes": 1,
            "done": [
              "charge"
            ],
            "phase": "idle",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "duplicate-charge",
          "scenario_digest": "2f83aa4e9aa2f7d2643c329e8741313bf145cd2d1e0936f205071cd19da05719",
          "schema_version": 1
        }
      }
    ],
    "scenario": "duplicate-charge",
    "scenario_digest": "2f83aa4e9aa2f7d2643c329e8741313bf145cd2d1e0936f205071cd19da05719",
    "schema_version": 1,
    "states": 18,
    "terminal_violations": 1,
    "terminals": 3,
    "verdict": "unsafe"
  },
  "initial-violation": {
    "complete": true,
    "deadlocks": 0,
    "edges": 10,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "a"
        },
        {
          "kind": "atomic_commit",
          "step": "a"
        },
        {
          "kind": "finish",
          "step": "a"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "a": 1
        },
        "crashes": 0,
        "done": [
          "a"
        ],
        "phase": "idle",
        "reversed": {
          "a": 0
        }
      },
      "scenario": "initial-violation",
      "scenario_digest": "d64b6d13744a20a8a579f6981ed1ba43f9e2a5b192c4447a2b329d054c9e7f21",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 5,
    "mode": "audit",
    "rules": [
      {
        "id": "impossible-initial",
        "violating_states": 5,
        "when": "always",
        "witness": {
          "actions": [],
          "final_state": {
            "active": null,
            "applied": {
              "a": 0
            },
            "crashes": 0,
            "done": [],
            "phase": "idle",
            "reversed": {
              "a": 0
            }
          },
          "scenario": "initial-violation",
          "scenario_digest": "d64b6d13744a20a8a579f6981ed1ba43f9e2a5b192c4447a2b329d054c9e7f21",
          "schema_version": 1
        }
      }
    ],
    "scenario": "initial-violation",
    "scenario_digest": "d64b6d13744a20a8a579f6981ed1ba43f9e2a5b192c4447a2b329d054c9e7f21",
    "schema_version": 1,
    "states": 10,
    "terminal_violations": 0,
    "terminals": 2,
    "verdict": "unsafe"
  },
  "missing-effect": {
    "complete": true,
    "deadlocks": 0,
    "edges": 14,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "missing-effect",
      "scenario_digest": "9db811d39a0eb782cb7a8d5a5cc1fc3c061d769b2146fbfa570b224937541d65",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 6,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 0,
        "when": "always",
        "witness": null
      },
      {
        "id": "net-once",
        "violating_states": 1,
        "when": "terminal",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "checkpoint",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            }
          ],
          "final_state": {
            "active": null,
            "applied": {
              "charge": 0
            },
            "crashes": 1,
            "done": [
              "charge"
            ],
            "phase": "idle",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "missing-effect",
          "scenario_digest": "9db811d39a0eb782cb7a8d5a5cc1fc3c061d769b2146fbfa570b224937541d65",
          "schema_version": 1
        }
      }
    ],
    "scenario": "missing-effect",
    "scenario_digest": "9db811d39a0eb782cb7a8d5a5cc1fc3c061d769b2146fbfa570b224937541d65",
    "schema_version": 1,
    "states": 14,
    "terminal_violations": 1,
    "terminals": 3,
    "verdict": "unsafe"
  },
  "no-crash-control": {
    "complete": true,
    "deadlocks": 0,
    "edges": 4,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "no-crash-control",
      "scenario_digest": "8a0354bccf9dff06bf451b5bc703e66abef2b672c41081f8770e3da3f57c5527",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 0,
    "max_depth": 4,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 0,
        "when": "always",
        "witness": null
      },
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "no-crash-control",
    "scenario_digest": "8a0354bccf9dff06bf451b5bc703e66abef2b672c41081f8770e3da3f57c5527",
    "schema_version": 1,
    "states": 5,
    "terminal_violations": 0,
    "terminals": 1,
    "verdict": "safe"
  },
  "parallel-ready": {
    "complete": true,
    "deadlocks": 0,
    "edges": 66,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "a"
        },
        {
          "kind": "effect",
          "step": "a"
        },
        {
          "kind": "checkpoint",
          "step": "a"
        },
        {
          "kind": "finish",
          "step": "a"
        },
        {
          "kind": "start",
          "step": "b"
        },
        {
          "kind": "atomic_commit",
          "step": "b"
        },
        {
          "kind": "finish",
          "step": "b"
        },
        {
          "kind": "start",
          "step": "join"
        },
        {
          "kind": "effect",
          "step": "join"
        },
        {
          "kind": "checkpoint",
          "step": "join"
        },
        {
          "kind": "finish",
          "step": "join"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "a": 1,
          "b": 1,
          "join": 1
        },
        "crashes": 0,
        "done": [
          "a",
          "b",
          "join"
        ],
        "phase": "idle",
        "reversed": {
          "a": 0,
          "b": 0,
          "join": 0
        }
      },
      "scenario": "parallel-ready",
      "scenario_digest": "5576ffac3dd7d7788d038183502954a6d768575e6b3cc90ceb3aa83257bc7296",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 12,
    "mode": "audit",
    "rules": [
      {
        "id": "a-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      },
      {
        "id": "b-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      },
      {
        "id": "join-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "parallel-ready",
    "scenario_digest": "5576ffac3dd7d7788d038183502954a6d768575e6b3cc90ceb3aa83257bc7296",
    "schema_version": 1,
    "states": 52,
    "terminal_violations": 0,
    "terminals": 2,
    "verdict": "safe"
  },
  "shared-transaction": {
    "complete": true,
    "deadlocks": 0,
    "edges": 10,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "atomic_commit",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "shared-transaction",
      "scenario_digest": "fce967956cddceb0ab6a5a4ff59e3f35fcadfb81ba0513eaff7c1967f1be8ec9",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 5,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 0,
        "when": "always",
        "witness": null
      },
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "shared-transaction",
    "scenario_digest": "fce967956cddceb0ab6a5a4ff59e3f35fcadfb81ba0513eaff7c1967f1be8ec9",
    "schema_version": 1,
    "states": 10,
    "terminal_violations": 0,
    "terminals": 2,
    "verdict": "safe"
  },
  "stable-key": {
    "complete": true,
    "deadlocks": 0,
    "edges": 16,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "stable-key",
      "scenario_digest": "c3e8e90422c46c64f10d143f2016015800f13899fd7a58e8e303ba6eb5cd9d1a",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 1,
    "max_depth": 6,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-once",
        "violating_states": 0,
        "when": "always",
        "witness": null
      },
      {
        "id": "net-once",
        "violating_states": 0,
        "when": "terminal",
        "witness": null
      }
    ],
    "scenario": "stable-key",
    "scenario_digest": "c3e8e90422c46c64f10d143f2016015800f13899fd7a58e8e303ba6eb5cd9d1a",
    "schema_version": 1,
    "states": 15,
    "terminal_violations": 0,
    "terminals": 2,
    "verdict": "safe"
  },
  "two-crashes": {
    "complete": true,
    "deadlocks": 0,
    "edges": 41,
    "first_deadlock": null,
    "first_terminal": {
      "actions": [
        {
          "kind": "start",
          "step": "charge"
        },
        {
          "kind": "effect",
          "step": "charge"
        },
        {
          "kind": "checkpoint",
          "step": "charge"
        },
        {
          "kind": "finish",
          "step": "charge"
        }
      ],
      "final_state": {
        "active": null,
        "applied": {
          "charge": 1
        },
        "crashes": 0,
        "done": [
          "charge"
        ],
        "phase": "idle",
        "reversed": {
          "charge": 0
        }
      },
      "scenario": "two-crashes",
      "scenario_digest": "eb2e7b7a04184d0c9664a0e0a6f70cdcb1447aec6232839a6a140a48bf7ca7ab",
      "schema_version": 1
    },
    "limit": null,
    "limits": {
      "edges": 200000,
      "states": 50000
    },
    "max_crashes": 2,
    "max_depth": 12,
    "mode": "audit",
    "rules": [
      {
        "id": "at-most-twice",
        "violating_states": 3,
        "when": "always",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": "charge",
            "applied": {
              "charge": 3
            },
            "crashes": 2,
            "done": [],
            "phase": "effected",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "two-crashes",
          "scenario_digest": "eb2e7b7a04184d0c9664a0e0a6f70cdcb1447aec6232839a6a140a48bf7ca7ab",
          "schema_version": 1
        }
      },
      {
        "id": "net-once",
        "violating_states": 3,
        "when": "terminal",
        "witness": {
          "actions": [
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "crash",
              "step": "charge"
            },
            {
              "kind": "restart",
              "step": null
            },
            {
              "kind": "start",
              "step": "charge"
            },
            {
              "kind": "effect",
              "step": "charge"
            },
            {
              "kind": "checkpoint",
              "step": "charge"
            },
            {
              "kind": "finish",
              "step": "charge"
            }
          ],
          "final_state": {
            "active": null,
            "applied": {
              "charge": 2
            },
            "crashes": 1,
            "done": [
              "charge"
            ],
            "phase": "idle",
            "reversed": {
              "charge": 0
            }
          },
          "scenario": "two-crashes",
          "scenario_digest": "eb2e7b7a04184d0c9664a0e0a6f70cdcb1447aec6232839a6a140a48bf7ca7ab",
          "schema_version": 1
        }
      }
    ],
    "scenario": "two-crashes",
    "scenario_digest": "eb2e7b7a04184d0c9664a0e0a6f70cdcb1447aec6232839a6a140a48bf7ca7ab",
    "schema_version": 1,
    "states": 38,
    "terminal_violations": 3,
    "terminals": 6,
    "verdict": "unsafe"
  }
}
````

## Embedded file: `examples/initial-violation.scenario.json`

````json
{
  "id": "initial-violation",
  "max_crashes": 1,
  "rules": [
    {
      "id": "impossible-initial",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "done",
          "step": "a"
        }
      ],
      "value": 1,
      "when": "always"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "a",
      "label": "A",
      "protocol": "atomic"
    }
  ],
  "title": "Initial Violation"
}
````

## Embedded file: `examples/missing-effect.scenario.json`

````json
{
  "id": "missing-effect",
  "max_crashes": 1,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "checkpoint-first"
    }
  ],
  "title": "Missing Effect"
}
````

## Embedded file: `examples/no-crash-control.scenario.json`

````json
{
  "id": "no-crash-control",
  "max_crashes": 0,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "retry"
    }
  ],
  "title": "No Crash Control"
}
````

## Embedded file: `examples/parallel-ready.scenario.json`

````json
{
  "id": "parallel-ready",
  "max_crashes": 1,
  "rules": [
    {
      "id": "a-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "a"
        }
      ],
      "value": 1,
      "when": "terminal"
    },
    {
      "id": "b-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "b"
        }
      ],
      "value": 1,
      "when": "terminal"
    },
    {
      "id": "join-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "join"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "a",
      "label": "A",
      "protocol": "dedup"
    },
    {
      "depends_on": [],
      "id": "b",
      "label": "B",
      "protocol": "atomic"
    },
    {
      "depends_on": [
        "a",
        "b"
      ],
      "id": "join",
      "label": "Join",
      "protocol": "dedup"
    }
  ],
  "title": "Parallel Ready"
}
````

## Embedded file: `examples/shared-transaction.scenario.json`

````json
{
  "id": "shared-transaction",
  "max_crashes": 1,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "atomic"
    }
  ],
  "title": "Shared Transaction"
}
````

## Embedded file: `examples/stable-key.scenario.json`

````json
{
  "id": "stable-key",
  "max_crashes": 1,
  "rules": [
    {
      "id": "at-most-once",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "dedup"
    }
  ],
  "title": "Stable Key"
}
````

## Embedded file: `examples/two-crashes.scenario.json`

````json
{
  "id": "two-crashes",
  "max_crashes": 2,
  "rules": [
    {
      "id": "at-most-twice",
      "op": "le",
      "terms": [
        {
          "coefficient": 1,
          "field": "applied",
          "step": "charge"
        }
      ],
      "value": 2,
      "when": "always"
    },
    {
      "id": "net-once",
      "op": "eq",
      "terms": [
        {
          "coefficient": 1,
          "field": "net",
          "step": "charge"
        }
      ],
      "value": 1,
      "when": "terminal"
    }
  ],
  "schema_version": 1,
  "steps": [
    {
      "depends_on": [],
      "id": "charge",
      "label": "Charge",
      "protocol": "retry"
    }
  ],
  "title": "Two Crashes"
}
````

## Embedded file: `reference/generate_goldens.py`

````python
"""Independent small-model specification oracle, not the production engine.
Run only to verify/recreate fixture bytes in a scratch copy, never change acceptance inputs.
Uses recursive path enumeration without production imports; intended for shipped small models.
"""
import json
import hashlib
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]

def canonical(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')

def normalized(s):
    s = json.loads(json.dumps(s))
    s['steps'].sort(key=lambda a:a['id'])
    for st in s['steps']: st['depends_on'].sort()
    s['rules'].sort(key=lambda r:r['id'])
    for r in s['rules']: r['terms'].sort(key=lambda t:(t['step'],t['field']))
    return s

def oracle(s):
    s=normalized(s)
    ids=[x['id'] for x in s['steps']]
    steps={x['id']:x for x in s['steps']}
    base={'done':[], 'applied':dict.fromkeys(ids,0),'reversed':dict.fromkeys(ids,0),'crashes':0,'phase':'idle','active':None}
    # Each full path is explored independently; record shortest lexicographic successor ordinal path.
    seen={}; outgoing={}; paths=0
    def terminal(v): return v['phase']=='idle' and len(v['done'])==len(ids)
    def successors(v):
        if terminal(v): return []
        phase=v['phase']; a=v['active']; out=[]
        def emit(kind,step,**updates):
            nxt=json.loads(json.dumps(v)); nxt.update(updates); out.append(({'kind':kind,'step':step},nxt))
        if phase=='idle':
            for i in ids:
                if i not in v['done'] and set(steps[i]['depends_on'])<=set(v['done']): emit('start',i,phase='before',active=i)
            return out
        if phase=='down': emit('restart',None,phase='idle'); return out
        protocol=steps[a]['protocol']; app=v['applied'].copy(); rev=v['reversed'].copy(); done=sorted(set(v['done'])|{a})
        if phase=='before':
            if protocol=='atomic':
                app[a]+=1; emit('atomic_commit',a,phase='both',applied=app,done=done)
            elif protocol=='checkpoint-first': emit('checkpoint',a,phase='marked',done=done)
            else:
                if protocol!='dedup' or not app[a]: app[a]+=1
                emit('effect',a,phase='effected',applied=app)
        elif phase=='effected':
            if protocol=='compensate':
                rev[a]+=max(0,app[a]-rev[a]-1); emit('compensate',a,phase='compensated',reversed=rev)
            else: emit('checkpoint',a,phase='both',done=done)
        elif phase=='marked':
            app[a]+=1; emit('effect',a,phase='both',applied=app)
        elif phase=='compensated': emit('checkpoint',a,phase='both',done=done)
        elif phase=='both': emit('finish',a,phase='idle',active=None)
        else: raise AssertionError(phase)
        if v['crashes']<s['max_crashes']: emit('crash',a,phase='down',active=None,crashes=v['crashes']+1)
        return out
    def visit(v, actions, order):
        nonlocal paths
        paths+=1
        if paths>1_000_000: raise RuntimeError('reference tree too large')
        k=canonical(v); rank=(len(actions),order)
        if k not in seen or rank<seen[k][0]: seen[k]=(rank,v,actions)
        succ=successors(v); outgoing[k]=len(succ)
        for i,(a,nxt) in enumerate(succ): visit(nxt,actions+[a],order+(i,))
    visit(base,[],())
    digest=hashlib.sha256(canonical(s)).hexdigest()
    def trace(row):
        return {'schema_version':1,'scenario':s['id'],'scenario_digest':digest,'actions':row[2],'final_state':row[1]}
    def bad(v,r):
        if r['when']=='terminal' and not terminal(v): return False
        val=0
        for t in r['terms']:
            i=t['step']; f=t['field']; value=int(i in v['done']) if f=='done' else v['applied'][i]-v['reversed'][i] if f=='net' else v[f][i]
            val+=t['coefficient']*value
        target=r['value']; return not {'le':val<=target,'ge':val>=target,'eq':val==target}[r['op']]
    ordered=sorted(seen.values(),key=lambda r:r[0]); terminals=[row for row in ordered if terminal(row[1])]; dead=[row for row in ordered if not terminal(row[1]) and outgoing[canonical(row[1])]==0]
    rules=[]
    for r in s['rules']:
        violations=[row for row in ordered if bad(row[1],r)]
        rules.append({'id':r['id'],'when':r['when'],'violating_states':len(violations),'witness':trace(violations[0]) if violations else None})
    tv=sum(any(bad(row[1],r) for r in s['rules']) for row in terminals)
    return {'schema_version':1,'mode':'audit','scenario':s['id'],'scenario_digest':digest,'max_crashes':s['max_crashes'],'limits':{'states':50000,'edges':200000},'complete':True,'limit':None,'verdict':'unsafe' if dead or not terminals or any(r['violating_states'] for r in rules) else 'safe','states':len(seen),'edges':sum(outgoing.values()),'max_depth':max(row[0][0] for row in ordered),'terminals':len(terminals),'terminal_violations':tv,'deadlocks':len(dead),'first_terminal':trace(terminals[0]) if terminals else None,'first_deadlock':trace(dead[0]) if dead else None,'rules':rules}

def dump(path,data): path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')

def main():
    examples=ROOT/'examples'; out={}
    for f in sorted(examples.glob('*.scenario.json')):
        s=json.loads(f.read_text(encoding='utf-8')); out[s['id']]=oracle(s)
    dump(examples/'golden-audits.json',out)
    duplicate=next(r['witness'] for r in out['duplicate-charge']['rules'] if r['id']=='at-most-once')
    dump(examples/'duplicate-charge.trace.json',duplicate)
    print('scenario verdict states edges terminal violations')
    for k,v in out.items(): print(k,v['verdict'],v['states'],v['edges'],v['terminals'],v['terminal_violations'])

if __name__=='__main__': main()
````

## Embedded file: `reference/verify_immutable.py`

````python
"""Verify shipped immutable inputs with Python stdlib on any supported OS."""
from pathlib import Path
import hashlib
import sys

root = Path(__file__).resolve().parents[1]
manifest = root / 'docs' / 'IMMUTABLE_SHA256.txt'
failed = False
for line in manifest.read_text(encoding='utf-8').splitlines():
    expected, name = line.split('  ', 1)
    path = root / name
    actual = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else 'MISSING'
    ok = actual == expected
    print(f'{name}: {"OK" if ok else "FAIL"}')
    failed |= not ok
sys.exit(int(failed))
````

## Embedded file: `docs/IMMUTABLE_SHA256.txt`

````text
537b8f535c4fe94adddf56d64d45498f60ff5bf407bc7be567f28abad6019506  docs/SPEC.md
c7be44c1ba0ea2dfa4ad3575910d1d1b1ff3a7e7534995cdb357261e2660480b  docs/ACCEPTANCE.md
903f75d73bee71d5134d40abda3146a3c1a4a0c3a4374599b59cc99a06105b81  examples/checkout-chain.scenario.json
dd835d5bb6ff2c2e7642ab6606b5c7025e55eafa0b8677a1e3d822baee2a9db1  examples/compensation-history.scenario.json
8302723534397f12d06ae7962789e78b8d93b0b037ad78e4a12067347c8b9d69  examples/compensation-net-only.scenario.json
1f900be894e13a3c4bec13fe244d9cc67b3d4d368a4c5dbc56647fa308dcf484  examples/compensation-transient.scenario.json
19a0675e8aef4e261b2eebba578b5f182c5601d5f443122f8f62656f9574042e  examples/duplicate-charge.scenario.json
5d570bbbcfe33bfcc5badbb0edb53bef281af90bc9d368449c5448081960caec  examples/duplicate-charge.trace.json
2bab44db3f20762c8a3660b5294ac43ba2a3a9380780d66f3099a588bac28370  examples/golden-audits.json
fdef3b7c13b0a4ab2e269c0da25a1233f0263f4edc18b6fbfdb305f3f4a19790  examples/initial-violation.scenario.json
d2a16e41503412488a65ccc7e62b550fe6122a0df550e825b82f4e7cff6e13d1  examples/missing-effect.scenario.json
86839c831fd3b097299bfcda3b88b20f2c811942099317c999a47549a3cc6690  examples/no-crash-control.scenario.json
c6b29d5d12968e8958cf0e274b92309e57268be8b61225976c3a315640b291e7  examples/parallel-ready.scenario.json
ac77ebd8899add8f697ca8cf61f99872b1b44f1d3cf3ca727d03c999f1ec3d9c  examples/shared-transaction.scenario.json
f3401945055cc03df8fdc5081062e2c5b5c50d1298980ed55f952068105bd60b  examples/stable-key.scenario.json
85e28893fa65c18db8f2bf6a8bdecb5436477dc472a013d5402d63b8933d2e39  examples/two-crashes.scenario.json
e960df882f216591f243136dc8b633909abfb7eb42624822f8c20220086633ff  reference/generate_goldens.py
c023eeb4bc93d5606a2b7d45b6ec8355a364715c16de92ea9286c4c4ec544a33  reference/verify_immutable.py
````
