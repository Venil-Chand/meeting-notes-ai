import os
import pytest

from meeting_notes.samples import SAMPLES, sample_names
from meeting_notes.pipeline import generate_notes
from meeting_notes.models import MeetingNotes
from meeting_notes.ollama_client import OllamaClient


pytestmark = pytest.mark.ollama


def test_generate_notes_for_all_samples():
    model = os.environ.get('OLLAMA_MODEL')
    if not model:
        pytest.skip('OLLAMA_MODEL is not set')

    client = OllamaClient(timeout=900)

    for name in sample_names():
        transcript = SAMPLES[name]
        notes = generate_notes(transcript, client, model)
        assert isinstance(notes, MeetingNotes), name
        
        if name == 'Pricing check-in':
            action_items_list = [(a.owner, a.deadline) for a in notes.action_items]
            assert ('Priya', 'Friday') in action_items_list, f"Priya/Friday not found in {name}"
            assert not notes.decisions, f"Decisions should be empty for {name}"
