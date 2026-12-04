# Agent Reliability Lab

Small, reproducible experiments for developers learning why tool-using AI agents fail.

The first experiment asks: **when does retrying a failed tool help, waste calls, or duplicate a write?** It runs offline using Python's standard library. You can inspect every attempt and reproduce the evidence without an API key or paid subscription.

**Status:** one working synthetic experiment. No live model evaluations or production reliability claims.

## Run it

Requires Python **3.11 or newer** and Git. In WSL or another terminal:

```sh
git clone https://github.com/sammy-XXIV/agent-reliability-lab-.git
cd agent-reliability-lab-
python3 --version
python3 -m agent_lab --output results/retry-policies.json
python3 -m unittest discover -s tests -v
```

No `pip install` is needed. If `python3` is unavailable but `python` is version 3.11+, use `python` instead. Native Windows users can use `py -3` with Python 3.11+.

## What the experiment measures

Each of ten **scripted scenarios** runs once under three policies:

- `single_attempt`: call once.
- `retry_all`: retry every failure, with at most three total calls.
- `selective_retry`: retry temporary errors only when the operation is declared safe to repeat, with the same limit.

The cases include temporary failures, an outage, invalid inputs, permission errors, a simulated timeout, malformed and incorrect results, and an ambiguous write. In that last case, the service records the write but the caller receives a timeout. Blindly retrying records it again.

The committed [JSON evidence](results/retry-policies.json) produces:

| Policy | Correct results | Correct with no duplicate write | Tool calls | Duplicate writes |
| --- | ---: | ---: | ---: | ---: |
| Single attempt | 1 / 10 | 1 / 10 | 10 | 0 |
| Retry every failure | 5 / 10 | 4 / 10 | 25 | 1 |
| Selective retries | 4 / 10 | 4 / 10 | 16 | 0 |

In these fixtures, selective retries obtain the same number of correct results without duplicate writes as blind retries, using fewer calls. They deliberately leave the uncertain write unresolved. A result labelled `safe_success` means **correct output with no duplicate simulated side effect**; it is not a general safety guarantee.

These counts are not estimates of real-world agent success. The scripts encode the failures and recoveries. There are no model calls, real network timeouts, measured latency, token usage, API costs, or statistical samples. Repeat safety and the correct answer are supplied by the experiment author. The evaluator sees side effects that a real caller may not see.

Read the [experiment walkthrough](docs/experiment-01-retries.md) for methodology, traces, and limitations.

## Why this project exists

Retries are easy to add and harder to evaluate. A successful-looking tool response can conceal a duplicated action, and a timeout does not reveal whether a write happened. This lab makes those distinctions inspectable with small examples rather than treating a demo as proof of reliability.

The intended audience is developers learning agent tools, failure handling, and evaluation. The aim is practical learning and reusable failure cases. No user, download, or adoption claims are made.

## Project map

```text
agent_lab/experiment.py         Scenario fixtures, policies, traces and evaluation
agent_lab/__main__.py           Command-line runner and JSON export
tests/                         Behaviour and command-line tests
results/retry-policies.json     Reproducible evidence from the current fixtures
docs/experiment-01-retries.md   Walkthrough, methodology and limits
docs/github-workflow.md        Beginner guide to real GitHub contributions
CONTRIBUTING.md                How to propose and verify a useful change
.github/workflows/checks.yml    Tests and evidence checks on GitHub
```

## Development principles

Reproduce failures. Separate observations from assumptions. Check actual outcomes as well as returned responses. Document limits. Prefer one understandable experiment over a large framework.

**Possible next experiments — not implemented:** service-side idempotency keys, reconciliation after uncertain writes, invalid tool inputs and repair, real subprocess deadlines, and opt-in live model tool-selection evaluations with separate budgets and evidence.

## Related work and provenance

Sammy also maintains [Hermes Crash Recovery](https://github.com/sammy-XXIV/hermes-crash-recovery), a separate agent plugin. Its [catalog contribution](https://github.com/NousResearch/hermes-agent/pull/153183) was merged into Hermes Agent. This lab is a standalone educational simulation; it does not import, integrate, or test that plugin or implement crash recovery.

The initial lab implementation, tests, and documentation were produced with AI coding assistance at Sammy's direction. Automated checks verify the behaviours described here; they do not establish that every design choice is correct. Independent review, reproduction, and corrections are welcome. Human review and personal understanding should be established before making personal claims about this work.

## Contribute and license

See [CONTRIBUTING.md](CONTRIBUTING.md). Start with a concrete failure you can reproduce or a confusing part of the walkthrough.

[MIT License](LICENSE). Maintained by [Sammy](https://github.com/sammy-XXIV).
