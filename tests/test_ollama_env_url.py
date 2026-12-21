import os
from meeting_notes.ollama_client import base_url_from_env, DEFAULT_URL


def test_base_url_default_when_unset():
    os.environ.pop("MEETING_NOTES_OLLAMA_URL", None)
    assert base_url_from_env() == DEFAULT_URL


def test_base_url_strips_trailing_slash():
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://127.0.0.1:11500/"
    assert base_url_from_env() == "http://127.0.0.1:11500"


def test_base_url_keeps_custom_port():
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://localhost:9999"
    assert base_url_from_env() == "http://localhost:9999"


def test_base_url_removes_multiple_trailing_slashes():
    os.environ["MEETING_NOTES_OLLAMA_URL"] = "http://example.com///"
    assert base_url_from_env() == "http://example.com"
