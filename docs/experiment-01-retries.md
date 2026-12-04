# Experiment 01: retry policies and uncertain writes

## The question

Does retrying a failed tool produce a correct result, and what happens to side effects?

An agent tool is a function that performs a task for an agent: reading a file, looking up data, or writing to a service. This experiment isolates the retry decision. It does not ask a model to select a tool or generate arguments.

## Reproduce the evidence

From the repository root:

```sh
python3 -m agent_lab --output results/retry-policies.json
python3 -m unittest discover -s tests -v
```

The JSON contains every scenario definition, policy, run and attempt. There are no changing timestamps or random values. Running the same code again should produce the same bytes. CI checks that regenerating the report leaves the committed file unchanged.

## Experimental design

We fix ten scenarios before comparing three policies. Every run creates a fresh scripted tool. Each scenario supplies a sequence of outcomes; after its last step, that outcome repeats. An outage therefore stays down instead of accidentally becoming a success when its script ends.

| Scenario | Script | Main question |
| --- | --- | --- |
| `healthy_read` | Success | Does the policy stop immediately? |
| `transient_once` | Temporary error, success | Can one retry recover? |
| `transient_twice` | Two temporary errors, success | Does recovery fit inside the budget? |
| `persistent_outage` | Repeated temporary error | Is the number of calls bounded? |
| `invalid_input` | Repeated invalid-input error | Does the policy repeat a permanent failure? |
| `permission_denied` | Repeated permission error | Can retries fix missing permission? |
| `timeout_once` | Simulated timeout, success | Does a safe read recover? |
| `ambiguous_write` | Write and timeout, then write and success | Can retry duplicate a completed action? |
| `malformed_output` | Integer represented as a string | Does output validation reject it? |
| `incorrect_result` | Integer with an incorrect value | Does the evaluator check correctness? |

The correct result is the integer `42`. A string `"42"` is invalid output; integer `7` has the right shape but is incorrect. This intentionally simple oracle makes correctness independently understandable. It does not solve open-ended answer evaluation. Oracle-detected failures are supplied to the policy as permanent errors; real applications may lack such an oracle.

`single_attempt` uses one call. `retry_all` allows three calls after any failure. `selective_retry` allows three calls but repeats only `transient` and `timeout` failures on operations whose fixture declares `safe_to_repeat=True`. The budget includes the first call: three attempts means at most two retries.

## Reading the ambiguous-write trace

Imagine a fictional service that stores a booking. Its first call stores one booking, then loses its acknowledgement. No real booking is made in this lab: a counter represents the external service state.

With `retry_all`, the trace is:

```text
Attempt 1: timeout; observed side effects = 1
Attempt 2: success; observed side effects = 2
```

The final response is correct, but the simulated booking happened twice. The evaluator records `success=true`, `safe_success=false`, and `duplicate_side_effects=1`.

With `selective_retry`:

```text
Attempt 1: timeout; observed side effects = 1
Stop: operation is not declared safe to repeat.
```

The report records `success=false`, `review_required=true`, and no duplicate. This is unresolved work, not a recovered operation. `review_required` is a report flag; no operator workflow is implemented here.

The policy sees the error and the repeat-safety declaration. The evaluator sees the hidden side-effect counter too. A real caller generally needs separate evidence to find out whether a timed-out write completed.

## Observations

For this exact fixture set, single attempt produced 1 correct result in 10 calls; blind retries produced 5 correct results in 25 calls with one duplicate; selective retries produced 4 correct results in 16 calls with no duplicate. Both retry policies produced 4 results that were correct without a duplicate.

This is a demonstration of a trade-off, not proof that one policy is universally best. Blind retries return a success on the ambiguous write because they repeat it; that extra success is precisely the unsafe one. A different distribution of failures could change all aggregate counts.

## Limitations and next questions

- There is no LLM or autonomous planning loop. The fixture author supplies failure categories and repeat safety.
- Timeouts are injected error labels. The code does not wait, enforce deadlines, or cancel in-flight work.
- There is no delay, exponential backoff, jitter, rate-limit handling, or end-to-end time budget.
- There are no real writes, idempotency keys, process crashes, durable journals, or reconciliation implementation.
- One run per deterministic fixture is sufficient for reproducing this demonstration. Repeating it does not create independent evidence or confidence intervals.
- Attempt count is observable here. It is not a measured monetary cost or latency.
- `safe_success` checks only correct output and absence of duplicate effects in this toy setting.

A useful follow-up would give the fictional service an idempotency key and test both unchanged and changed keys after acknowledgement loss. It must retain the blind-retry baseline and check the actual stored state. That experiment is planned, not implemented.

## Inspect or extend it

Read `SCENARIOS` and `POLICIES` in [the experiment module](../agent_lab/experiment.py). Add a test with a hand-derived expected outcome before changing a fixture or policy. Regenerate the JSON after an intentional behaviour change, update this explanation if the results change, and describe the reason in your PR. See [contribution instructions](../CONTRIBUTING.md).
