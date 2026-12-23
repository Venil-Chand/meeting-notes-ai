import os
import pytest

from meeting_notes.clients import make_client
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaClient


def test_make_client_fake_model_1():
    """When MEETING_NOTES_FAKE_MODEL is '1', return a fake client."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    client = make_client()
    assert isinstance(client, FakeOllamaClient)


def test_make_client_fake_model_broken():
    """When MEETING_NOTES_FAKE_MODEL is 'broken', return a broken fake client."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "broken"
    client = make_client()
    assert isinstance(client, FakeOllamaClient)
    result = client.chat_json("m", "s", "u")
    assert result == "this is not json"


def test_make_client_real():
    """When no fake mode is set, return a real OllamaClient."""
    os.environ.pop("MEETING_NOTES_FAKE_MODEL", None)
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:11500/"
    client = make_client(timeout=5)
    assert isinstance(client, OllamaClient)
    assert client.timeout == 5
    assert client.base_url == "http://127.0.0.1:11500"
    del os.environ["MEETING_NOTES_OLLAMA_URL"]
