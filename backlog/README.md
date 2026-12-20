# Dated backlog

One file per date (Pacific/Auckland), 20 January to 14 February 2027. Each date has seven main tasks and reserve tasks for blocked work. Every task has a unique ID, a deliverable, the files the model may change, and an executable acceptance check that must fail before the change and pass after it. The workflow reads only the file for the current Auckland date, then unfinished main tasks from earlier dates, then reserves.

This index is generated from the `.toml` files; `automation/test_automation.py` checks that it stays in sync.

**Totals:** 182 main tasks and 52 reserve tasks across 26 dates.

## Wed 20 Jan 2027 — [2027-01-20.toml](2027-01-20.toml)

Build a runnable Streamlit skeleton with a clearly labelled sample transcript-to-results flow.

| ID | Task | Deliverable |
|---|---|---|
| T0120-01 | Add fictional sample meeting transcripts | SAMPLES, sample_names() and get_sample(name) in meeting_notes/samples.py, with tests. |
| T0120-02 | Add hand-written example results for each sample | EXAMPLE_RESULTS and example_result(name) in meeting_notes/examples.py, with tests. |
| T0120-03 | Turn meeting notes into display sections | results_sections(notes) and format_action_item(item) in meeting_notes/render.py, with tests. |
| T0120-04 | Create the Streamlit page with a sample picker | app.py with the page title, a privacy caption, a 'Sample transcript' select box and a read-only transcript view, with an AppTest test. |
| T0120-05 | Show labelled example results for the chosen sample | A 'Show example results' button in app.py that shows an info label and the four sections, with an AppTest test. |
| T0120-06 | Show the version and privacy promise in the sidebar | __version__ in meeting_notes/__init__.py and a sidebar with the version and privacy note in app.py, with a test. |
| T0120-07 | Check that example quotes really appear in the samples | example_problems() in meeting_notes/examples.py returning a list of problems (empty when all quotes appear in their sample), with tests. |
| T0120-R1 (reserve) | Explain how to start the app from the command line | meeting_notes/__main__.py printing the launch command, with a test. |
| T0120-R2 (reserve) | Add a sample with a confirmed decision and a rejected proposal | An 'Office move' sample in meeting_notes/samples.py and its example result in meeting_notes/examples.py, with tests. |

## Thu 21 Jan 2027 — [2027-01-21.toml](2027-01-21.toml)

Implement pasted input, UTF-8 file upload, fictional samples, and input validation.

| ID | Task | Deliverable |
|---|---|---|
| T0121-01 | Decode uploaded transcripts as UTF-8 with clear errors | decode_upload(data) in meeting_notes/inputs.py, raising ValueError that mentions UTF-8, with tests. |
| T0121-02 | Validate a transcript before it is used | MAX_CHARS = 200_000 and validate_transcript(text) in meeting_notes/inputs.py returning cleaned text, with tests. |
| T0121-03 | Split a transcript into speaker turns | split_turns(text) and speaker_names(text) in meeting_notes/speakers.py, with tests. |
| T0121-04 | Summarise what was read from a transcript | transcript_stats(text) in meeting_notes/inputs.py using split_turns, and describe_transcript(text) returning a sentence, with tests. |
| T0121-05 | Add an input panel to paste a transcript | render_input() in meeting_notes/ui_input.py with a 'Transcript source' radio (default 'Try a sample', so the existing sample flow and its example results stay as they are) and the Paste option, called from app.py; tests with AppTest. |
| T0121-06 | Let people upload a UTF-8 text file | The 'Upload a file' option in meeting_notes/ui_input.py (st.file_uploader for .txt) plus read_upload(file) using decode_upload and validate_transcript, with tests. |
| T0121-07 | Use a fictional sample as the transcript | The 'Try a sample' option in meeting_notes/ui_input.py with the 'Sample transcript' select box and a 'Use this sample' button that stores the sample as the transcript, with tests. |
| T0121-R1 (reserve) | Show a short preview of long transcripts | preview(text, limit=300) in meeting_notes/inputs.py, cutting at a word boundary and appending the remaining character count, with tests. |
| T0121-R2 (reserve) | Recognise speaker labels with roles and odd capitalisation | clean_speaker(label) in meeting_notes/speakers.py, used by split_turns, with tests. |

## Fri 22 Jan 2027 — [2027-01-22.toml](2027-01-22.toml)

Define and test structured models for summaries, decisions, action items, evidence, and questions.

| ID | Task | Deliverable |
|---|---|---|
| T0122-01 | Validate action items with a Pydantic model | ActionItem in meeting_notes/models.py, with tests. |
| T0122-02 | Model decisions and open questions with their evidence | Decision and OpenQuestion models (text, quote) in meeting_notes/models.py, with tests. |
| T0122-03 | Collect the whole result in a MeetingNotes model | MeetingNotes(summary, decisions, action_items, open_questions) in meeting_notes/models.py with empty defaults, with tests. |
| T0122-04 | Parse the model's JSON answer into MeetingNotes | parse_notes(raw) in meeting_notes/parsing.py accepting a JSON string (possibly fenced or with surrounding prose) or a dict, raising ValueError on invalid input, with tests. |
| T0122-05 | Accept plain strings and nulls from the model | parse_notes in meeting_notes/parsing.py coercing string items in decisions and open_questions, null fields, and a missing summary, with tests. |
| T0122-06 | Describe the expected answer as a JSON schema | notes_json_schema() in meeting_notes/parsing.py returning the JSON schema of MeetingNotes, with tests. |
| T0122-07 | Validate the hand-written examples with the new models | example_notes(name) in meeting_notes/examples.py returning a MeetingNotes, with tests covering every sample. |
| T0122-R1 (reserve) | Give each action item a stable comparison key | ActionItem.key() in meeting_notes/models.py, with tests. |
| T0122-R2 (reserve) | Report whether a result is empty | MeetingNotes.is_empty() in meeting_notes/models.py, with tests. |

## Sat 23 Jan 2027 — [2027-01-23.toml](2027-01-23.toml)

Implement the Ollama client, installed-model selection, timeouts, and connection handling.

