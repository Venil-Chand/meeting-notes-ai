import os
import pytest
from unittest.mock import patch, MagicMock
from meeting_notes.ollama_client import is_local_url, OllamaClient


def test_is_local_url_positive_cases():
    """Test that is_local_url returns True for local addresses."""
    assert is_local_url("http://127.0.0.1:11434")
    assert is_local_url("http://localhost:11434")
    assert is_local_url("https://[::1]:11434")
    assert is_local_url("https://127.0.0.2")


def test_is_local_url_negative_cases():
    """Test that is_local_url returns False for non-local addresses."""
    assert not is_local_url("http://192.168.1.5:11434")
    assert not is_local_url("http://example.com")
    assert not is_local_url("ftp://127.0.0.1")
    assert not is_local_url("http://localhost.evil.com")
    assert not is_local_url("http://127.evil.com:11434")
    assert not is_local_url("http://127.0.0.1.evil.com")
    assert not is_local_url("http://127.0.0.1@evil.com")
    assert not is_local_url("127.0.0.1:11434")  # Missing scheme
    assert not is_local_url("")  # Empty string


def test_ollama_client_rejects_remote_by_default():
    """Test that OllamaClient raises ValueError for remote URLs without opt-in."""
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError) as exc_info:
            OllamaClient("http://example.com:11434")
        assert "MEETING_NOTES_ALLOW_REMOTE" in str(exc_info.value)


def test_ollama_client_allows_remote_with_opt_in():
    """Test that OllamaClient accepts remote URLs when MEETING_NOTES_ALLOW_REMOTE=1."""
    os.environ["MEETING_NOTES_ALLOW_REMOTE"] = "1"
    try:
        client = OllamaClient("http://example.com:11434")
        assert client.base_url == "http://example.com:11434"
    finally:
        del os.environ["MEETING_NOTES_ALLOW_REMOTE"]
