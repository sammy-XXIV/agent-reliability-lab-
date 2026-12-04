# A practical GitHub workflow

## Four terms

A **commit** is a saved set of changes with an explanation. A **branch** lets you work on changes before putting them into the main version. An **issue** describes a real problem or a specific planned improvement. A **pull request (PR)** asks to merge a branch and provides a place to review its changes and checks.

For example: reproduce a retry bug, write a failing test, fix it on a branch, run the tests, and open a PR explaining what changed. That is useful activity even if it takes only one commit.

## Your first local session on a PC

Open WSL. Check the tools before installing anything:

```sh
git --version
gh --version
python3 --version
```

If a tool is missing, install it using instructions for your WSL distribution. Python must be 3.11+. Authenticate GitHub CLI through its interactive browser/device login; never paste a token into chat:

```sh
gh auth login
gh auth status
```

Clone the public project:

```sh
gh repo clone sammy-XXIV/agent-reliability-lab-
cd agent-reliability-lab-
git remote -v
git branch --show-current
```

Set your own identity **inside this repository**, so it does not change other projects. Replace the two example values with your GitHub username and your own GitHub-provided noreply address:

```sh
git config user.name "YOUR_GITHUB_USERNAME"
git config user.email "YOUR_GITHUB_NOREPLY_EMAIL"
```

Get your account's noreply address from [GitHub email settings](https://github.com/settings/emails) and do not use another contributor’s identity.

Then run the experiment:

```sh
python3 -m agent_lab
python3 -m unittest discover -s tests -v
```

Read the `ambiguous_write` case in `agent_lab/experiment.py`. Explain to yourself why a second call creates a duplicate before editing the policy. This is a better first milestone than making a cosmetic commit.

## Make a meaningful change

Once you have a real correction or improvement:

```sh
git switch -c fix/describe-the-real-problem
```

Edit the relevant files and run the checks in [CONTRIBUTING.md](../CONTRIBUTING.md). Inspect what will be committed:

```sh
git diff
git status --short
```

Stage only the relevant files, then commit. For example, **only if you actually changed the walkthrough**:

```sh
git add docs/experiment-01-retries.md
git commit -m "docs: clarify the uncertain-write example"
git push -u origin HEAD
```

Use `gh pr create --web` to open the PR editor. Describe the real problem and tests; wait for checks and review the diff before merging. Keep related changes together. Do not backdate commits, add filler issues, or make PRs only to accumulate activity.

## What appears publicly

This repository is public. Its files and history can be read without repository membership; check the URL in a signed-out or private browser window. Never put API keys, recovery codes, private application answers, or personal documents in commits.

GitHub contribution attribution depends on the commit email and branch, among other rules. Eligible commits generally need to reach the default branch or `gh-pages`; appearing on the profile can take up to 24 hours. See [GitHub's official contribution troubleshooting guide](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions).

Work on this repository is **your own-project work**. A PR here remains an own-repository PR. It is different from a merged change to somebody else's project.

An existing external example is Sammy's [merged Hermes Agent catalog PR](https://github.com/NousResearch/hermes-agent/pull/153183): it registered a separately maintained plugin in the upstream catalog. It did not modify Hermes core. Do not turn that into a claim of general core maintainership.

## Future external contributions

A sensible starting point is a project you actually use, such as Hermes Agent. Read its current contribution instructions and existing issues before proposing anything. Reproduce a specific issue, check whether somebody is already fixing it, and offer a small test or documentation correction only if it helps. Maintainers decide whether to accept it.

Do not submit generic AI-generated fixes, duplicate issues, or request merges to support a subscription application. A useful reproduction and respectful review response matter more than a count.