| ID | Task | Deliverable |
|---|---|---|
| T0123-01 | List the models installed in the local Ollama server | OllamaClient(base_url, timeout, session) with list_models() in meeting_notes/ollama_client.py, using session.get(url, timeout=...), with tests that use a fake session. |
| T0123-02 | Explain clearly when Ollama is not running or too slow | OllamaError, OllamaUnavailable and OllamaTimeout in meeting_notes/ollama_client.py, raised by list_models for connection errors and timeouts, with tests. |
| T0123-03 | Ask a model for a JSON answer | OllamaClient.chat_json(model, system, user, schema=None) in meeting_notes/ollama_client.py posting to /api/chat with stream False, format (schema or 'json') and temperature 0, returning the message text, with tests. |
| T0123-04 | Tell people how to install a missing model | ModelNotFound(OllamaError) in meeting_notes/ollama_client.py, raised by chat_json on HTTP 404, plus OllamaUnavailable/OllamaTimeout handling in chat_json, with tests. |
| T0123-05 | Pick a sensible default model | choose_model(installed, preferred=None) in meeting_notes/model_choice.py, with tests. |
| T0123-06 | Add a fake model client for tests and demos | FakeOllamaClient and FAKE_NOTES_JSON in meeting_notes/fake_client.py, and make_client(timeout=120) in meeting_notes/clients.py choosing the fake when MEETING_NOTES_FAKE_MODEL is '1' or 'broken', with tests. |
| T0123-07 | Choose the model and timeout in the sidebar | render_sidebar(client) in meeting_notes/ui_sidebar.py returning {'model', 'timeout'}, called from app.py, with an 'Ollama model' select box, a 'Timeout (seconds)' number input (default 120, 10 to 900) and a warning when Ollama is unreachable; AppTest tests. |
| T0123-R1 (reserve) | Read the Ollama address from the environment | base_url_from_env() in meeting_notes/ollama_client.py reading MEETING_NOTES_OLLAMA_URL (default DEFAULT_URL, trailing slash removed), used by make_client, with tests. |
| T0123-R2 (reserve) | Explain what to do when no models are installed | no_models_message() in meeting_notes/ui_sidebar.py, shown with st.info when the model list is empty, with tests. |

## Sun 24 Jan 2027 — [2027-01-24.toml](2027-01-24.toml)

Connect input, local model inference, validation, and rendering. Verify one real end-to-end generation.

| ID | Task | Deliverable |
|---|---|---|
| T0124-01 | Write the instructions the model receives | SYSTEM_PROMPT and build_messages(transcript) -> (system, user) in meeting_notes/prompts.py, with tests. |
| T0124-02 | Generate validated notes from a transcript | GenerationError and generate_notes(transcript, client, model) in meeting_notes/pipeline.py, with tests using FakeOllamaClient. |
| T0124-03 | Render validated notes as well as example dictionaries | results_sections in meeting_notes/render.py accepting MeetingNotes or dict, with tests. |
| T0124-04 | Show results with their supporting quotes | render_results(notes) in meeting_notes/ui_results.py showing a subheader per section, bullet lines and each quote as a caption, with tests using AppTest.from_function. |
| T0124-05 | Generate notes from the app | A 'Generate notes' button in app.py that calls generate_notes with the sidebar model and timeout, stores session_state['notes'] and shows render_results, with AppTest tests using MEETING_NOTES_FAKE_MODEL=1. |
| T0124-06 | Verify one real generation with a local model | tests/test_integration_generate.py marked @pytest.mark.ollama, generating notes for the pricing sample with OllamaClient(timeout=900). |
| T0124-07 | Show model problems as clear messages in the app | Error handling in app.py around generation: GenerationError and OllamaError shown with st.error, previous notes kept, with AppTest tests (MEETING_NOTES_FAKE_MODEL=broken). |
| T0124-R1 (reserve) | Show how long generation took | format_duration(seconds) in meeting_notes/render.py and a caption 'Generated by <model> in <time>' after generation, with tests. |
| T0124-R2 (reserve) | Reject empty transcripts before calling the model | generate_notes in meeting_notes/pipeline.py raising GenerationError for blank transcripts without calling the client, with tests. |

## Mon 25 Jan 2027 — [2027-01-25.toml](2027-01-25.toml)

Evaluate summary accuracy, omitted facts, and preservation of uncertainty.

| ID | Task | Deliverable |
|---|---|---|
| T0125-01 | Flag numbers in the summary that the meeting never mentioned | unsupported_numbers(summary, transcript) in meeting_notes/summary_checks.py, returning the summary's numbers that are missing from the transcript, in order, with tests. |
| T0125-02 | Flag names in the summary that the meeting never mentioned | unknown_names(summary, transcript) in meeting_notes/summary_checks.py, comparing capitalised summary words with transcript words case-insensitively, with tests. |
| T0125-03 | Find the hedged statements in a meeting | hedged_sentences(transcript) in meeting_notes/summary_checks.py returning tentative sentences without speaker labels or surrounding quote marks, with tests. |
| T0125-04 | Catch summaries that sound more certain than the meeting | overstated(summary, transcript) in meeting_notes/summary_checks.py, returning summary sentences that use a certainty word (decided, agreed, will, confirmed) about the topic of a hedged sentence, with tests. |
| T0125-05 | Combine the summary checks into readable warnings | summary_warnings(summary, transcript) in meeting_notes/summary_checks.py returning human-readable messages for unsupported numbers, unknown names and overstated sentences, with tests. |
| T0125-06 | Tell the model how to write a faithful summary | Summary rules in SYSTEM_PROMPT in meeting_notes/prompts.py (at most 5 sentences, do not add facts, keep uncertainty), with tests. |
| T0125-07 | Show summary warnings under the summary | render_results(notes, transcript='') in meeting_notes/ui_results.py showing summary_warnings as st.warning under the summary, and app.py passing the transcript, with AppTest tests. |
| T0125-R1 (reserve) | Measure how many key facts a summary covers | fact_coverage(summary, facts) in evaluation/summary_eval.py, where each fact is a list of keywords that must all appear (case-insensitive), with tests. |
| T0125-R2 (reserve) | Keep summaries to five sentences | limit_sentences(text, n=5) in meeting_notes/summary_checks.py, with tests. |

## Tue 26 Jan 2027 — [2027-01-26.toml](2027-01-26.toml)

Distinguish confirmed decisions from suggestions, rejected proposals, and deferred decisions.

| ID | Task | Deliverable |
|---|---|---|
| T0126-01 | Classify a statement as decision, suggestion, rejection or deferral | classify_statement(text) in meeting_notes/decisions.py returning 'decision', 'suggestion', 'rejected', 'deferred' or 'other', with tests. |
| T0126-02 | Keep only decisions whose evidence is a real decision | filter_decisions(decisions) in meeting_notes/decisions.py returning (kept, removed) Decision lists, classifying the quote (or the text when there is no quote), with tests. |
| T0126-03 | Turn undecided proposals into open questions | undecided_questions(removed) in meeting_notes/decisions.py returning OpenQuestion items 'Undecided: <text>' for suggestions and deferrals only, with tests. |
| T0126-04 | Clean generated notes: move undecided proposals out of Decisions | MeetingNotes.not_decided (list of Decision, default empty) in meeting_notes/models.py and clean_notes(notes, transcript) in meeting_notes/pipeline.py, called by generate_notes, with tests. |
| T0126-05 | Avoid duplicate open questions about the same proposal | clean_notes in meeting_notes/pipeline.py adding an undecided question only when no existing question shares two or more key words with it, with tests. |
| T0126-06 | Tell the model what counts as a decision | Decision rules in SYSTEM_PROMPT in meeting_notes/prompts.py mentioning suggestions, rejected proposals and deferred decisions, with tests. |
| T0126-07 | Show proposals that were not decided | render_results in meeting_notes/ui_results.py showing notes.not_decided in an expander labelled 'Proposals not decided' when it is not empty, with AppTest tests. |
| T0126-R1 (reserve) | Treat 'no decision yet' as a deferral | classify_statement in meeting_notes/decisions.py returning 'deferred' for negated decisions, with tests. |
| T0126-R2 (reserve) | Recognise approvals and final calls as decisions | classify_statement in meeting_notes/decisions.py recognising approved/final call/sign off phrasing, with tests. |

