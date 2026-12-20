import pytest
from meeting_notes.export_md import notes_to_markdown


def test_basic_with_all_sections():
    summary = "Pricing review."
    decisions = []
    action_items = [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}]
    questions = ["Redesign the website?"]
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    for h in ("## Summary", "## Decisions", "## Action items", "## Open questions"):
        assert h in md, h
    
    assert md.index("## Decisions") < md.index("_None_") < md.index("## Action items")
    assert "Priya" in md and "Friday" in md and "Redesign the website?" in md


def test_empty_summary():
    summary = ""
    decisions = []
    action_items = []
    questions = []
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    assert "## Summary" in md
    assert "_None_" in md


def test_multiple_decisions():
    summary = "Test."
    decisions = ["Decision 1", "Decision 2"]
    action_items = []
    questions = []
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    assert "## Decisions" in md
    assert "Decision 1" in md
    assert "Decision 2" in md


def test_multiple_action_items():
    summary = "Test."
    decisions = []
    action_items = [
        {"task": "Task 1", "owner": "Alice", "deadline": "Monday"},
        {"task": "Task 2", "owner": "Bob", "deadline": "Tuesday"}
    ]
    questions = []
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    assert "## Action items" in md
    assert "Alice" in md
    assert "Bob" in md
