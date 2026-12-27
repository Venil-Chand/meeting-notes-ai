import os
import subprocess
import sys

import pytest

from meeting_notes.models import MeetingNotes
from meeting_notes.samples import SAMPLES
from meeting_notes.ollama_client import OllamaClient
from meeting_notes.pipeline import generate_notes


@pytest.mark.ollama
def test_real_generation_ollama():
    """Integration test: verify a real generation against Ollama."""
    model = os.environ.get("OLLAMA_MODEL")
    if not model:
        pytest.skip("OLLAMA_MODEL is not set; skipping real integration test.")

    transcript = SAMPLES["Pricing check-in"]
    client = OllamaClient(timeout=600)
    
    notes = generate_notes(transcript, client, model)
    assert isinstance(notes, MeetingNotes)


if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "pytest", "-v", __file__], check=True)
