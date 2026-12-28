# Development guide

This guide is for maintainers. It explains how Meeting Notes AI is developed, tested and released. For using the app, see the [README](../README.md).

## Contents

- [Approach](#approach)
- [Repository layout](#repository-layout)
- [Backlog](#backlog)
- [Automated development workflow](#automated-development-workflow)
- [Release and README update](#release-and-readme-update)
- [How a task becomes a commit](#how-a-task-becomes-a-commit)
- [Recovery and merging](#recovery-and-merging)
- [Model and runners](#model-and-runners)
- [Commit attribution](#commit-attribution)
- [Pipeline security](#pipeline-security)
- [Working locally](#working-locally)
- [Rehearsals](#rehearsals)
- [AI-assisted development](#ai-assisted-development)

## Approach

The application is built feature by feature from an ordered backlog. Every task has an executable acceptance check that must fail before the change and pass after it. A GitHub Actions workflow works through the backlog with an open-weight language model that runs inside the job through Ollama, and keeps a change only when the acceptance check, a new regression test and the full test suite all pass.

## Repository layout

| Path | Contents |
|---|---|
| `meeting_notes/`, `app.py` | The application (added by the backlog tasks) |
| `tests/` | Application tests; `pytest.ini` excludes the `ollama` marker by default |
| `evaluation/`, `docs/` | Evaluation cases and user guides (added by the backlog tasks) |
| `backlog/` | One TOML file of tasks per development date, plus a generated [index](../backlog/README.md) |
| `automation/agent.py` | Task runner: builds the prompt, calls the model, runs the checks, commits |
| `automation/ops.py` | Gate, counting, clean-checkout verification, commit validation, publishing, reports, backlog index |
| `automation/test_automation.py` | Tests for the runner and the operations helpers |
| `.github/workflows/develop.yml` | Development workflow: scheduled runs and manual rehearsals |
| `.github/workflows/round.yml` | One development round, called up to seven times per run |
| `.github/workflows/bench.yml` | Read-only model comparison on identical backlog tasks |
| `rehearsal/batch.toml` | Small task batch used for early rehearsals |
| `requirements.txt`, `constraints.txt` | Pinned direct and transitive dependencies |

## Backlog

Each task in `backlog/<date>.toml` has an ID, a title, an objective, the expected behaviour, implementation guidance, the files the model may write, optional read-only context files, explicit dependencies (`needs`), an estimated complexity (`S` or `M`), the test file to create and the acceptance check. Reserve tasks (`reserve = true`) replace blocked work.

After editing the backlog, regenerate the index and run the automation tests, which check the backlog's structure and that the index is in sync:

```bash
python automation/ops.py index
python -m pytest automation/test_automation.py
```

## Automated development workflow

[`develop.yml`](../.github/workflows/develop.yml) is offered to GitHub twice an hour, because GitHub starts only some scheduled runs and often late. A date guard limits the work to a fixed development window (`WINDOW` in [`automation/ops.py`](../automation/ops.py)). Outside the window the gate stops before anything is downloaded or changed. Manual runs (`workflow_dispatch`) are rehearsals; see [Rehearsals](#rehearsals).

Each run chains up to seven rounds ([`round.yml`](../.github/workflows/round.yml)), and each round makes at most one commit:

- The **develop** job runs the model and every test with a read-only token. It checks out the date's working branch `auto/<date>`, installs the pinned dependencies and Ollama, and runs one task.
- The **publish** job holds write access and never runs project code. It validates the new commit with git alone (allowed paths, author and committer identity, exactly one task ID, no merge commits) and pushes it to the working branch.

Tasks are chosen in this order: earlier tasks that the current date's main tasks need, those main tasks, other unfinished main tasks from earlier dates, the date's reserve tasks, then earlier reserve tasks. A task waits until the tasks it needs are done. A task that stays blocked is skipped for the rest of the run and retried by later runs with new seeds.

`TARGET` in `automation/ops.py` is the minimum number of task commits per date. Later runs of a date keep working through unfinished tasks after it is reached; the last date stops at it, so the release and final report happen once. If a date ends with tested commits that are not on `main` yet, because midnight passed during a run or a run failed, the next round merges them first and then continues with the new date. If the last date ends without a release, the first run of the next day publishes it and develops nothing. On the last two dates a Windows job checks a clean install, the tests and a real model on a Windows runner. On the last date the release steps below run.

## Release and README update

The README's product sections between `<!-- release:NAME -->` markers are rendered from [`automation/release.toml`](../automation/release.toml), which lists each feature, privacy safeguard, guide, module and roadmap stage with the backlog tasks that prove it. Edit the README outside the markers as usual. To change a marked section, edit `release.toml`, then run `python automation/ops.py readme`. The automation tests check that the README and `release.toml` agree and that every link resolves.

On the last date:

1. The **release-checks** job (read-only) re-runs the acceptance check of every backlog task on the release state, with a real local model for the checks that need one.
2. The **final-report** job (write access, runs no project code) renders the README from those results:
   - a feature is *Available* only when the checks of all its tasks pass, *Partly available* when its core tasks pass, and otherwise not included;
   - privacy safeguards, installation notes, usage examples, the roadmap and the contributing section follow the same rule;
   - placeholders such as the screenshots note are removed;
   - the release version and download links are added.
3. It checks every documentation link. A README with broken links is not published, and unreachable external links are reported.
4. It commits the README to `main` with the usual attribution, then tags the release on that commit, so the release download contains the updated README.
5. It checks that the release page and the source archive download.

Version 1.0.0 is released only when `meeting_notes/__init__.py` says so; otherwise the README describes a development snapshot and the report is published as a prerelease. In a rehearsal with `final=true`, the README update is committed to the rehearsal's own target branch through the same steps, and no tag or release is created.

## How a task becomes a commit

1. The acceptance check must fail before any change; a task whose check already passes gets no commit, and tasks that depend on it can go ahead.
2. The model receives the task, the files it may write, what the tasks it builds on provide, and a list of the existing code: signatures of the modules the task mentions, names of all others. It replies with complete files; of a long existing file it sends only the changed places, and the runner puts them into the file.
3. The runner corrects slips with only one right answer, such as a missing import or a function that has to stand outside another one. Then the acceptance check must pass, the new test must fail on the old code and pass on the new code, and the full suite must pass. A check or test also fails whenever the app page shows an error, and only tests marked `ollama` can reach a real model server.
4. On failure the model gets a short summary of the problem (the failing line, the app's own error and where it happened, and targeted hints) and tries again, up to four times; two times for checks that call a real model. Changed places that would break a file are set aside, and the model starts again from its last working version. When the same error comes back, another attempt rarely helps, so the runner moves on to the next task and a later run tries this one again.
5. A retry may update at most two older tests when the task deliberately changes behaviour they checked; the commit message names them.
6. The original acceptance checks of the finished tasks that share a changed file are rerun. A check that passed before the change and fails after it sends the change back, even when no test noticed the problem.
7. If the implementation passes its acceptance check but the model's own test keeps contradicting the specification, the acceptance check itself is kept as the regression test. It must still fail on the old code, and the commit message says so.
8. Only then is one commit made, recording the task, the reason for the change and the test results.

## Recovery and merging

- Every commit is pushed as soon as its round ends, so an interrupted run loses at most the task in progress.
- A new run resumes from the working branch and counts the task commits already there, so finished tasks are never repeated.
- In a run's last round, `main` is fast-forwarded to the working branch only if the full suite passes in a clean checkout and the real-model integration tests (`pytest -m ollama`) pass. There are no merge commits.

## Model and runners

- The development model is `qwen3.5:9b` (Apache-2.0), run through Ollama with thinking turned off. It was chosen by comparing candidate open models on identical backlog tasks with `bench.yml`.
- Ollama is pinned in the workflows, listens on `127.0.0.1` only, and runs with its cloud features turned off. No paid API is used.
- Development runs on standard GitHub-hosted `ubuntu-24.04` runners, which public repositories get with 4 CPUs and 16 GB of RAM at no charge. A private repository would get 2 CPUs and 8 GB of RAM and a limited monthly allowance, which is not enough for this model.
- The Windows check uses `windows-2025` and the app's default model, `gemma4:e4b`.

## Commit attribution

Feature commits are authored by the repository owner, `Venil-Chand`, and committed by `github-actions[bot]`. Each carries three trailers: `Task-ID`, `Model` (the model that wrote the change) and `Automated-by` (a link to the workflow run).

## Pipeline security

- The model sees only the task, the files it names and code signatures. Repository credentials are not available in the develop job (`persist-credentials: false`) and are not passed to the model or the tests.
- Only the publish job can write, and it runs no project code (`python3 -I` with the standard library and git).
- Commits may change only application paths (`meeting_notes/`, `tests/`, `docs/`, `evaluation/`, `app.py`); workflows, automation and the backlog cannot be changed by the model.
- Tests and samples use fictional meetings only.

## Working locally

```bash
python -m pytest                                    # application tests
python -m pytest automation/test_automation.py      # runner and operations tests
OLLAMA_MODEL=qwen3.5:9b python automation/agent.py --backlog backlog/<date>.toml \
    --date <date> --model qwen3.5:9b --max-tasks 1  # one task against a local model
```

The runner commits locally; never push those commits to `main`.

## Rehearsals

A manual run of `develop.yml` is a rehearsal. Its branch must start with `rehearsal/`, and its work is merged only into `<branch>-target`, never into `main`. Rehearsal reports appear in the run summary only, and no tag or release is created.

```bash
gh workflow run develop.yml -f backlog=backlog/<date>.toml -f branch=rehearsal/<name> -f max_tasks=7
```

Optional inputs run the Windows check (`windows=true`) and the final report (`final=true`).

## AI-assisted development

The application code is written by an open-weight language model (`qwen3.5:9b`) running through Ollama on GitHub-hosted runners, one backlog task at a time. Each change must pass its acceptance check and the full test suite before it is committed, and each commit records the model and the workflow run. The task specifications, acceptance checks and automation were prepared with the help of AI coding assistants.
