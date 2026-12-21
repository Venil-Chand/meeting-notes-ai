from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.samples import SAMPLES


def test_generate_notes_with_fake_client():
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    from meeting_notes.models import MeetingNotes
    assert isinstance(notes, MeetingNotes)
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]
    model, system, user = client.calls[0]
    assert model == "fake-model" and "Priya" in user


def test_generate_notes_returns_meeting_notes_instance():
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    from meeting_notes.models import MeetingNotes
    assert isinstance(notes, MeetingNotes)
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]


def test_generate_notes_accepts_meeting_notes_instance():
    from meeting_notes.models import MeetingNotes
    
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    assert isinstance(notes, MeetingNotes)
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]
