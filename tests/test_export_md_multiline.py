from meeting_notes.export_md import notes_to_markdown
from meeting_notes.models import MeetingNotes


def test_summary_multiline():
    md = notes_to_markdown(MeetingNotes(summary="First paragraph.\n\nSecond paragraph.", decisions=[]))
    assert "## Summary\n\nFirst paragraph.\n\nSecond paragraph.\n\n" in md


def test_decision_multiline():
    md = notes_to_markdown(MeetingNotes(
        summary="",
        decisions=[{"text": "Ship v2\nafter QA", "quote": "line one\nline two"}]
    ))
    assert "- Ship v2\n  after QA\n  > line one\n  > line two\n" in md


def test_action_item_multiline():
    from meeting_notes.models import ActionItem
    item = ActionItem(task="Do task", owner="Alice", deadline="2025-01-01", quote="quote line 1\nquote line 2")
    md = notes_to_markdown(MeetingNotes(summary="", decisions=[], action_items=[item]))
    assert "- **Do task** — Owner: Alice; Deadline: 2025-01-01" in md
    assert "  > quote line 1\n  > quote line 2\n" in md


def test_open_question_multiline():
    from meeting_notes.models import OpenQuestion
    q = OpenQuestion(text="What is X?", quote="answer one\nanswer two")
    md = notes_to_markdown(MeetingNotes(summary="", decisions=[], open_questions=[q]))
    assert "- What is X?" in md
    assert "  > answer one\n  > answer two\n" in md