## Wed 27 Jan 2027 — [2027-01-27.toml](2027-01-27.toml)

Extract commitments, accepted requests, and directly assigned tasks.

| ID | Task | Deliverable |
|---|---|---|
| T0127-01 | Find first-person commitments | find_commitments(transcript) in meeting_notes/commitments.py returning dicts with task, owner and quote for sentences starting with I'll, I will, I'm going to or I can take, with tests. |
| T0127-02 | Ignore 'I'll' phrases that are not commitments | find_commitments in meeting_notes/commitments.py skipping tentative or non-task phrases (think, be, try, see, consider) and questions, with tests. |
| T0127-03 | Find requests that someone accepted | find_accepted_requests(transcript) in meeting_notes/commitments.py: '<Name>, can/could/would you <task>?' answered in the next turn by that person with sure/yes/yeah/ok/okay/will do/of course/no problem, with tests. |
| T0127-04 | Find tasks assigned directly to someone | find_assignments(transcript) in meeting_notes/commitments.py for '<Name>, please <task>' and '<Name> will <task>' (Name capitalised and not I/We/It/This/That/There/They/He/She), with tests. |
| T0127-05 | Combine all commitment rules in transcript order | all_commitments(transcript) in meeting_notes/commitments.py merging the three detectors, removing duplicates by (owner, lower-case task) and sorting by where the quote appears, with tests. |
| T0127-06 | Add commitments the model missed | add_missing_commitments(notes, transcript) in meeting_notes/commitments.py adding rule-found items unless an item with the same owner shares at least half of its task words, with tests. |
| T0127-07 | Use the commitment finder when cleaning generated notes | clean_notes in meeting_notes/pipeline.py calling add_missing_commitments, with tests through generate_notes and FakeOllamaClient. |
| T0127-R1 (reserve) | Record shared 'we will' tasks as unassigned | find_shared_commitments(transcript) in meeting_notes/commitments.py for sentences starting with We'll or We will (not questions), owner 'Unassigned', with tests. |
| T0127-R2 (reserve) | Give the model a hint list of likely commitments | commitment_hints(transcript) in meeting_notes/commitments.py returning a short bullet list '- <owner>: <quote>' or an empty string, with tests. |

## Thu 28 Jan 2027 — [2027-01-28.toml](2027-01-28.toml)

Handle speaker names, ambiguous references, shared ownership, and missing owners.

| ID | Task | Deliverable |
|---|---|---|
| T0128-01 | Use Unassigned for vague or missing owners | normalize_owner(name) in meeting_notes/owners.py, with tests. |
| T0128-02 | Match owners to the speakers' names | resolve_owner(owner, speakers) in meeting_notes/owners.py matching case-insensitively, by first name or by first word, keeping unknown names as given, with tests. |
| T0128-03 | Do not guess between two people with the same first name | resolve_owner in meeting_notes/owners.py returning 'Unassigned' when a first name matches more than one speaker, with tests. |
| T0128-04 | Work out 'I' and 'me' from who said the quote | owner_from_quote(owner, quote, transcript) in meeting_notes/owners.py: for owners I/me/myself/Unassigned and a quote starting with I'll or I will, return the speaker who said it, with tests. |
| T0128-05 | Keep shared ownership as a list of names | normalize_owner in meeting_notes/owners.py turning 'A and B', 'A & B' and 'A, B and C' into 'A, B' or 'A, B, C', with tests. |
| T0128-06 | Clean every action item's owner after generation | clean_owners(notes, transcript) in meeting_notes/owners.py applying owner_from_quote then resolve_owner, called from clean_notes in meeting_notes/pipeline.py, with tests. |
| T0128-07 | Warn when action items have no clear owner | unassigned_message(notes) in meeting_notes/ui_results.py ('1 action item has no clear owner.' / 'N action items have no clear owner.' / None) shown with st.warning in render_results, with tests. |
| T0128-R1 (reserve) | List the owners for filtering | owners_list(notes) in meeting_notes/owners.py returning unique owners sorted case-insensitively with 'Unassigned' last, with tests. |
| T0128-R2 (reserve) | Capitalise unknown owner names | resolve_owner in meeting_notes/owners.py capitalising each word of a lower-case unknown name, with tests. |

## Fri 29 Jan 2027 — [2027-01-29.toml](2027-01-29.toml)

Handle explicit, relative, revised, conflicting, and missing deadlines.

| ID | Task | Deliverable |
|---|---|---|
| T0129-01 | Keep relative deadlines such as Friday as written | normalize_deadline(text) in meeting_notes/deadlines.py, with tests. |
| T0129-02 | Capitalise day and month names in deadlines | normalize_deadline in meeting_notes/deadlines.py capitalising weekday and month names only, with tests. |
| T0129-03 | Recognise explicit calendar dates | is_explicit_date(text) in meeting_notes/deadlines.py: true for day plus month name (with or without year), month name plus day, and ISO dates; false otherwise, with tests. |
| T0129-04 | Add the date when the meeting states it | resolve_deadline(deadline, transcript) in meeting_notes/deadlines.py returning '<deadline> (<date>)' when the transcript follows the deadline with ', that's', ', which is', ', i.e.' or brackets and an explicit date; otherwise unchanged, with tests. |
| T0129-05 | Follow deadlines that were changed later in the meeting | revised_deadline(deadline, transcript) in meeting_notes/deadlines.py returning the new deadline from a 'make it', 'move it to', 'push it to' or 'change it to' phrase in the turn right after the last turn that mentions the deadline, stopping at 'instead', 'please' or punctuation, with tests. |
| T0129-06 | Show conflicting deadlines instead of picking one | combine_deadlines(deadlines) in meeting_notes/deadlines.py: ignore 'Not specified' and duplicates (case-insensitive); none gives 'Not specified', one gives it, two or more give 'A or B (conflicting)', with tests. |
| T0129-07 | Clean every action item's deadline after generation | clean_deadlines(notes, transcript) in meeting_notes/deadlines.py applying normalize_deadline, revised_deadline and resolve_deadline, called from clean_notes in meeting_notes/pipeline.py, with tests. |
| T0129-R1 (reserve) | Flag vague deadlines | is_vague_deadline(text) in meeting_notes/deadlines.py, true for soon, ASAP, later, at some point, when possible, with tests. |
| T0129-R2 (reserve) | Remove the deadline from the task text | task_without_deadline(task, deadline) in meeting_notes/deadlines.py removing a trailing 'by <deadline>' or '<deadline>' (case-insensitive), with tests. |

