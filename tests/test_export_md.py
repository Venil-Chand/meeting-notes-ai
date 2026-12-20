import pytest
from meeting_notes.export_md import notes_to_markdown


def test_notes_to_markdown_with_data():
    """Test that the function produces correct markdown with all sections populated."""
    summary = "Pricing review."
    decisions = []
    action_items = [
        {
            "task": "Check the pricing page",
            "owner": "Priya",
            "deadline": "Friday",
            "quote": "I'll check the pricing page by Friday."
        }
    ]
    questions = ["Redesign the website?"]
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    # Check that all required headings are present
    assert "## Summary" in md
    assert "## Decisions" in md
    assert "## Action items" in md
    assert "## Open questions" in md
    
    # Check the order of sections: Decisions before _None_ (empty decisions) before Action items
    assert md.index("## Decisions") < md.index("_None_") < md.index("## Action items")
    
    # Check that specific content from action_items is present
    assert "Priya" in md
    assert "Friday" in md
    assert "Redesign the website?" in md


def test_notes_to_markdown_empty_summary():
    """Test that empty summary results in _None_."""
    md = notes_to_markdown("", [], [], [])
    assert "_None_" in md
    assert "## Summary" in md


def test_notes_to_markdown_multiple_action_items():
    """Test handling multiple action items."""
    action_items = [
        {"task": "Task 1", "owner": "Alice", "deadline": "Monday"},
        {"task": "Task 2", "owner": "Bob", "deadline": "Tuesday"}
    ]
    md = notes_to_markdown("", [], action_items, [])
    
    assert "Task 1" in md
    assert "Alice" in md
    assert "Task 2" in md
    assert "Bob" in md


def test_notes_to_markdown_multiple_questions():
    """Test handling multiple open questions."""
    questions = ["Question 1?", "Question 2?"]
    md = notes_to_markdown("", [], [], questions)
    
    assert "Question 1?" in md
    assert "Question 2?" in md


def test_notes_to_markdown_with_decisions():
    """Test that decisions are included when provided."""
    decisions = [{"description": "Decision 1"}]
    summary = "Summary text"
    action_items = []
    questions = []
    
    md = notes_to_markdown(summary, decisions, action_items, questions)
    
    assert "## Decisions" in md
    assert "Decision 1" in md
