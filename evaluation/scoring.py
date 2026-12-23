"""Evaluation scoring logic."""
import re
from typing import Any

from meeting_notes.models import ActionItem, Decision, OpenQuestion
import meeting_notes.quotes as quotes_module


def score_action_items(case, notes) -> dict[str, int]:
    """Score action items against a case.

    Returns a dict with keys:
      - action_items_expected: number of expected items in the case
      - action_items_found: number of expected items matched to generated items
      - owner_correct: count of matched items where owner matches (case-insensitive)
      - deadline_correct: count of matched items where deadline matches (case-insensitive)
      - extra_action_items: number of generated items without a match
      - quotes_total: number of generated items that have a non-empty quote
      - quotes_verified: number of generated items whose quote is found in the transcript

    Matching rules:
      - An expected item is matched to the first unmatched generated item whose lower-cased task
        contains all its lower-cased keywords.
      - Owner and deadline are compared case-insensitively only for matched items.
      - Extra action items are generated items that never get matched.
    """
    # Extract data from the EvalCase object
    expected_items = case.action_items
    transcript = case.transcript

    # Extract generated action items from notes (they are ActionItem models)
    generated_items: list[ActionItem] = notes.action_items if hasattr(notes, "action_items") else []

    matched_expected: list[dict[str, Any]] = []
    matched_generated_indices: set[int] = set()
    extra_count = 0
    owner_correct = 0
    deadline_correct = 0
    quotes_total = 0
    quotes_verified = 0

    # Pre-process generated items to compute quote stats and prepare for matching
    generated_with_quote: list[dict[str, Any]] = []
    for idx, item in enumerate(generated_items):
        task = item.task if hasattr(item, "task") else item.get("task", "")
        owner = item.owner if hasattr(item, "owner") else item.get("owner", "")
        deadline = item.deadline if hasattr(item, "deadline") else item.get("deadline", "")
        quote = item.quote if hasattr(item, "quote") else item.get("quote", "")

        if quote:
            quotes_total += 1
            # Check if the quote is in the transcript using the existing function
            if quotes_module.quote_in_transcript(quote, transcript):
                quotes_verified += 1

        generated_with_quote.append({
            "task": task,
            "owner": owner,
            "deadline": deadline,
            "quote": quote,
        })

    # Match expected items to generated items
    for exp_item in expected_items:
        keywords = [kw.lower() for kw in exp_item.task_keywords]
        exp_owner = exp_item.owner.lower()
        exp_deadline = exp_item.deadline.lower()

        matched = False
        for idx, gen_item in enumerate(generated_with_quote):
            if idx in matched_generated_indices:
                continue

            gen_task_lower = gen_item["task"].lower()
            # Check if all keywords are present in the generated task
            if all(kw in gen_task_lower for kw in keywords):
                # Match found
                matched_generated_indices.add(idx)
                matched_expected.append(exp_item)

                # Compare owner and deadline case-insensitively
                gen_owner = gen_item["owner"].lower()
                gen_deadline = gen_item["deadline"].lower()

                if exp_owner == gen_owner:
                    owner_correct += 1
                if exp_deadline == gen_deadline:
                    deadline_correct += 1

                matched = True
                break

        if not matched:
            # Expected item not found in any generated item
            pass

    extra_count = len(generated_items) - len(matched_generated_indices)

    return {
        "action_items_expected": len(expected_items),
        "action_items_found": len(matched_expected),
        "owner_correct": owner_correct,
        "deadline_correct": deadline_correct,
        "extra_action_items": extra_count,
        "quotes_total": quotes_total,
        "quotes_verified": quotes_verified,
    }


def score_case(case, notes) -> dict[str, Any]:
    """Score a case against generated notes.

    Returns a dict containing:
      - All keys from score_action_items(...)
      - decisions_expected: number of expected decisions in the case
      - decisions_found: number of expected decisions matched to generated text
      - false_decisions: number of generated decisions that don't match any expected decision
      - open_questions_expected: number of expected open questions in the case
      - open_questions_found: number of expected open questions matched to generated text

    Matching rules for decisions and questions:
      - An expected decision or question is found when all its keywords appear in some generated text.
      - false_decisions = generated decisions matching no expected decision.
    """
    action_scores = score_action_items(case, notes)

    # Extract data from the EvalCase object
    expected_decisions = case.decisions
    expected_questions = case.open_questions
    transcript = case.transcript

    # Extract generated decisions and questions from notes
    generated_decisions: list[Decision] = notes.decisions if hasattr(notes, "decisions") else []
    generated_questions: list[OpenQuestion] = notes.open_questions if hasattr(notes, "open_questions") else []

    # Helper to check if a text contains all keywords (case-insensitive)
    def text_contains_all_keywords(text: str, keywords: list[str]) -> bool:
        text_lower = text.lower()
        return all(kw.lower() in text_lower for kw in keywords)

    # Score decisions
    decisions_expected = len(expected_decisions)
    decisions_found = 0
    false_decisions = 0

    matched_generated_decision_indices: set[int] = set()

    for exp_decision in expected_decisions:
        # Use the decision text as keywords (or split by space if needed)
        # For now, treat the entire text as a single keyword to match against generated text
        keywords = [exp_decision.text.lower()]

        matched = False
        for idx, gen_decision in enumerate(generated_decisions):
            if idx in matched_generated_decision_indices:
                continue

            gen_text_lower = gen_decision.text.lower()
            # Check if all keywords are present in the generated decision text
            if text_contains_all_keywords(gen_text_lower, keywords):
                # Match found
                matched_generated_decision_indices.add(idx)
                decisions_found += 1
                matched = True
                break

        if not matched:
            # This expected decision was not found; we don't increment false_decisions here
            # because false_decisions is about generated items that don't match any expected
            pass

    # Count false decisions: generated decisions that didn't match any expected decision
    for idx in range(len(generated_decisions)):
        if idx not in matched_generated_decision_indices:
            false_decisions += 1

    # Score open questions
    open_questions_expected = len(expected_questions)
    open_questions_found = 0

    matched_generated_question_indices: set[int] = set()

    for exp_question in expected_questions:
        # Expected questions can be either a string or a list of strings (keywords)
        if isinstance(exp_question, str):
            keywords = [exp_question.lower()]
        else:
            # It's a list of strings (e.g., [["redesign"]])
            keywords = [kw.lower() for kw in exp_question]

        matched = False
        for idx, gen_question in enumerate(generated_questions):
            if idx in matched_generated_question_indices:
                continue

            gen_text_lower = gen_question.text.lower()
            # Check if all keywords are present in the generated question text
            if text_contains_all_keywords(gen_text_lower, keywords):
                # Match found
                matched_generated_question_indices.add(idx)
                open_questions_found += 1
                matched = True
                break

        if not matched:
            # This expected question was not found; we don't increment false_decisions here
            pass

    return {
        **action_scores,
        "decisions_expected": decisions_expected,
        "decisions_found": decisions_found,
        "false_decisions": false_decisions,
        "open_questions_expected": open_questions_expected,
        "open_questions_found": open_questions_found,
    }