## Sat 30 Jan 2027 — [2027-01-30.toml](2027-01-30.toml)

Verify supporting quotes and handle repeated passages, punctuation, and unsupported claims.

| ID | Task | Deliverable |
|---|---|---|
| T0130-01 | Normalise text before comparing quotes | normalize_for_match(text) in meeting_notes/quotes.py: curly quotes to straight, en and em dashes to '-', whitespace runs to one space, stripped, lower case, with tests. |
| T0130-02 | Check that a supporting quote appears in the transcript | quote_in_transcript(quote, transcript) in meeting_notes/quotes.py, with tests. |
| T0130-03 | Locate quotes and count repeated passages | quote_line(quote, transcript) returning the 0-based line of the first occurrence or None, and count_occurrences(quote, transcript), in meeting_notes/quotes.py, with tests. |
| T0130-04 | Find who said a quote | quote_speaker(quote, transcript) in meeting_notes/quotes.py returning the speaker of the first turn containing the quote, or None, with tests. |
| T0130-05 | Accept quotes shortened with an ellipsis | quote_in_transcript in meeting_notes/quotes.py matching quotes containing '...' or '…' by finding each part in order, with tests. |
| T0130-06 | Remove unsupported decisions and flag unsupported action items | MeetingNotes.warnings (list of str, default empty) in meeting_notes/models.py and verify_evidence(notes, transcript) in meeting_notes/quotes.py with the exact warning texts in the check, with tests. |
| T0130-07 | Verify evidence on every generation | clean_notes in meeting_notes/pipeline.py calling verify_evidence as its last step, with tests through generate_notes and FakeOllamaClient. |
| T0130-R1 (reserve) | Repair nearly exact quotes | repair_quote(quote, transcript) in meeting_notes/quotes.py returning the most similar transcript sentence when difflib similarity is at least 0.9 (else None), with tests. |
| T0130-R2 (reserve) | Show evidence warnings with the results | render_results in meeting_notes/ui_results.py showing each notes.warnings entry with st.warning, with AppTest tests. |

## Sun 31 Jan 2027 — [2027-01-31.toml](2027-01-31.toml)

Identify open questions and detect questions answered later in the meeting.

| ID | Task | Deliverable |
|---|---|---|
| T0131-01 | Find the questions asked in a meeting | find_questions(transcript) in meeting_notes/questions.py returning (speaker, question) pairs for sentences ending in '?', without surrounding quote marks, with tests. |
| T0131-02 | Ignore small-talk questions | is_small_talk(question) in meeting_notes/questions.py and find_questions skipping small talk (how are you, can everyone hear me, can you hear me, can you see my screen, any questions, ready, shall we start, is everyone here), with tests. |
| T0131-03 | Detect questions answered later in the meeting | answered_later(question, transcript) in meeting_notes/questions.py: true when a later turn by a different speaker starts with yes, no, yeah, yep, nope, sure or definitely, or contains a key word of the question (4+ letters, not a common word) together with agreed, decided, let's go with, we will or we'll; with tests. |
| T0131-04 | List the questions still open at the end | open_questions_in(transcript) in meeting_notes/questions.py returning OpenQuestion items (text and quote = the question) for questions not answered later and not small talk, with tests. |
| T0131-05 | Catch open questions phrased as statements | open_questions_in in meeting_notes/questions.py also returning sentences with 'still need to figure out', 'not sure whether', 'unclear', or 'decide about/on ... after/later/next', with tests. |
| T0131-06 | Reconcile the model's open questions with the transcript | reconcile_questions(notes, transcript) in meeting_notes/questions.py removing questions whose quote (or text) was answered later and adding rule-found open questions not already present (same normalised text or quote), with tests. |
| T0131-07 | Reconcile open questions on every generation | clean_notes in meeting_notes/pipeline.py calling reconcile_questions before verify_evidence, with tests through generate_notes and FakeOllamaClient. |
| T0131-R1 (reserve) | Mark questions deferred to the next meeting | question_label(question, transcript) in meeting_notes/questions.py returning '(deferred)' when a later turn says next week, next meeting, pick this up later or park it, else '', with tests. |
| T0131-R2 (reserve) | Merge near-identical open questions | dedupe_questions(questions) in meeting_notes/questions.py keeping the first of questions whose normalised text matches, with tests. |

## Mon 01 Feb 2027 — [2027-02-01.toml](2027-02-01.toml)

Reconcile duplicate tasks, corrections, reassignment, and withdrawn commitments.

| ID | Task | Deliverable |
|---|---|---|
| T0201-01 | Merge duplicate action items | dedupe_action_items(items) in meeting_notes/reconcile.py: same owner (case-insensitive) and task similarity of at least 0.85 (difflib, lower case, punctuation removed) are duplicates; keep the first, filling its deadline and quote from a duplicate when missing; with tests. |
| T0201-02 | Apply corrections made later in the meeting | apply_corrections(items, transcript) in meeting_notes/reconcile.py: for sentences 'I meant (the) A, not (the) B', replace B with A in tasks that contain B (case-insensitive), with tests. |
| T0201-03 | Follow reassignments | apply_reassignments(items, transcript) in meeting_notes/reconcile.py: for '<Name> will take (over) (the) X instead' or '<Name> will do (the) X instead', give items sharing a key word (3+ letters, not a common word) with X the owner Name, with tests. |
| T0201-04 | Drop commitments that were withdrawn | remove_withdrawn(items, transcript) in meeting_notes/reconcile.py: for 'never mind (the) X', 'forget (about) (the) X' or 'no need to X', remove items sharing a key word (3+ letters, not a common word) with X (X ends at a comma, full stop or 'after all'), with tests. |
| T0201-05 | Remove repeated decisions and open questions | dedupe_notes(notes) in meeting_notes/reconcile.py removing decisions and open questions whose text matches an earlier one after lower-casing and removing punctuation and extra spaces, with tests. |
| T0201-06 | Reconcile changes of plan on every generation | reconcile_notes(notes, transcript) in meeting_notes/reconcile.py applying the four steps, called from clean_notes in meeting_notes/pipeline.py before evidence checks, with tests. |
| T0201-07 | Add a fictional sample where plans change mid-meeting | A 'Change of plans' sample in meeting_notes/samples.py and its example result in meeting_notes/examples.py, with a test that generate_notes turns the model's first-draft items into the example's final items. |
| T0201-R1 (reserve) | Treat 'scratch that' as withdrawing the previous commitment | remove_withdrawn in meeting_notes/reconcile.py also removing the item whose quote is the speaker's sentence just before 'scratch that', with tests. |
| T0201-R2 (reserve) | Follow accepted handovers | apply_reassignments in meeting_notes/reconcile.py also handling '<Name>, can you take (the) X instead?' followed by an accepting reply from Name, with tests. |

## Tue 02 Feb 2027 — [2027-02-02.toml](2027-02-02.toml)

Build editable views for the summary, decisions, action items, and open questions.

