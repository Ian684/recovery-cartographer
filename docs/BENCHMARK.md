# Search benchmark

Measurements are generated from the production audit implementation on the local development environment. The workload inputs are deterministic synthetic DAGs; counts are model observations and elapsed times are wall-clock measurements, not performance guarantees. No timing threshold is asserted.

| Workload | Steps | Protocol mix | Crash bound | States | Edges | Elapsed seconds |
|---|---:|---|---:|---:|---:|---:|
| small | 3 | retry, dedup, atomic | 1 | 73 | 88 | 0.000628 |
| medium | 5 | retry, dedup, atomic, checkpoint-first, compensate | 2 | 449 | 597 | 0.004201 |

Environment: Python 3.12.3 on Linux `6.12.115-adc.6-x86_64-with-glibc2.39`. Each reported time is the median of five complete audit runs measured with `time.perf_counter()`. The workloads use independent roots `a`/`b`, join dependencies through `c` or `e`, and a terminal net-count invariant on the final step. Both searches completed. State explosion, interpreter scheduling, and host load can affect timing. No timing result implies probability, liveness under unbounded retries, or production performance.
