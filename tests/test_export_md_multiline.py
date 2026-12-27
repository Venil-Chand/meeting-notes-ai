from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_summary_preserves_line_breaks():
    notes = MeetingNotes(
        summary="First paragraph.\n\nSecond paragraph.",
        decisions=[],
        action_items=[],
        open_questions=[]
    )
    md = notes_to_markdown(notes)
    assert "## Summary\n\nFirst paragraph.\n\nSecond paragraph.\n\n" in md


def test_decision_multiline_with_quote():
    notes = MeetingNotes(
        summary="",
        decisions=[{"text": "Ship v2\nafter QA", "quote": "line one\nline two"}],
        action_items=[],
        open_questions=[]
    )
    md = notes_to_markdown(notes)
    assert "- Ship v2\n  after QA\n  > line one\n  > line two\n" in md


def test_action_item_multiline_with_quote():
    from meeting_notes.models import ActionItem
    notes = MeetingNotes(
        summary="",
        decisions=[],
        action_items=[ActionItem(task="Fix bug", owner="Alice", deadline="2024-01-01", quote="details\nhere")],
        open_questions=[]
    )
    md = notes_to_markdown(notes)
    assert "- **Fix bug** — Owner: Alice; Deadline: 2024-01-01" in md
    assert "  > details\n  > here\n" in md


def test_open_question_multiline_with_quote():
    from meeting_notes.models import OpenQuestion
    notes = MeetingNotes(
        summary="",
        decisions=[],
        action_items=[],
        open_questions=[OpenQuestion(text="What next?", quote="plan A\nplan B")]
    )
    md = notes_to_markdown(notes)
    assert "- What next?" in md
    assert "  > plan A\n  > plan B\n" in md
