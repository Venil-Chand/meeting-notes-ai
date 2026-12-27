from meeting_notes.chunking import merge_notes
from meeting_notes.models import MeetingNotes


def test_merge_notes_empty_parts():
    """merge_notes([]) returns an empty MeetingNotes."""
    result = merge_notes([])
    assert result == MeetingNotes()


def test_merge_notes_single_part():
    """merge_notes with a single part returns that part unchanged."""
    notes = MeetingNotes(
        summary="Hello.",
        action_items=[{"task": "Buy milk", "owner": "Alice"}],
        decisions=[{"text": "Use the blue cup"}],
        open_questions=[{"text": "When is the meeting?"}]
    )
    result = merge_notes([notes])
    assert result.summary == "Hello."
    assert len(result.action_items) == 1
    assert result.action_items[0].task == "Buy milk"
    assert len(result.decisions) == 1
    assert result.decisions[0].text == "Use the blue cup"
    assert len(result.open_questions) == 1
    assert result.open_questions[0].text == "When is the meeting?"


def test_merge_notes_multiple_parts():
    """merge_notes joins summaries and concatenates lists from multiple parts."""
    a = MeetingNotes(summary="Part one.", action_items=[{"task": "Check the pricing page", "owner": "Priya"}], decisions=[{"text": "Keep the logo"}])
    b = MeetingNotes(summary="Part two.", action_items=[{"task": "Check the pricing page.", "owner": "Priya", "deadline": "Friday"}],
                 decisions=[{"text": "keep the logo"}], open_questions=[{"text": "Who owns QA?"}])
    m = merge_notes([a, b])
    assert m.summary == "Part one. Part two."
    assert len(m.action_items) == 1
    assert [d.text for d in m.decisions] == ["Keep the logo"]
    assert [q.text for q in m.open_questions] == ["Who owns QA?"]


def test_merge_notes_empty_summaries():
    """merge_notes ignores empty summaries."""
    a = MeetingNotes(summary="", action_items=[{"task": "Task A", "owner": "A"}])
    b = MeetingNotes(summary="Only B.", action_items=[{"task": "Task B", "owner": "B"}])
    m = merge_notes([a, b])
    assert m.summary == "Only B."
