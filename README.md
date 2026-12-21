# Meeting Notes AI

Turn a meeting transcript into a short summary, the decisions that were actually made, action items with owner, deadline and supporting quote, and the questions left open. The language model runs on your own computer through [Ollama](https://ollama.com), so transcripts stay local.

> **Status: in development.** At the time of writing, `main` holds the specification, the development pipeline and its tests. The application is being added one tested feature at a time; until `app.py` and the `meeting_notes` package are on `main`, the features below describe planned behaviour. See [Development status](#development-status).

## Overview

Meeting notes go wrong in predictable ways: a suggestion is recorded as a decision, a task loses its owner, "next Friday" turns into the wrong date. Meeting Notes AI asks a local model for structured notes, validates them with Pydantic and then checks every item against the transcript itself:

- every decision, action item and open question carries a quote copied from the transcript, and quotes that cannot be found are flagged;
- an owner the meeting did not name is recorded as **Unassigned**, a missing deadline as **Not specified**, and relative deadlines such as "Friday" are kept as said;
- proposals that were not agreed stay out of *Decisions* and are listed as open questions.

For example, this fictional sample (included with the app):

```text
Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."
```

gives one action item, *Check the pricing page*, owned by **Priya**, due **Friday**, with the quote "I'll check the pricing page by Friday."; no decisions; and the redesign as an open question.

## Features

Planned for version 1.0. Each feature is defined by an executable acceptance check in [`backlog/`](backlog/).

- **Input:** paste text, upload a UTF-8 `.txt` file (Windows line endings and byte-order marks handled), or try one of the fictional sample meetings.
- **Extraction:** summary, confirmed decisions, action items (task, owner, deadline, quote) and open questions, from any model installed in Ollama. Gemma 4 is chosen by default when it is installed.
- **Evidence checks:** quotes are verified against the transcript; the summary is checked for numbers or names the meeting never mentioned and for statements more certain than the meeting was.
- **Clean-up rules:** commitments the model missed, owner and deadline normalisation, later corrections, reassignments and withdrawn tasks, merged duplicates, and small talk kept out of open questions.
- **Long meetings:** transcripts are split at speaker turns, processed in chunks and merged.
- **Editing:** change the summary, decisions and open questions; add, edit and delete action items.
- **Export:** Markdown notes and CSV action items. The CSV opens correctly in Excel, and its cells cannot run as spreadsheet formulas.
- **Reliability:** plain-language errors with a next step (Ollama not running, model not installed, timeout, unreadable answer), JSON repair with one retry, and a *Try again* button.
- **Safety:** the transcript is treated as data; instructions planted in it are flagged and the items they produce are removed.
- **Evaluation:** fictional test cases and a scoring script to compare models.

## Technology stack

| Area | Choice |
|---|---|
| Language | Python 3.12 |
| Interface | Streamlit 1.68 |
| Data validation | Pydantic 2 |
| Model runtime | Ollama, through its local HTTP API |
| HTTP client | requests |
| Tests | pytest and Streamlit `AppTest` |
| Automation | GitHub Actions |

Direct dependencies are pinned in [`requirements.txt`](requirements.txt), and every transitive package in [`constraints.txt`](constraints.txt).

## Architecture

```text
transcript (paste, upload or sample)
  -> inputs      decode, validate, split into speaker turns
  -> prompts     rules plus the transcript as delimited data (in chunks when long)
  -> client      one JSON request to the local Ollama model
  -> parsing     extract and validate MeetingNotes (Pydantic)
  -> clean-up    decisions, commitments, owners, deadlines, evidence, open questions,
                 changes of plan, planted instructions
  -> interface   results with quotes and warnings, editing
  -> export      Markdown and CSV
```

| Module (`meeting_notes/`) | Responsibility |
|---|---|
| `inputs.py`, `speakers.py`, `samples.py` | Reading and validating transcripts, speaker turns, fictional samples |
| `models.py`, `parsing.py` | `MeetingNotes`, `ActionItem`, `Decision` and `OpenQuestion`; turning model answers into validated objects |
| `ollama_client.py`, `model_choice.py`, `fake_client.py`, `clients.py` | Local Ollama access, default model choice, a deterministic fake for tests and demos |
| `prompts.py`, `pipeline.py`, `chunking.py` | Prompt rules, the generation pipeline, long transcripts |
| `decisions.py`, `commitments.py`, `owners.py`, `deadlines.py`, `quotes.py`, `questions.py`, `reconcile.py`, `summary_checks.py`, `injection.py` | Rule-based checks applied after every generation |
| `ui_*.py`, `editing.py` | Streamlit input, sidebar, results and editing |
| `export_md.py`, `export_csv.py` | Downloads |

Evaluation cases and scoring live in `evaluation/`; guides will live in `docs/`.

## Installation

You need Python 3.12, [Ollama](https://ollama.com/download) and room for a model download of several gigabytes. These steps apply once `app.py` is on `main`.

macOS or Linux:

```bash
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
cd meeting-notes-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c constraints.txt
ollama pull gemma4:e4b
```

Windows (PowerShell):

```powershell
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
cd meeting-notes-ai
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints.txt
ollama pull gemma4:e4b
```

Any other model installed in Ollama can be chosen in the app. Larger models give better results but are slower on a CPU.

## Usage

```bash
streamlit run app.py
```

1. Choose **Paste**, **Upload a file** or **Try a sample**, and confirm the transcript.
2. Pick a model in the sidebar and press **Generate notes**.
3. Review the results and any warnings, correct what needs correcting, then download the notes as Markdown or the action items as CSV.

To try the interface without a model, set `MEETING_NOTES_FAKE_MODEL=1` before starting it; a deterministic fake model then answers instead.

From Python (planned 1.0 interface):

```python
from meeting_notes import OllamaClient, action_items_to_csv, generate_notes, notes_to_markdown

transcript = open("meeting.txt", encoding="utf-8").read()
notes = generate_notes(transcript, OllamaClient(), "gemma4:e4b")
print(notes_to_markdown(notes))
print(action_items_to_csv(notes.action_items))
```

## Privacy and security

- Transcripts are processed on your computer. The app only talks to an Ollama server on the same computer (`localhost`, `127.x.x.x` or `::1`); a remote server has to be allowed explicitly with `MEETING_NOTES_ALLOW_REMOTE=1`.
- Transcript text stays in the running app session and is not written to logs. One click clears the transcript and the results.
- [`.streamlit/config.toml`](.streamlit/config.toml) serves the app on `127.0.0.1` only, so other devices on your network cannot open it, and turns off Streamlit's usage statistics.
- The transcript is passed to the model as delimited data. Instructions planted in it are flagged, and the items they produce are removed.
- CSV exports neutralise cells that a spreadsheet would run as formulas.
- The repository and its tests use fictional meetings only. Keep real transcripts out of the project; the `private/` folder is ignored by Git for that purpose.

## Testing

```bash
python -m pytest                                      # unit and interface tests: deterministic, no network, no model
OLLAMA_MODEL=gemma4:e4b python -m pytest -m ollama    # integration tests against a real local model
python -m pytest automation/test_automation.py        # tests for the development pipeline
```

Interface tests use Streamlit's `AppTest` with the fake model. Every feature commit must make its acceptance check pass, add a test that fails without the change, and keep the full suite passing.

## Development status

The application is in development and is built feature by feature from the ordered task list in [`backlog/`](backlog/) ([index](backlog/README.md)). Each task names the files it may change, its expected behaviour and an executable acceptance check.

Development is automated with GitHub Actions ([`develop.yml`](.github/workflows/develop.yml), [`round.yml`](.github/workflows/round.yml)):

1. A task's acceptance check must fail before any change.
2. A language model running inside the job through Ollama (listening on `127.0.0.1` only, cloud features off) writes the code and a test.
3. The change is kept only if the acceptance check passes, the new test fails on the old code and passes on the new code, and the full suite passes. Otherwise the model gets the error and tries again; a task that stays blocked is recorded and retried later.
4. A separate job with write access, which runs no project code, validates the commit with git alone (allowed paths, identity, one task ID, no merge commits) and pushes it. `main` is fast-forwarded only after the full suite and the real-model integration tests pass in a clean checkout.

Progress is saved after every task, so an interrupted run resumes from the last pushed commit without repeating work.

**Commit attribution.** Feature commits are authored by the repository owner, `Venil-Chand`, and committed by `github-actions[bot]`. Each carries `Task-ID`, `Model` and `Automated-by` trailers; the last links to the workflow run that produced the commit.

## Contributing

Issues are welcome: bug reports, unclear behaviour and ideas. Please use fictional transcripts only and never paste real meeting content.

While the automated development is running, `main` only accepts fast-forward updates from the pipeline, so pull requests are paused until version 1.0. To propose a change before then, open an issue that describes the behaviour and how to check it.

## AI-assisted development

The application code is written by an open-weight language model (`qwen3.5:9b`, Apache-2.0) running through Ollama on GitHub-hosted runners, one backlog task at a time. Each change must pass its acceptance check and the full test suite before it is committed, and each commit records the model and the workflow run. The task specifications, acceptance checks and automation were prepared with the help of AI coding assistants.

## Licence

No licence has been chosen yet.
