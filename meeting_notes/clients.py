import os

from meeting_notes.ollama_client import DEFAULT_URL, OllamaClient
from meeting_notes.fake_client import FakeOllamaClient


def make_client(timeout=120):
    """Create an Ollama client, choosing between real and fake based on environment."""
    fake_mode = os.environ.get("MEETING_NOTES_FAKE_MODEL", "")

    if fake_mode == "1":
        return FakeOllamaClient()
    elif fake_mode == "broken":
        return FakeOllamaClient(broken=True)

    base_url = os.environ.get("MEETING_NOTES_OLLAMA_URL", DEFAULT_URL)
    return OllamaClient(base_url=base_url, timeout=timeout)
