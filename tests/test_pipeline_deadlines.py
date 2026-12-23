import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_clean_deadlines_on_generation():
    t = "Priya: I'll check the pricing page by Friday."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday",
                                                      "quote": "I'll check the pricing page by Friday."}]})
    notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert notes.action_items[0].deadline == "Friday"


def test_clean_deadlines_preserves_explicit():
    t = "Priya: I'll check the pricing page by Friday."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                                                      "quote": "I'll check the pricing page by Friday."}]})
    notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert notes.action_items[0].deadline == "Friday"


def test_clean_deadlines_multiple_items():
    t = "Priya: I'll check the pricing page by Friday. John: I'll review it by Monday."
    answer = json.dumps({"summary": "s", "action_items": [
        {"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday", "quote": "I'll check the pricing page by Friday."},
        {"task": "Review it", "owner": "John", "deadline": "by monday", "quote": "I'll review it by Monday."}
    ]})
    notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert notes.action_items[0].deadline == "Friday"
    assert notes.action_items[1].deadline == "Monday"