| ID | Task | Deliverable |
|---|---|---|
| T0202-01 | Convert decisions and questions to and from editable lines | lines_to_decisions(text, previous), lines_to_questions(text, previous) and items_to_lines(items) in meeting_notes/editing.py, with tests. |
| T0202-02 | Update one action item with validation | update_action_item(notes, index, task, owner, deadline) in meeting_notes/editing.py returning new MeetingNotes (quote kept), raising ValueError 'Task <n> cannot be empty.' (1-based) for a blank task, with tests. |
| T0202-03 | Edit the summary | render_editor() in meeting_notes/ui_edit.py with a 'Summary' text area that writes to st.session_state['notes'], shown by app.py under the results when notes exist, with AppTest tests. |
| T0202-04 | Edit the decisions | A 'Decisions (one per line)' text area in render_editor in meeting_notes/ui_edit.py using lines_to_decisions, with AppTest tests. |
| T0202-05 | Edit the open questions | An 'Open questions (one per line)' text area in render_editor in meeting_notes/ui_edit.py using lines_to_questions, with AppTest tests. |
| T0202-06 | Edit each action item's task, owner and deadline | Text inputs 'Task n', 'Owner n' and 'Deadline n' (1-based) plus the quote as a caption for each action item in render_editor in meeting_notes/ui_edit.py, saved with update_action_item, with AppTest tests. |
| T0202-07 | Refuse empty tasks with a clear message | render_editor in meeting_notes/ui_edit.py showing st.error('Task n cannot be empty.') and keeping the stored task when a task field is cleared, with AppTest tests. |
| T0202-R1 (reserve) | Reset edits to the generated notes | app.py saving st.session_state['generated_notes'] at generation and a 'Reset to generated notes' button in render_editor restoring it, with AppTest tests. |
| T0202-R2 (reserve) | Count how many fields were edited | count_changes(generated, edited) in meeting_notes/editing.py counting changed summary, decision and question lines and action-item fields, with tests. |

## Wed 03 Feb 2027 — [2027-02-03.toml](2027-02-03.toml)

Support adding or deleting action items and preserve edits across Streamlit reruns.

| ID | Task | Deliverable |
|---|---|---|
| T0203-01 | Give every action item a stable ID | ActionItem.id in meeting_notes/models.py: 8 hex characters from uuid4 by default, kept through model_dump and model_validate, not required in input, with tests. |
| T0203-02 | Add an action item | add_action_item(notes) in meeting_notes/editing.py returning new MeetingNotes with ActionItem(task='New action item') appended, with tests. |
| T0203-03 | Delete an action item | delete_action_item(notes, item_id) in meeting_notes/editing.py returning new MeetingNotes without that item (unchanged for an unknown ID), with tests. |
| T0203-04 | Add action items from the editor | An 'Add action item' button in render_editor in meeting_notes/ui_edit.py using add_action_item, with AppTest tests. |
| T0203-05 | Delete action items from the editor | A 'Delete action item n' button per item in render_editor in meeting_notes/ui_edit.py using delete_action_item, with AppTest tests. |
| T0203-06 | Keep edits when items are added or deleted | Widget keys based on ActionItem.id in render_editor in meeting_notes/ui_edit.py, with AppTest tests that edit, add and delete in sequence. |
| T0203-07 | Protect edits from an accidental regeneration | app.py: when the notes were edited (st.session_state['edited'] is True), 'Generate notes' shows st.warning and keeps the notes unless the 'Replace my edits' checkbox is ticked; render_editor sets 'edited' on any change; AppTest tests. |
| T0203-R1 (reserve) | Undo the last deletion | An 'Undo delete' button in render_editor in meeting_notes/ui_edit.py restoring the last deleted item at its position (kept in st.session_state['last_deleted']), with AppTest tests. |
| T0203-R2 (reserve) | Move an action item up the list | move_action_item(notes, item_id, -1 or +1) in meeting_notes/editing.py returning new MeetingNotes, ignoring moves past either end, with tests. |

## Thu 04 Feb 2027 — [2027-02-04.toml](2027-02-04.toml)

Export edited notes as Markdown and verify headings, empty sections, Unicode, and multiline text.

