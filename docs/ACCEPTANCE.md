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
