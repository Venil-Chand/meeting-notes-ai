import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.samples import SAMPLES

def test_reconcile_open_questions_on_generation():
    """Test that open questions are reconciled with the transcript on every generation."""
    answer = json.dumps({"summary": "Pricing.", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                         "quote": "I'll check the pricing page by Friday."}], "decisions": [], "open_questions": []})
    n = generate_notes(SAMPLES["Pricing check-in"], FakeOllamaClient(responses=[answer]), "fake-model")
    assert any("redesign" in q.text.lower() for q in n.open_questions)
    assert n.decisions == [] and [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")]

def test_answered_question_removed():
    """Test that questions answered later are removed from open_questions."""
    transcript = """
    Ana: Is the room booked?
    Ben: Yes, it is.
    """
    answer = json.dumps({
        "summary": "Room booking confirmed.",
        "action_items": [],
        "decisions": [],
        "open_questions": []
    })
    n = generate_notes(transcript, FakeOllamaClient(responses=[answer]), "fake-model")
    assert len(n.open_questions) == 0

def test_unanswered_question_added():
    """Test that unanswered questions are added to open_questions."""
    transcript = """
    Ana: Is the room booked?
    Ben: I don't know.
    """
    answer = json.dumps({
        "summary": "Room booking status unknown.",
        "action_items": [],
        "decisions": [],
        "open_questions": []
    })
    n = generate_notes(transcript, FakeOllamaClient(responses=[answer]), "fake-model")
    assert len(n.open_questions) == 1
    assert "room booked" in n.open_questions[0].text.lower()
