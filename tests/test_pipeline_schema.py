from unittest.mock import patch
import pytest

from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


class Recording(FakeOllamaClient):
    def chat_json(self, model, system, user, schema=None):
        self.schema = schema
        return FAKE_NOTES_JSON


def test_generate_notes_passes_schema():
    """Test that generate_notes passes the MeetingNotes schema to client.chat_json."""
    c = Recording()
    transcript = "Priya: I'll check the pricing page by Friday."
    result = generate_notes(transcript, c, "fake-model")

    assert c.schema["type"] == "object"
    assert "action_items" in c.schema["properties"]


def test_generate_notes_schema_is_model_json_schema():
    """Test that the schema passed is exactly MeetingNotes.model_json_schema()."""
    from meeting_notes.models import MeetingNotes
    
    c = Recording()
    transcript = "Priya: I'll check the pricing page by Friday."
    generate_notes(transcript, c, "fake-model")

    assert c.schema == MeetingNotes.model_json_schema()


def test_generate_notes_schema_has_required_fields():
    """Test that the schema contains expected required fields."""
    from meeting_notes.models import MeetingNotes
    
    c = Recording()
    transcript = "Priya: I'll check the pricing page by Friday."
    generate_notes(transcript, c, "fake-model")

    assert "summary" in c.schema["properties"]
    assert "decisions" in c.schema["properties"]
    assert "action_items" in c.schema["properties"]
    assert "open_questions" in c.schema["properties"]
