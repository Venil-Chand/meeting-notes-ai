# Meeting Notes AI

Paste a meeting transcript, upload a UTF-8 text file or try a fictional sample, and get:

- a concise summary,
- the decisions that were actually confirmed,
- action items with task, owner, deadline and the supporting quote from the transcript,
- the questions still open at the end of the meeting.

You can edit everything, add or delete action items, and download the notes as Markdown and the action items as CSV. It runs on your own computer with [Streamlit](https://streamlit.io), [Pydantic](https://docs.pydantic.dev) and a model you have installed in [Ollama](https://ollama.com). Transcripts never leave your machine.

> **Status:** the app is built day by day from 20 January to 14 February 2027 by the automated workflow described below. Until then this repository holds only the plan and the automation. Setup and usage guides arrive with the 13 February work in `docs/`.

## How the automated development works

| Part | Where |
|---|---|
| Dated backlog: one file per date, at least seven tasks plus reserves, each with an ID, a deliverable and an acceptance check | [`backlog/`](backlog/) |
| Workflow that does the work | [`.github/workflows/develop.yml`](.github/workflows/develop.yml) |
| Task runner (talks to the model, runs the checks, commits) | [`automation/agent.py`](automation/agent.py) |
| Date window, counting, validation and reports | [`automation/ops.py`](automation/ops.py) |
| Rehearsal batch, run before the schedule was switched on | [`rehearsal/batch.toml`](rehearsal/batch.toml) |

**Who writes the code.** An open-weight coding model, `qwen2.5-coder:7b` (Apache-2.0), runs through Ollama on the CPU of a standard GitHub-hosted Ubuntu runner. Ollama listens on `127.0.0.1` only and its cloud features are switched off. No paid API is used, and the owner's computer is not involved.

**When.** On each date from 20 January to 14 February 2027 at 14:17 Auckland time, with recovery runs at 18:17 and 21:17 (01:17, 05:17 and 08:17 UTC). Outside those dates the workflow stops before it downloads anything or changes the repository.

**How each task becomes a commit.**

1. The task's acceptance check must **fail** before any change. If it already passes, there is nothing meaningful to do and the task is skipped.
2. The model receives only the task and the files the task names, and writes the code and a test.
3. The acceptance check must now pass, the new test must **fail on the old code** and pass on the new code, and the full test suite must pass. Otherwise the model gets the error output and tries again, up to three times.
4. Only then is one commit made. Its message names the task ID, explains why the change matters and records the test result.

A task that stays blocked is recorded with its reason, and a reserve task takes its place.

**Two jobs, separate permissions.** The *develop* job runs the model and every test with a read-only token and no repository credentials. The *publish* job holds write access. It never runs project code. It checks the new commits with git alone (allowed paths, identity, one task ID each, no merge commits), pushes the day's branch `auto/YYYY-MM-DD`, and fast-forwards `main` once seven tasks are done and the full suite passes in a clean checkout. Each commit keeps its own history: there are no merge commits.

**Attribution.** Commits are authored by the repository owner, `Venil-Chand`, and committed by `github-actions[bot]`. Each one carries `Task-ID`, `Model` and `Automated-by` trailers, the last linking to the workflow run that made it.

**Reports.** Every run's summary page lists the tasks attempted, the commit links, the test results, the blockers and the verified count for that date. After 14 February a final report lists one row per date.

## Privacy

The app keeps transcripts in the running session only. It does not log them or send them anywhere except your local Ollama server. This repository and its tests use fictional meetings only. If you keep real transcripts near the code, put them in `private/`, which Git ignores.
