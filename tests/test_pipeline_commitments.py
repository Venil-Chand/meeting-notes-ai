import json
import pytest
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_adds_missing_commitments():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                                                          "quote": "I'll check the pricing page by Friday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [(a.owner, a.task) for a in n.action_items] == [("Priya", "Check the pricing page"), ("Sam", "Send the slides tomorrow")]


def test_generate_notes_empty_transcript_raises_error():
    from meeting_notes.pipeline import GenerationError
    client = FakeOllamaClient(responses=[])
    with pytest.raises(GenerationError):
        generate_notes("", client, "fake-model")


def test_generate_notes_with_no_action_items_in_response():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    answer = json.dumps({"summary": "s", "action_items": []})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [(a.owner, a.task) for a in n.action_items] == [("Priya", "Check the pricing page by Friday"), ("Sam", "Send the slides tomorrow")]
