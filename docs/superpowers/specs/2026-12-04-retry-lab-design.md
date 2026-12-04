# First experiment: when should an agent retry a tool?

## Purpose
Help developers learning to build tool-using agents reproduce failures and inspect the trade-offs of retry policies. Sammy's interests in agent infrastructure and practical testing motivate this lab. This is an educational harness, not a production agent framework or a model benchmark.

## Smallest useful version
Use Python 3.11+ and only its standard library. Compare a single attempt, retrying every failure up to three total attempts, and retrying only transient failures on operations declared safe to repeat. Every policy receives a fresh copy of the same ten scripted scenarios.

Scenarios cover a healthy read, one/two temporary failures, persistent outage, invalid input, permission denial, a simulated timeout, a write whose acknowledgement is lost, malformed output, and a plausible but incorrect result. A hidden side-effect ledger reveals why a retry can appear successful while duplicating a write. Correctness is checked against a fixed expected result, not just whether a tool returned.

## Architecture
`agent_lab/experiment.py` owns immutable scenario definitions, the simulated tool, bounded execution, traces, and report generation. `agent_lab/__main__.py` provides the CLI. `tests/` verifies retry limits, error classification, output correctness, side effects, deterministic reports, and the real CLI. Reports contain scenario definitions and per-attempt observations, with a schema version and no changing timestamps.

## Limits and claims
Timeouts and failures are scripted; there are no network calls, real timeouts, LLM calls, credentials, measured latency, API cost, or real-world reliability estimates. No repetitions imply a statistical sample: each case runs once per policy. Synthetic success counts describe this fixture set only. The safe policy intentionally leaves an ambiguous write unresolved. It does not implement reconciliation or idempotency keys.

## Acceptance
The documented commands work without paid tools or third-party dependencies. Tests catch excessive retries, persistent-error retries in the selective policy, undetected duplicate effects, invalid outputs counted as successes, and nondeterministic reports. Commit a reproducible JSON report and document exact measured results. CI reruns tests and checks report drift. Provide a beginner guide, contribution instructions, and an application draft that distinguishes implemented work from plans and own-repository activity from external contributions.
