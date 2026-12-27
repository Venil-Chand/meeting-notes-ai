import json
import pytest

from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.pipeline import generate_notes
from meeting_notes.samples import SAMPLES


def test_generate_notes_with_fake_model():
    """Test that generate_notes returns a valid MeetingNotes instance with fake model."""
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    assert isinstance(notes, MeetingNotes)
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]
    model, system, user = client.calls[0]
    assert model == "fake-model" and "Priya" in user


def test_generate_notes_with_broken_client():
    """Test that generate_notes raises GenerationError when the client returns invalid JSON."""
    client = FakeOllamaClient(responses=["bad"] * 5)
    
    from meeting_notes.pipeline import GenerationError
    with pytest.raises(GenerationError):
        generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")


def test_generate_notes_with_custom_responses():
    """Test that generate_notes uses custom responses from the client."""
    custom_response = json.dumps({
        "summary": "Custom summary",
        "decisions": [],
        "action_items": [],
        "open_questions": []
    })
    client = FakeOllamaClient(responses=[custom_response])
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    assert isinstance(notes, MeetingNotes)
    assert notes.summary == "Custom summary"
