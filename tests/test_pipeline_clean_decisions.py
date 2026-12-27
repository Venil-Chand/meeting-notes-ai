import json
from meeting_notes.pipeline import generate_notes, clean_notes
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.samples import SAMPLES


def test_generate_notes_cleans_decisions():
    bad = json.dumps({
        "summary": "Pricing review.",
        "decisions": [{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
        "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}],
        "open_questions": []
    })
    n = generate_notes(SAMPLES["Pricing check-in"], FakeOllamaClient(responses=[bad]), "fake-model")
    assert n.decisions == []
    assert [d.text for d in n.not_decided] == ["Redesign the website"]
    assert any("redesign" in q.text.lower() for q in n.open_questions)


def test_clean_notes_empty_input():
    result = clean_notes(MeetingNotes(summary="x"), "")
    assert result.summary == "x"
    assert MeetingNotes().not_decided == []


def test_clean_notes_preserves_summary():
    notes = MeetingNotes(summary="Test Summary", decisions=[], action_items=[], open_questions=[])
    cleaned = clean_notes(notes, "dummy transcript")
    assert cleaned.summary == "Test Summary"
