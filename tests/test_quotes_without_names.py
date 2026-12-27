from meeting_notes.models import MeetingNotes
from meeting_notes.quotes import without_speaker
from meeting_notes.quotes import quote_speaker, use_exact_quotes


def test_remove_speaker_name_from_quote():
    t = "[10:02] Kim: Which supplier do we take?\n[10:03] Sam Lee: OK, let's go with Birch.\n[10:04] Ana: \"I will call them on Monday.\"\n[10:05] Kim: Note: the old contract ends in May."
    notes = MeetingNotes(decisions=[{"text": "Go with Birch", "quote": "Sam Lee: OK, let's go with Birch."}],
                         action_items=[{"task": "Call Birch", "owner": "Ana", "quote": 'Ana: "I will call them on Monday."'}, {"task": "Check the contract", "quote": "Note: the old contract ends in May."}, {"task": "Book a room"}],
                         open_questions=[{"text": "Which supplier?", "quote": "[10:02] Kim: Which supplier do we take?"}, {"text": "Which one?", "quote": "Kim: Which suplier do we take?"}])
    out = use_exact_quotes(notes, t)
    found = [x.quote for x in [*out.decisions, *out.action_items, *out.open_questions]]
    assert found == ["OK, let's go with Birch.", "I will call them on Monday.", "Note: the old contract ends in May.", "", "Which supplier do we take?", "Which supplier do we take?"], ("the names go first, only then the quotes are compared and repaired", found)
    assert quote_speaker(out.decisions[0].quote, t) == "Sam Lee"
    assert notes.decisions[0].quote.startswith("Sam Lee:"), "the given notes must not change"


def test_without_speaker_removes_time_and_name():
    transcript = "[10:02] Kim: Which supplier do we take?"
    quote = "[10:02] Kim: Which supplier do we take?"
    result = without_speaker(quote, transcript)
    assert result == "Which supplier do we take?"


def test_without_speaker_keeps_note_prefix():
    transcript = "[10:05] Kim: Note: the old contract ends in May."
    quote = "Note: the old contract ends in May."
    result = without_speaker(quote, transcript)
    assert result == "Note: the old contract ends in May."
