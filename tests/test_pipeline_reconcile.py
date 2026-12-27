import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_reconcile_removes_withdrawn_action_item():
    """Test that reconcile_notes removes withdrawn action items."""
    t = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [a.task for a in result.action_items] == ["Book the room"]


def test_reconcile_removes_withdrawn_action_item_complex():
    """Test that reconcile_notes removes withdrawn action items with more complex transcript."""
    t = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine. Priya will take over the documentation instead.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [a.task for a in result.action_items] == ["Book the room"]


def test_reconcile_removes_withdrawn_action_item_scratch_that():
    """Test that reconcile_notes removes withdrawn action items with 'scratch that'."""
    t = "Sam: I'll update the FAQ.\nAlex: Scratch that, never mind the FAQ. Priya will take over the documentation instead.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    result = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [a.task for a in result.action_items] == ["Book the room"]
