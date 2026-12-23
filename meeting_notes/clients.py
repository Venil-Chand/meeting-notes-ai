import os

from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaClient, DEFAULT_URL


def make_client(timeout: int = 120) -> OllamaClient | FakeOllamaClient:
    """Create a client for the Ollama API or a fake one for tests."""
    fake_mode = os.environ.get("MEETING_NOTES_FAKE_MODEL")

    if fake_mode == "1":
        return FakeOllamaClient()
    elif fake_mode == "broken":
        return FakeOllamaClient(broken=True)

    base_url = os.environ.get("MEETING_NOTES_OLLAMA_URL", DEFAULT_URL)
    return OllamaClient(base_url=base_url, timeout=timeout)
