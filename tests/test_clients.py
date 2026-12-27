import os


from meeting_notes.clients import make_client
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaClient


def test_fake_mode_1():
    """Test that MEETING_NOTES_FAKE_MODEL=1 returns a fake client."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    client = make_client()
    assert isinstance(client, FakeOllamaClient)
    del os.environ["MEETING_NOTES_FAKE_MODEL"]


def test_fake_mode_broken():
    """Test that MEETING_NOTES_FAKE_MODEL=broken returns a broken fake client."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    client = make_client()
    assert isinstance(client, FakeOllamaClient)
    assert client.chat_json("m", "s", "u") == "this is not json"
    del os.environ["MEETING_NOTES_FAKE_MODEL"]


def test_real_mode_with_custom_url():
    """Test that without fake mode and with a custom URL, we get a real OllamaClient."""
    if "MEETING_NOTES_FAKE_MODEL" in os.environ:
        del os.environ["MEETING_NOTES_FAKE_MODEL"]
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:11500/"
    c = make_client(timeout=5)
    assert isinstance(c, OllamaClient)
    assert c.timeout == 5
    assert c.base_url == "http://127.0.0.1:11500"
    del os.environ["MEETING_NOTES_OLLAMA_URL"]


def test_real_mode_with_default_url():
    """Test that without fake mode and without custom URL, we get a real OllamaClient with default URL."""
    if "MEETING_NOTES_FAKE_MODEL" in os.environ:
        del os.environ["MEETING_NOTES_FAKE_MODEL"]
    if "MEETING_NOTES_OLLAMA_URL" in os.environ:
        del os.environ["MEETING_NOTES_OLLAMA_URL"]
    c = make_client(timeout=120)
    assert isinstance(c, OllamaClient)
    assert c.timeout == 120
    assert c.base_url == "http://127.0.0.1:11434"
