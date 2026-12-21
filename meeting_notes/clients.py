import os

from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaClient, DEFAULT_URL


def make_client(timeout=120):
    """Create an Ollama client based on environment variables."""
    fake_mode = os.environ.get("MEETING_NOTES_FAKE_MODEL")
    
    if fake_mode == "broken":
        return FakeOllamaClient(broken=True)
    elif fake_mode == "1":
        return FakeOllamaClient()
    
    base_url = os.environ.get("MEETING_NOTES_OLLAMA_URL", DEFAULT_URL)
    return OllamaClient(base_url=base_url, timeout=timeout)
