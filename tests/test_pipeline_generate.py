from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.samples import SAMPLES


def test_generate_notes_with_fake_client():
    client = FakeOllamaClient()
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    assert isinstance(notes, dict) or hasattr(notes, 'action_items')
    action_items = notes.get('action_items', []) if isinstance(notes, dict) else notes.action_items
    assert [(a.owner, a.deadline) for a in action_items] == [("Priya", "Friday")]
    
    model, system, user = client.calls[0]
    assert model == "fake-model" and "Priya" in user


def test_generate_notes_with_broken_client():
    client = FakeOllamaClient(broken=True)
    try:
        generate_notes("some transcript", client, "fake-model")
        assert False, "Should have raised GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e).lower()


def test_generate_notes_with_custom_responses():
    responses = [
        '{"summary": "Custom summary", "decisions": [], "action_items": [], "open_questions": []}'
    ]
    client = FakeOllamaClient(responses=responses)
    notes = generate_notes("some transcript", client, "fake-model")
    
    assert isinstance(notes, dict) or hasattr(notes, 'summary')
    if isinstance(notes, dict):
        assert notes['summary'] == "Custom summary"
    else:
        assert notes.summary == "Custom summary"
