import pytest


def test_doc_contains_required_sections():
    """Ensure docs/evaluation.md contains all required sections and terms."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    for needle in ("# Evaluation", "python -m evaluation.run_eval --model", "evaluation/cases", "owner_correct", "false_decisions", "quotes_verified", "## Adding a case"):
        assert needle in text, needle


def test_doc_case_format_explained():
    """Verify that the documentation explains the case format clearly."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    assert "name" in text and "transcript" in text and "decisions" in text
    assert "action_items" in text and "open_questions" in text


def test_doc_scoring_metrics_described():
    """Check that each scoring metric is described in the documentation."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    # Ensure each metric has a brief description or context
    assert "owner_correct" in text and ("score" in text.lower() or "measure" in text.lower())
    assert "false_decisions" in text and ("score" in text.lower() or "measure" in text.lower())
    assert "quotes_verified" in text and ("score" in text.lower() or "measure" in text.lower())
