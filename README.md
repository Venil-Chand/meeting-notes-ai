# Meeting Notes AI

<!-- release:badges -->
![Status: development snapshot](https://img.shields.io/badge/status-development%20snapshot-orange)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit 1.68](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?logo=streamlit&logoColor=white)
![Pydantic v2](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![Ollama: local models](https://img.shields.io/badge/Ollama-local%20models-000000?logo=ollama&logoColor=white)
![Default model: Gemma 4](https://img.shields.io/badge/default%20model-Gemma%204-4285F4?logo=google&logoColor=white)
![Privacy: local-first](https://img.shields.io/badge/privacy-local--first-2E7D32)
<!-- /release:badges -->

A privacy-first AI meeting assistant that turns meeting transcripts into structured summaries, decisions, action items and follow-up questions, using language models that run on your own computer through [Ollama](https://ollama.com). Gemma 4 is the recommended default model.

<!-- release:status -->
> **Development snapshot, 14 February 2027.** Version 1.0.0 was not released because its release tasks did not all pass. 4 of 11 features are available and 1 partly available. A feature is marked available only when the acceptance checks of its tasks passed on the release commit. See the [Development Guide](docs/development.md).
<!-- /release:status -->

## Product overview

Meeting Notes AI is a desktop web app built with Streamlit. You bring in a transcript by pasting it, uploading a text file or choosing a fictional sample, and a local language model produces:

- a short **summary** of the meeting;
- the **decisions** that were actually confirmed;
- **action items**, each with a task, an owner, a deadline and the supporting quote from the transcript;
- the **open questions** still unresolved at the end of the meeting.

You review and edit the results, then download the notes as Markdown and the action items as CSV. The transcript and the results stay on your computer.

## Problem it solves

Meeting notes go wrong in predictable ways: a suggestion is recorded as a decision, a task loses its owner, "next Friday" becomes the wrong date, and a summary states things nobody said. Cloud note-takers also send sensitive conversations to third-party services.

Meeting Notes AI keeps the model local and ties every result to the words it rests on:

- each decision, action item and open question carries a quote copied from the transcript, and quotes that cannot be found are flagged;
- an owner the meeting did not name is recorded as **Unassigned**, a missing deadline as **Not specified**, and relative deadlines such as "Friday" are kept as said;
- proposals that were not agreed stay out of *Decisions* and are listed as open questions instead.

## Key features

<!-- release:features -->
| Feature | Description | Status |
|---|---|---|
| Transcript input | Paste text, upload a UTF-8 `.txt` file (Windows line endings and byte-order marks handled) or try a fictional sample | Available |
| Structured extraction | Summary, confirmed decisions, action items and open questions, validated with Pydantic | Available |
| Local models | Any model installed in Ollama; Gemma 4 is selected by default when installed | Available |
| Evidence checks | Quotes verified against the transcript; warnings for summary numbers or names the meeting never mentioned and for statements more certain than the meeting | Available |
| Clean-up rules | Missed commitments added; owners and deadlines normalised; corrections, reassignments and withdrawn tasks applied; duplicates merged; small talk left out of open questions | Partly available |
| Long meetings | Transcripts split at speaker turns, processed in chunks and merged | Not included in this snapshot |
| Editing | Edit the summary, decisions and open questions; add, edit and delete action items | Not included in this snapshot |
| Export | Markdown notes and CSV action items that open correctly in Excel | Not included in this snapshot |
| Clear errors | Plain-language messages with a next step when Ollama is not running, a model is missing, a request times out or an answer cannot be read, plus a *Try again* button | Not included in this snapshot |
| Privacy safeguards | See [Privacy and security](#privacy-and-security) | Not included in this snapshot |
| Evaluation | Fictional test cases and a scoring script for comparing models | Not included in this snapshot |

Not yet included in the partly available features:

- **Clean-up rules:** Keep the best details when merging duplicates; Take the deadline out of the task text; Move deadlines out of task text on every generation; Remove the owner's name from the task text; Clean task text on every generation; Ignore speaker labels copied into quotes; Move questions listed as decisions to open questions
<!-- /release:features -->

<!-- release:screenshots -->
<!-- /release:screenshots -->

## Technology stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| User interface | [Streamlit](https://streamlit.io) 1.68 |
| Data models and validation | [Pydantic](https://docs.pydantic.dev) 2 |
| Language model runtime | [Ollama](https://ollama.com), through its local HTTP API |
| Default model | [Gemma 4](https://ollama.com/library/gemma4) (`gemma4:e4b`) |
| HTTP client | [Requests](https://requests.readthedocs.io) |
| Testing | [pytest](https://docs.pytest.org) and Streamlit's `AppTest` |

Direct dependencies are pinned in [`requirements.txt`](requirements.txt), and all transitive packages in [`constraints.txt`](constraints.txt).

## Application architecture

<!-- release:arch -->
The processing pipeline:
<!-- /release:arch -->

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

<!-- release:modules -->
Module layout of the `meeting_notes` package:

| Modules | Responsibility |
|---|---|
| `inputs`, `speakers`, `samples` | Reading and validating transcripts, speaker turns, fictional samples |
| `models`, `parsing` | `MeetingNotes`, `ActionItem`, `Decision` and `OpenQuestion`; turning model answers into validated objects |
| `ollama_client`, `model_choice`, `clients`, `fake_client` | Local Ollama access, default model choice, a deterministic fake model for demos and tests |
| `prompts`, `pipeline` | Prompt rules and the generation pipeline |
| `decisions`, `commitments`, `owners`, `deadlines`, `quotes`, `questions`, `reconcile`, `summary_checks` | Rule-based checks applied after every generation |
| `ui_input`, `ui_sidebar`, `ui_results` | Streamlit input, sidebar and results |
<!-- /release:modules -->

## System requirements

| Requirement | Details |
|---|---|
| Operating system | Windows 10 or 11, macOS, or Linux |
| Python | 3.12 |
| Ollama | 0.30.9 or later (required by Gemma 4) |
| Memory | 16 GB RAM recommended for `gemma4:e4b`; 8 GB is enough for the smaller `gemma4:e2b` |
| Disk | About 8 GB free: 6.6 GB for `gemma4:e4b` plus the Python environment |
| Processor | Runs on a CPU; a supported GPU makes generation faster |

## Installation

<!-- release:install -->
There is no 1.0.0 release yet; the steps below install the latest development snapshot from `main`.
<!-- /release:install -->

**macOS or Linux**

```bash
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
cd meeting-notes-ai
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -c constraints.txt
ollama pull gemma4:e4b
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
cd meeting-notes-ai
py -3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -c constraints.txt
ollama pull gemma4:e4b
```

Any other model installed in Ollama can be chosen in the app. Larger models usually give better results but run more slowly on a CPU.

## Usage instructions

Start the app:

```bash
streamlit run app.py
```

<!-- release:steps -->
1. Choose **Paste**, **Upload a file** or **Try a sample**, and confirm the transcript.
2. Pick a model in the sidebar and select **Generate notes**.
3. Review the results and any warnings.
<!-- /release:steps -->

<!-- release:usage -->
To explore the interface without a model, set the environment variable `MEETING_NOTES_FAKE_MODEL=1` before starting the app; a deterministic fake model then answers instead.
<!-- /release:usage -->

## Example meeting transcript and generated output

A fictional sample included with the app:

```text
Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."
```

Expected Markdown export:

```markdown
# Meeting notes

## Summary

Alex suggested redesigning the website and Priya will check the pricing page by Friday. The redesign is still to be decided.

## Decisions

_None recorded._

## Action items

- **Check the pricing page** — Owner: Priya; Deadline: Friday
  > I'll check the pricing page by Friday.

## Open questions

- Should the website be redesigned?
  > Let's decide about the redesign after that.
```

Expected CSV export of the action items:

```csv
Task,Owner,Deadline,Quote
Check the pricing page,Priya,Friday,I'll check the pricing page by Friday.
```

<!-- release:example-note -->
The single action item owned by Priya and due Friday, the empty *Decisions* section and the open redesign question are the results the project's acceptance tests require. The summary wording varies between models. When the transcript is available, the CSV can also include a *Quote found* column. Markdown and CSV export are not included in this snapshot, so these files show the planned format.
<!-- /release:example-note -->

## Privacy and security

<!-- release:privacy -->
**In place in this snapshot**

- [`.streamlit/config.toml`](.streamlit/config.toml) serves the app on `127.0.0.1` only, so other devices on your network cannot open it, and turns off Streamlit's usage statistics.
- The repository and its tests use fictional meetings only. The `private/` folder is ignored by Git, so real transcripts kept there are never committed.

**Not yet implemented**

- The app talks only to an Ollama server on the same computer (`localhost`, `127.x.x.x` or `::1`); a remote server has to be allowed explicitly with `MEETING_NOTES_ALLOW_REMOTE=1`.
- Transcript text stays in the running app session and is never written to logs; one action clears the transcript and the results.
- The transcript is passed to the model as delimited data. Instructions planted in it are flagged, and the items they produce are removed.
- CSV exports neutralise cells that a spreadsheet would otherwise run as formulas.
<!-- /release:privacy -->

## Testing instructions

```bash
python -m pytest
```

The default suite is deterministic: it needs no network and no model, and interface tests use Streamlit's `AppTest` with the fake model.

Integration tests that call a real local model are marked `ollama` and run on request:

```bash
OLLAMA_MODEL=gemma4:e4b python -m pytest -m ollama
```

On Windows PowerShell, set the variable first with `$env:OLLAMA_MODEL = "gemma4:e4b"`.

## Product roadmap

<!-- release:roadmap -->
Status of each stage in this snapshot:

| Stage | Scope | Status |
|---|---|---|
| Foundation | Fictional samples, transcript input and validation, data models, parsing of model answers | Done |
| Local model integration | Ollama client, model selection with Gemma 4 as default, first end-to-end generation | Done |
| Result quality | Faithful summaries, confirmed decisions, commitments, owners, deadlines, evidence checks, open questions, changes of plan | Partly done (64 of 65 tasks) |
| Editing and export | Editing every section, Markdown and CSV downloads | Not started |
| Robustness and privacy | Long meetings, clear error handling, local-only operation, protection against planted instructions | Not started |
| Evaluation | Fictional evaluation cases and model comparison | Not started |
| Usability and release | Guidance in the interface, end-to-end tests, installation and user guides, Windows verification, version 1.0 | Not started |

Plans after 1.0 will be decided from user feedback.
<!-- /release:roadmap -->

## Contributing guidelines

- **Issues are welcome:** bug reports, unclear behaviour and suggestions. Use fictional transcripts only and never paste real meeting content.
<!-- release:prs -->
- **Pull requests are welcome.** For larger changes, open an issue first to agree on the behaviour, and make sure `python -m pytest` passes before you submit.
<!-- /release:prs -->
- For development setup, testing and contribution guidelines, see the [Development Guide](docs/development.md).

## Licence

No licence has been chosen yet. Until one is added, all rights are reserved by the author.
