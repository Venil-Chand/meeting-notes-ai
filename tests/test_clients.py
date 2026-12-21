import os
from meeting_notes.clients import make_client
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaClient


def test_fake_model_1():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    client = make_client()
    assert isinstance(client, FakeOllamaClient)


def test_fake_model_broken():
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    client = make_client()
    assert client.chat_json("m", "s", "u") == "this is not json"


def test_real_client_with_url():
    del os.environ["MEETING_NOTES_FAKE_MODEL"]
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:11500/"
    c = make_client(timeout=5)
    assert isinstance(c, OllamaClient)
    assert c.timeout == 5
    assert c.base_url == "http://127.0.0.1:11500"


def test_real_client_with_default_url():
    if "MEETING_NOTES_FAKE_MODEL" in os.environ:
        del os.environ["MEETING_NOTES_FAKE_MODEL"]
    if "MEETING_NOTES_OLLAMA_URL" in os.environ:
        del os.environ["MEETING_NOTES_OLLAMA_URL"]
    c = make_client(timeout=120)
    assert isinstance(c, OllamaClient)
    assert c.timeout == 120
    assert c.base_url == "http://127.0.0.1:11434"
