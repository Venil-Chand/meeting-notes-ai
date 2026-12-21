from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.pipeline import generate_notes
from meeting_notes.samples import SAMPLES


def test_generate_notes_returns_meeting_notes():
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    assert isinstance(notes, MeetingNotes)


def test_generate_notes_extracted_action_item_owner_and_deadline():
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]


def test_generate_notes_passes_model_and_transcript_to_client():
    client = FakeOllamaClient()
    generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    model, system, user = client.calls[0]
    assert model == "fake-model" and "Priya" in user


def test_generate_notes_handles_empty_transcript():
    client = FakeOllamaClient()
    notes = generate_notes("", client, "fake-model")
    assert isinstance(notes, MeetingNotes)
