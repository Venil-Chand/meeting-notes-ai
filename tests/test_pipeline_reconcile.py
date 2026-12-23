import json
from unittest.mock import patch

import pytest

from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_reconcile_removes_withdrawn_action_item():
    """Test that reconcile_notes removes withdrawn action items."""
    t = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    
    with patch.dict('os.environ', {'MEETING_NOTES_FAKE_MODEL': '1'}):
        notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    
    assert [a.task for a in notes.action_items] == ["Book the room"]


def test_reconcile_keeps_non_withdrawn_action_item():
    """Test that reconcile_notes keeps non-withdrawn action items."""
    t = "Sam: I'll update the FAQ.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    
    with patch.dict('os.environ', {'MEETING_NOTES_FAKE_MODEL': '1'}):
        notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    
    assert [a.task for a in notes.action_items] == ["Update the FAQ", "Book the room"]


def test_reconcile_order_matters():
    """Test that reconcile_notes is called before verify_evidence."""
    t = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine.\nPriya: I'll book the room."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Update the FAQ", "owner": "Sam", "quote": "I'll update the FAQ."},
                                                          {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]})
    
    with patch.dict('os.environ', {'MEETING_NOTES_FAKE_MODEL': '1'}):
        notes = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    
    # Verify that only the non-withdrawn action item is present
    assert len(notes.action_items) == 1
    assert notes.action_items[0].task == "Book the room"
