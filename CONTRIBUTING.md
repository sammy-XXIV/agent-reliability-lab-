# Contributing

Useful contributions make a failure easier to reproduce, a result easier to verify, or an explanation easier to understand. Small, complete changes are welcome.

## Before coding

Read the [first experiment](docs/experiment-01-retries.md) and existing issues. For a new experiment, open an issue describing the failure, who encounters it, a minimal reproduction, and how you would verify the outcome. Please do not open placeholder PRs or split one change into many commits for activity.

## Local checks

Use Python 3.11+; no third-party packages are required.

```sh
python3 -m unittest discover -s tests -v
python3 -m agent_lab --output results/retry-policies.json
git diff --check
git diff -- results/retry-policies.json
```

If the report changes intentionally, explain why and update the documented results. A policy test should check an independently derived outcome: for example, a temporary failure twice then success should take three calls. Do not calculate the expected answer using the same code being tested.

## Pull requests

Create a branch, make one focused change, run the checks, and open a PR explaining the problem, observed behaviour, and verification. Disclose AI assistance and personally review any generated change before submitting it. Do not claim model evaluations, users, cost savings, or reliability improvements without supporting evidence.

For a documentation correction, explain what was confusing and verify any commands you changed. For a bug report, include the command, Python version, expected result, and actual result. Remove credentials and private data from logs.

See [the GitHub workflow guide](docs/github-workflow.md) if branches and PRs are unfamiliar.
