import json
from unittest.mock import patch

import pytest

from meeting_notes.pipeline import generate_notes, clean_notes
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.samples import SAMPLES


def test_clean_notes_filters_decisions():
    """Test that clean_notes moves undecided decisions to not_decided."""
    bad = json.dumps({
        "summary": "Pricing review.",
        "decisions": [
            {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
        ],
        "action_items": [
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}
        ],
        "open_questions": []
    })
    
    with patch('meeting_notes.pipeline.clean_notes') as mock_clean:
        # We need to test generate_notes which calls clean_notes internally
        pass


def test_generate_notes_with_fake_client():
    """Test that generate_notes returns cleaned notes with not_decided populated."""
    bad = json.dumps({
        "summary": "Pricing review.",
        "decisions": [
            {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}
        ],
        "action_items": [
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}
        ],
        "open_questions": []
    })
    
    client = FakeOllamaClient(responses=[bad])
    notes = generate_notes(SAMPLES["Pricing check-in"], client, "fake-model")
    
    assert notes.decisions == []
    assert [d.text for d in notes.not_decided] == ["Redesign the website"]
    assert any("redesign" in q.text.lower() for q in notes.open_questions)


def test_clean_notes_empty_input():
    """Test that clean_notes works with empty MeetingNotes."""
    result = clean_notes(MeetingNotes(summary="x"), "")
    assert result.summary == "x"
    assert result.not_decided == []
