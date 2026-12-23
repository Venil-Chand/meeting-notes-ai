import os
import pytest
from meeting_notes.ollama_client import OllamaClient, is_local_url


def test_is_local_url_localhosts():
    for u in ("http://127.0.0.1:11434", "http://localhost:11434", "http://[::1]:11434", "https://127.0.0.2"):
        assert is_local_url(u), f"Expected {u} to be local"


def test_is_local_url_non_locals():
    for u in ("http://192.168.1.5:11434", "http://example.com", "ftp://127.0.0.1", "http://localhost.evil.com"):
        assert not is_local_url(u), f"Expected {u} to be non-local"


def test_ollama_client_remote_blocked():
    os.environ.pop("MEETING_NOTES_ALLOW_REMOTE", None)
    with pytest.raises(ValueError, match="MEETING_NOTES_ALLOW_REMOTE"):
        OllamaClient("http://example.com:11434")
    
    os.environ["MEETING_NOTES_ALLOW_REMOTE"] = "1"
    client = OllamaClient("http://example.com:11434")
    del os.environ["MEETING_NOTES_ALLOW_REMOTE"]
