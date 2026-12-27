import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_clean_deadlines_on_every_generation():
    """Test that 'by friday' becomes 'Friday' in the app."""
    t = "Priya: I'll check the pricing page by Friday."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday",
                                                      "quote": "I'll check the pricing page by Friday."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert result.action_items[0].deadline == "Friday"


def test_clean_deadlines_preserves_not_specified():
    """Test that 'Not specified' deadlines are preserved."""
    t = "Priya: I'll check the pricing page."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Not specified",
                                                      "quote": "I'll check the pricing page."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert result.action_items[0].deadline == "Not specified"


def test_clean_deadlines_handles_complex_transcript():
    """Test deadline cleaning with a more complex transcript."""
    t = "Priya: I'll check the pricing page by Friday. John: That's great."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday",
                                                      "quote": "I'll check the pricing page by Friday."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert result.action_items[0].deadline == "Friday"
