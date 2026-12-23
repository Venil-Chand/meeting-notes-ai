# Evaluation Guide

This document explains how the evaluation system works for the Meeting Notes AI project. It covers the case format, scoring metrics, and how to add new test cases.

## Overview

The evaluation system runs against a folder of JSON files containing meeting transcripts and expected results. It compares the model's output against these expectations to compute scores.

To run an evaluation:

```bash
python -m evaluation.run_eval --model <name>
```

Replace `<name>` with the name of your Ollama model (e.g., `llama3.2`).

## Case Format

Cases are stored in the `evaluation/cases` directory as JSON files. Each file represents one meeting transcript to evaluate.

### Structure of a Case File

A case file must be a valid JSON object with the following fields:

- `name`: A short, unique identifier for this test case (e.g., "office_meeting").
- `transcript`: The raw text of the meeting transcript.
- `decisions`: A list of lists. Each inner list contains strings representing decisions found in that section of the transcript.
- `action_items`: A list of expected action items. Each item is an object with:
  - `task_keywords`: List of keywords describing the task (optional).
  - `owner`: The person assigned to the task.
  - `deadline`: The deadline for the task.
- `open_questions`: A list of lists, where each inner list contains strings representing open questions found in that section.

Example case file (`evaluation/cases/office.json`):

```json
{
  "name": "office_meeting",
  "transcript": "Speaker A: Let's discuss the office renovation.\nSpeaker B: I agree, we need to finish by next month.",
  "decisions": [["We will renovate the office."]],
  "action_items": [
    {
      "task_keywords": ["renovation"],
      "owner": "Alice",
      "deadline": "2024-12-31"
    }
  ],
  "open_questions": [["Who will manage the budget?"]]
}
```

## Scoring Metrics

The evaluation system computes several scores to assess model performance:

### `owner_correct`

This score measures whether the assigned owner for each action item matches the expected owner. It is calculated as the ratio of correctly identified owners to the total number of expected action items. A higher score indicates better accuracy in assigning tasks to the right people.

### `false_decisions`

This score tracks the number of incorrect or spurious decisions extracted from the transcript. It counts decisions that do not match any expected decision or are hallucinated. Lower is better; ideally, this should be zero for a perfect model.

### `quotes_verified`

This score verifies whether quoted text in action items or decisions actually appears in the original transcript. It checks for exact string matches to ensure evidence is grounded in the provided text. A higher percentage indicates better adherence to the source material.

## Adding a case

To add a new test case:

1. Create a new JSON file in the `evaluation/cases` directory.
2. Name the file using snake_case (e.g., `my_new_case.json`).
3. Populate it with a valid `EvalCase` object following the structure above.
4. Ensure the `transcript` field contains realistic meeting text.
5. Define expected `decisions`, `action_items`, and `open_questions` based on your transcript analysis.

Once added, run the evaluation again to see how the model performs on your new case.