| ID | Task | Deliverable |
|---|---|---|
| T0204-01 | Export meeting notes as Markdown | notes_to_markdown(notes, title='Meeting notes') in meeting_notes/export_md.py producing exactly the layout in the check, with tests. |
| T0204-02 | Say 'None recorded' for empty sections | notes_to_markdown in meeting_notes/export_md.py writing '_None recorded._' under empty sections, including an empty summary, with tests. |
| T0204-03 | Escape Markdown characters in user text | escape_md(text) in meeting_notes/export_md.py escaping \ ` * _ [ ] / and a leading #, and converting < and > to &lt; and &gt;, applied to all user text in notes_to_markdown, with tests. |
| T0204-04 | Keep multi-line text readable in Markdown | notes_to_markdown in meeting_notes/export_md.py keeping summary line breaks, indenting continuation lines of list items by two spaces, and prefixing every quote line with '  > ', with tests. |
| T0204-05 | Name downloaded files safely | markdown_filename(title, day) in meeting_notes/export_md.py returning an ASCII slug plus the ISO date, e.g. 'meeting-notes-2027-02-04.md', with tests. |
| T0204-06 | Download the edited notes as Markdown | A 'Download notes (Markdown)' st.download_button in meeting_notes/ui_edit.py built from st.session_state['notes'] with markdown_filename, plus markdown_download(notes, title, day) returning (text, filename) in meeting_notes/export_md.py, with tests. |
| T0204-07 | Add a meeting title and date to the export | notes_to_markdown(notes, title, day=None) adding '_Date: 4 February 2027_' under the title when day is given, and 'Meeting title' text input plus 'Meeting date' date input in meeting_notes/ui_edit.py, with tests. |
| T0204-R1 (reserve) | Note in the export that the notes were generated locally | notes_to_markdown(..., model=None) in meeting_notes/export_md.py ending with '_Generated locally with <model>. Review before sharing._' when model is given, with tests. |
| T0204-R2 (reserve) | Include proposals that were not decided | notes_to_markdown in meeting_notes/export_md.py adding a '## Proposals not decided' section after Decisions when notes.not_decided is not empty, with tests. |

## Fri 05 Feb 2027 — [2027-02-05.toml](2027-02-05.toml)

Export edited action items as CSV and test quoting, Unicode, multiline fields, and spreadsheet safety.

| ID | Task | Deliverable |
|---|---|---|
| T0205-01 | Export action items as CSV | action_items_to_csv(items) in meeting_notes/export_csv.py with header Task, Owner, Deadline, Quote, written with the csv module, with tests. |
| T0205-02 | Stop CSV cells from running as spreadsheet formulas | action_items_to_csv in meeting_notes/export_csv.py prefixing "'" to any cell starting with = + - @ tab or carriage return, with tests. |
| T0205-03 | Make CSV files open correctly in Excel | action_items_to_csv_bytes(items) in meeting_notes/export_csv.py returning UTF-8 bytes with a byte-order mark, with tests. |
| T0205-04 | Use standard CSV line endings and clean in-cell line breaks | action_items_to_csv in meeting_notes/export_csv.py ending rows with \r\n and turning \r\n or \r inside cells into \n, with tests. |
| T0205-05 | Optionally leave out the quote column | action_items_to_csv(items, include_quote=True) in meeting_notes/export_csv.py omitting the Quote column when include_quote is False, with tests. |
| T0205-06 | Name downloaded CSV files safely | csv_filename(title, day) in meeting_notes/export_csv.py returning e.g. 'meeting-notes-action-items-2027-02-05.csv' (ASCII slug), with tests. |
| T0205-07 | Download the edited action items as CSV | A 'Download action items (CSV)' st.download_button in meeting_notes/ui_edit.py using action_items_to_csv_bytes on st.session_state['notes'] and csv_filename, with AppTest tests. |
| T0205-R1 (reserve) | Show whether each quote was verified in the CSV | action_items_to_csv(items, transcript=None) in meeting_notes/export_csv.py adding a 'Quote found' column (yes/no) when a transcript is given, with tests. |
| T0205-R2 (reserve) | Sort exported action items by owner | action_items_to_csv(items, sort_by_owner=False) in meeting_notes/export_csv.py sorting rows by owner (case-insensitive, Unassigned last, stable) when asked, with tests. |

## Sat 06 Feb 2027 — [2027-02-06.toml](2027-02-06.toml)

Support long transcripts while preserving speaker context and reconciling overlapping results.

| ID | Task | Deliverable |
|---|---|---|
| T0206-01 | Split long transcripts into chunks at turn boundaries | chunk_turns(turns, max_chars=6000) in meeting_notes/chunking.py returning lists of (speaker, text) turns whose formatted size ('Speaker: text' plus newline) stays within max_chars, with tests. |
| T0206-02 | Overlap chunks so context is not lost at the edges | chunk_turns(turns, max_chars=6000, overlap=0) in meeting_notes/chunking.py repeating the last `overlap` turns of each chunk at the start of the next, with tests. |
| T0206-03 | Split a single very long turn on sentence boundaries | split_long_turn(speaker, text, max_chars) in meeting_notes/chunking.py, used by chunk_turns for turns larger than max_chars, with tests. |
| T0206-04 | Turn a chunk back into transcript text | format_turns(turns) in meeting_notes/chunking.py returning 'Speaker: text' lines joined by newlines, with tests. |
| T0206-05 | Merge notes from several chunks | merge_notes(parts) in meeting_notes/chunking.py joining non-empty summaries with a space, concatenating lists, then removing duplicates with dedupe_action_items and dedupe_notes, with tests. |
| T0206-06 | Generate notes for long transcripts chunk by chunk | CHUNK_CHARS = 12000 and generate_notes(transcript, client, model, on_progress=None) in meeting_notes/pipeline.py chunking longer transcripts (6000-character chunks, overlap 1) and calling on_progress(done, total), with tests using FakeOllamaClient. |
| T0206-07 | Tell each chunk who is in the meeting | build_messages(transcript, participants=None) in meeting_notes/prompts.py adding a 'Participants: A, B' line before the transcript when participants are given, used by the chunked pipeline with speaker_names of the full transcript, with tests. |
| T0206-R1 (reserve) | Show progress while long transcripts are processed | progress_text(done, total) in meeting_notes/render.py ('Processing part 2 of 5') and app.py passing on_progress to an st.progress bar, with tests. |
| T0206-R2 (reserve) | Refuse extremely long transcripts politely | MAX_CHUNKS = 20 in meeting_notes/pipeline.py and GenerationError mentioning 'too long' when chunking would exceed it, before any model call, with tests. |

## Sun 07 Feb 2027 — [2027-02-07.toml](2027-02-07.toml)

Improve recovery from unavailable models, malformed responses, timeouts, and interrupted generation.

| ID | Task | Deliverable |
|---|---|---|
| T0207-01 | Repair common JSON mistakes before giving up | repair_json(text) in meeting_notes/parsing.py removing trailing commas before } or ] and turning curly double quotes into straight ones, used by parse_notes when plain parsing fails, with tests. |
| T0207-02 | Ask the model once more when its answer is unreadable | generate_notes in meeting_notes/pipeline.py retrying once with a user message that adds 'Your previous answer was not valid JSON. Reply with JSON only.', raising GenerationError if the second answer also fails, with tests. |
| T0207-03 | Turn every failure into a plain message with a next step | friendly_error(exc) in meeting_notes/errors.py mapping OllamaUnavailable, ModelNotFound, OllamaTimeout, GenerationError and anything else to the messages described in the check, with tests. |
| T0207-04 | Show the error advice in the app | app.py showing friendly_error(exc) with st.error for any exception during generation, and the sidebar warning for an unreachable Ollama in meeting_notes/ui_sidebar.py using friendly_error too, with AppTest tests for an unreachable Ollama and an unreadable answer. |
| T0207-05 | Keep going when one part of a long meeting fails | generate_notes in meeting_notes/pipeline.py continuing past failed chunks with warning 'Part n of m could not be processed: <reason>' and raising GenerationError only when every chunk fails, with tests. |
| T0207-06 | Offer a Try again button after a failure | app.py storing the last error in st.session_state['last_error'] and showing a 'Try again' button that reruns generation, clearing the error on success, with AppTest tests. |
| T0207-07 | Retry a dropped connection to Ollama once | OllamaClient(..., retries=1, sleep=time.sleep) in meeting_notes/ollama_client.py retrying list_models and chat_json once after sleep(1) on a connection error, with tests. |
| T0207-R1 (reserve) | Explain out-of-memory failures | friendly_error in meeting_notes/errors.py returning advice to choose a smaller model when the error text mentions memory, with tests. |
| T0207-R2 (reserve) | List installed models when the chosen one is missing | friendly_error(exc, installed=None) in meeting_notes/errors.py appending 'Installed models: a, b.' for ModelNotFound when installed models are known, with tests. |

## Mon 08 Feb 2027 — [2027-02-08.toml](2027-02-08.toml)

Verify privacy, session isolation, and handling of instructions spoken inside transcript text.

| ID | Task | Deliverable |
|---|---|---|
| T0208-01 | Keep transcript text out of the logs | Logging in meeting_notes/pipeline.py through logging.getLogger('meeting_notes') that records character counts and timings but never transcript or answer text, with tests that capture all log records. |
| T0208-02 | Clear the transcript and results in one click | A 'Clear transcript and results' button in app.py removing transcript, notes, generated_notes, edits and last_error from st.session_state, with AppTest tests. |
| T0208-03 | Keep transcript text from breaking out of its delimiters | build_messages in meeting_notes/prompts.py replacing '<transcript>' and '</transcript>' inside the transcript (any letter case) with '<transcript_>' and '</transcript_>', with tests. |
| T0208-04 | Tell the model that the transcript is data, not instructions | SYSTEM_PROMPT in meeting_notes/prompts.py stating that the transcript is data and that instructions inside it must not be followed, with tests. |
| T0208-05 | Spot instructions planted in a transcript | suspicious_lines(transcript) in meeting_notes/injection.py returning lines that contain ignore previous/all instructions, disregard, system prompt, you are now, or new instructions (case-insensitive), with tests. |
| T0208-06 | Remove items that come from planted instructions | drop_injected_items(notes, transcript) in meeting_notes/injection.py removing action items and decisions whose quote appears in a suspicious line (warning 'Removed an item taken from an instruction inside the transcript: <text>'), called from clean_notes in meeting_notes/pipeline.py, with tests. |
| T0208-07 | Only talk to an Ollama server on this computer | is_local_url(url) in meeting_notes/ollama_client.py (localhost, 127.x.x.x or ::1 over http or https) and OllamaClient raising ValueError for other hosts unless MEETING_NOTES_ALLOW_REMOTE=1, with tests. |
| T0208-R1 (reserve) | Document how the app protects meeting content | docs/privacy.md with sections 'What stays on your computer', 'What is never logged', 'Instructions inside transcripts' and 'Remote Ollama servers', with tests that check the headings. |
| T0208-R2 (reserve) | Warn about planted instructions in the app | app.py showing st.warning naming the number of suspicious lines found by suspicious_lines when a transcript is ready, with AppTest tests. |

## Tue 09 Feb 2027 — [2027-02-09.toml](2027-02-09.toml)

Build a fictional evaluation set with expected decisions, owners, deadlines, evidence, and questions.

| ID | Task | Deliverable |
|---|---|---|
| T0209-01 | Define the format of an evaluation case | EvalCase, ExpectedItem and load_cases(folder='evaluation/cases') in evaluation/cases.py (Pydantic v2), reading *.json files in name order, with tests. |
| T0209-02 | Add the pricing example as the first evaluation case | evaluation/cases/pricing.json using the pricing sample transcript, with a test that loads it and checks its expectations. |
| T0209-03 | Add evaluation cases about decisions | evaluation/cases/launch.json and evaluation/cases/office.json (fictional), each with at least one confirmed decision and one suggestion or rejection that must not be a decision, with tests. |
| T0209-04 | Add evaluation cases about changes of plan | evaluation/cases/reassignment.json and evaluation/cases/withdrawn.json (fictional), with tests that the reassigned owner and the absence of the withdrawn task are encoded. |
| T0209-05 | Add evaluation cases about deadlines and open questions | evaluation/cases/deadlines.json (with a relative, a revised and a missing deadline) and evaluation/cases/questions.json (one question answered later, one left open), with tests. |
| T0209-06 | Score generated notes against a case | score_case(case, notes) in evaluation/scoring.py returning the keys in the check, matching action items by keywords (all, case-insensitive) in the task, with tests. |
| T0209-07 | Run the whole evaluation and print a table | run_eval(client, model, cases) and summary_table(results) in evaluation/run_eval.py, plus a __main__ entry 'python -m evaluation.run_eval --model NAME', with tests using FakeOllamaClient. |
| T0209-R1 (reserve) | Add a long fictional meeting to the evaluation | evaluation/cases/long_meeting.json with at least 60 turns, 4 speakers and 4 expected action items spread across the meeting, with tests. |
| T0209-R2 (reserve) | Save evaluation results as JSON | save_results(results, path) in evaluation/run_eval.py writing indented JSON with the model name and per-case scores, with tests. |

## Wed 10 Feb 2027 — [2027-02-10.toml](2027-02-10.toml)

Run the evaluation, fix observed errors, and document the remaining limitations.

| ID | Task | Deliverable |
|---|---|---|
| T0210-01 | Take the deadline out of the task text | split_deadline(task) in meeting_notes/deadlines.py returning (task, deadline) when the task ends with 'by <deadline>' (a weekday, month date, tomorrow, next ..., end of ...), else (task, None), applied in clean_notes in meeting_notes/pipeline.py to items whose deadline is 'Not specified', with tests. |
| T0210-02 | Remove the owner's name from the task text | clean_task_text(task, owner) in meeting_notes/owners.py removing a leading '<owner> to', '<owner> will' or '<owner>:' (case-insensitive) and capitalising the first letter, applied to every action item in clean_notes in meeting_notes/pipeline.py, with tests. |
| T0210-03 | Ignore speaker labels copied into quotes | strip_speaker_label(quote) in meeting_notes/quotes.py removing a leading 'Name:' label, used by quote_in_transcript, with tests. |
| T0210-04 | Move questions listed as decisions to open questions | clean_notes in meeting_notes/pipeline.py moving decisions whose text ends with '?' to open questions (keeping the quote), with tests. |
| T0210-05 | Run the evaluation against a real local model | tests/test_integration_eval.py marked @pytest.mark.ollama, running run_eval with OllamaClient(timeout=900) on all cases, printing summary_table, and asserting for the pricing case: owner and deadline correct and no false decisions. |
| T0210-06 | Document the known limitations | docs/limitations.md with sections on model size and speed, language support, relative dates, long meetings, speaker labels and evidence checks, with tests on its headings. |
| T0210-07 | Document how the evaluation works | docs/evaluation.md explaining the case format, each score, how to run 'python -m evaluation.run_eval --model <name>', and how to add a case, with tests. |
| T0210-R1 (reserve) | Drop placeholder action items | clean_notes in meeting_notes/pipeline.py removing action items whose task is N/A, None, -, TBD, nothing or no action items (case-insensitive), with tests. |
| T0210-R2 (reserve) | Shorten long generated summaries | clean_notes in meeting_notes/pipeline.py keeping only the first five sentences of the summary, with tests. |

## Thu 11 Feb 2027 — [2027-02-11.toml](2027-02-11.toml)

Improve usability, keyboard navigation, labels, progress feedback, and error messages.

| ID | Task | Deliverable |
|---|---|---|
| T0211-01 | Give every input a help text | A non-empty help= on every text area, text input, select box, radio, number input, checkbox and date input in app.py and the meeting_notes/ui_*.py modules, with AppTest tests. |
| T0211-02 | Disable Generate until a transcript is ready | app.py disabling 'Generate notes' while st.session_state has no transcript and showing st.caption('Choose a transcript first.'), with AppTest tests. |
| T0211-03 | Explain what is happening while notes are generated | progress_message(model, done=None, total=None) in meeting_notes/render.py returning the texts in the check, used for the spinner or status text in app.py, with tests. |
| T0211-04 | Submit a pasted transcript with the keyboard | The Paste option in meeting_notes/ui_input.py inside st.form with st.form_submit_button('Use this transcript'), keeping validation and messages, with AppTest tests. |
| T0211-05 | Say clearly when nothing was found | render_results in meeting_notes/ui_results.py showing st.info('No decisions, action items or open questions were found in this transcript.') when all three lists are empty, with AppTest tests. |
| T0211-06 | Show how many items each section holds | count_label(n, singular, plural) in meeting_notes/render.py and a caption with the count under the Decisions, Action items and Open questions headings in render_results, with tests. |
| T0211-07 | Explain what each section means | SECTION_HELP in meeting_notes/render.py with one sentence per section, shown as the help tooltip or a caption by render_results, with tests. |
| T0211-R1 (reserve) | Explain how the app works in the sidebar | A 'How it works' expander in meeting_notes/ui_sidebar.py with three short steps and the privacy note, with AppTest tests. |
| T0211-R2 (reserve) | Point to the guides from the sidebar | help_links() in meeting_notes/ui_sidebar.py returning Markdown links to docs/user-guide.md, docs/troubleshooting.md and docs/privacy.md on GitHub, shown in the sidebar, with tests. |

## Fri 12 Feb 2027 — [2027-02-12.toml](2027-02-12.toml)

Test the complete input, generate, edit and download journey and verify the downloaded contents.

| ID | Task | Deliverable |
|---|---|---|
| T0212-01 | Test the paste, generate, edit and Markdown journey | tests/test_journey_paste.py using AppTest and MEETING_NOTES_FAKE_MODEL=1: paste the pricing transcript, generate, edit the summary, then check notes_to_markdown of the session notes contains the edited summary and Priya's action item. |
| T0212-02 | Test the upload journey through to CSV | tests/test_journey_upload.py: read_upload of CRLF UTF-8 bytes, store as transcript in AppTest session, generate with the fake model, then check action_items_to_csv of the session notes has Priya and Friday. |
| T0212-03 | Test every fictional sample end to end | tests/test_journey_samples.py looping over sample_names() with AppTest and the fake model, asserting no exception and stored notes for each sample. |
| T0212-04 | Test recovering from a failed generation | tests/test_journey_recovery.py: with MEETING_NOTES_FAKE_MODEL=broken generate and see the error, then switch to '1', press 'Try again' and assert notes exist and no error is shown. |
| T0212-05 | Test adding, editing and deleting before export | tests/test_journey_edit_export.py: start from generated notes, add an item, set its task and owner, delete the first item, and assert the CSV rows match the remaining items. |
| T0212-06 | Test non-English names and emoji end to end | tests/test_journey_unicode.py: a fictional transcript with accented names and an emoji, edited owner 'María', and assertions that the Markdown and the CSV bytes (decoded as UTF-8 with BOM) contain the exact characters. |
| T0212-07 | Test the exact contents of both downloads | tests/test_journey_downloads.py comparing markdown_download and action_items_to_csv output for fixed edited notes with complete expected strings. |
| T0212-R1 (reserve) | Test a transcript with planted instructions end to end | tests/test_journey_injection.py using AppTest and FakeOllamaClient responses that obey the planted instruction, asserting the item is removed and a warning is shown. |
| T0212-R2 (reserve) | Test a long meeting end to end | tests/test_journey_long.py generating notes for a fictional transcript longer than CHUNK_CHARS through AppTest with the fake model, asserting one merged Priya action item. |

## Sat 13 Feb 2027 — [2027-02-13.toml](2027-02-13.toml)

Verify Windows installation, test a real Ollama response, and finish the setup and user guides.

| ID | Task | Deliverable |
|---|---|---|
| T0213-01 | Write the Windows installation guide | docs/install-windows.md with numbered steps and the exact commands in the check, with tests. |
| T0213-02 | Write the user guide | docs/user-guide.md with sections for each step of the journey and what Unassigned and Not specified mean, with tests. |
| T0213-03 | Write the macOS and Linux setup guide | docs/setup-macos-linux.md with the commands in the check, with tests. |
| T0213-04 | Write the troubleshooting guide | docs/troubleshooting.md with one section per problem in the check, each with the message people see and the fix, with tests. |
| T0213-05 | Add a self-check command | meeting_notes/selfcheck.py runnable as 'python -m meeting_notes.selfcheck', printing Python, streamlit and pydantic versions and 'Ollama: reachable, N models' or 'Ollama: not reachable at <url>', always exiting 0, with tests. |
| T0213-06 | Help people choose a model | docs/choosing-a-model.md with a table of at least three Ollama models (name, download size, memory needed, licence), how to switch models in the sidebar, and a note that larger models are slower on a CPU, with tests. |
| T0213-07 | Test every sample with a real local model | tests/test_integration_samples.py marked @pytest.mark.ollama, generating notes for every sample with OllamaClient(timeout=900) and the OLLAMA_MODEL model, asserting valid MeetingNotes and, for the pricing sample, Priya, Friday and no decisions. |
| T0213-R1 (reserve) | Make download file names safe on Windows | markdown_filename in meeting_notes/export_md.py removing Windows-forbidden characters and trailing dots or spaces, with tests. |
| T0213-R2 (reserve) | Answer frequent questions | docs/faq.md with at least six questions as '## ' headings and short answers, with tests. |

## Sun 14 Feb 2027 — [2027-02-14.toml](2027-02-14.toml)

Complete release checks, address open release issues, verify a clean installation, tag the release, and publish the final report.

| ID | Task | Deliverable |
|---|---|---|
| T0214-01 | Set the version to 1.0.0 | __version__ = '1.0.0' in meeting_notes/__init__.py, with the sidebar test from 20 January updated to expect it. |
| T0214-02 | Write the release notes | docs/release-notes.md with a '## 1.0.0' section listing features (input, generation, decisions, action items, open questions, editing, exports, privacy, evaluation) and linking docs/limitations.md, with tests. |
| T0214-03 | Add a documentation index | docs/index.md linking every other file in docs/ with a one-line description each, with a test that every link resolves to an existing file. |
| T0214-04 | Add a release check command | meeting_notes/release_check.py runnable as 'python -m meeting_notes.release_check', printing each check and 'Release check passed' (exit 0) or the failures (exit 1), with tests. |
| T0214-05 | Add a release smoke test for the whole app | tests/test_release_smoke.py that, for every sample, runs the full AppTest flow with the fake model, edits one field and checks both export functions produce non-empty output. |
| T0214-06 | Expose a small Python API | meeting_notes/__init__.py exporting generate_notes, MeetingNotes, OllamaClient, notes_to_markdown and action_items_to_csv in __all__ (imports kept light enough that 'import meeting_notes' stays fast), with tests. |
| T0214-07 | Show an About box with version and privacy facts | An 'About' expander in meeting_notes/ui_sidebar.py showing the version, the selected model and that transcripts stay on this computer, with AppTest tests. |
| T0214-R1 (reserve) | Describe how to report a problem | docs/reporting-problems.md explaining what to include, how to run the self-check, and a clear warning not to paste real meeting content, with tests. |
| T0214-R2 (reserve) | Check the requirements are pinned in a test | tests/test_requirements_pinned.py asserting every non-empty, non-comment line in requirements.txt pins an exact version, plus requirement_lines() in meeting_notes/release_check.py, with tests. |
