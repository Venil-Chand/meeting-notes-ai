# Evaluation

This document explains how to run the evaluation suite, the format of an evaluation case, what each score means, and how to add a new case.

## Running it

Run the command below to send every case to the model and print one table with a row for each case:

```bash
python -m evaluation.run_eval --model <name>
```

A case without usable notes shows 'failed'. Nothing is saved.

## Case format

Every case is one `.json` file in `evaluation/cases`. An expected decision, task or question is a list of words; it is found when one entry of the notes contains all of them.

Here is an example case:

```json
{"name": "logo", "transcript": "Tom: We agreed on the blue logo.\nMia: I'll print the posters by Monday.\nTom: Who approves the budget?", "decisions": [["blue", "logo"]], "action_items": [{"task_keywords": ["print", "posters"], "owner": "Mia", "deadline": "Monday"}], "open_questions": [["budget"]]}
```

## Scores

Two numbers with a slash mean how many are right and how many there should be. The eight columns are:

- Action items (`action_items_found`) counts the expected tasks that are in the notes.
- Owners (`owner_correct`) and Deadlines (`deadline_correct`) count those with the right owner and deadline.
- Extra tasks (`extra_action_items`) counts tasks nobody expected.
- Quotes (`quotes_verified`) counts the quotes that stand in the transcript word for word.
- Decisions (`decisions_found`) counts the expected decisions that are in the notes.
- False decisions (`false_decisions`) counts decisions nobody expected.
- Open questions (`open_questions_found`) counts the expected questions that are in the notes.

## Adding a case

1. Write an invented meeting transcript.
2. Copy the format above into a new `.json` file.
3. Put the file into `evaluation/cases`.
4. Run the command again: `python -m evaluation.run_eval --model <name>`.
