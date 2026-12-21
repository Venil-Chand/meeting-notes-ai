import os
import subprocess
import sys
from typing import Any

import pytest

import meeting_notes.models as models
from meeting_notes.pipeline import generate_notes
from meeting_notes.ollama_client import OllamaClient
from meeting_notes.samples import SAMPLES


@pytest.mark.ollama
def test_integration_generate_with_real_model() -> None:
    """Integration test that runs a real generation against the local Ollama model."""
    model_name = os.environ.get("OLLAMA_MODEL")
    if not model_name:
        pytest.skip("OLLAMA_MODEL environment variable is not set; skipping integration test.")

    transcript = SAMPLES["Pricing check-in"]
    client = OllamaClient(timeout=900)
    notes = generate_notes(transcript, client, model_name)

    assert isinstance(notes, models.MeetingNotes)
