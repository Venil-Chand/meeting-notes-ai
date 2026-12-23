import requests
from meeting_notes.ollama_client import (
    OllamaClient,
    OllamaError,
    OllamaUnavailable,
    OllamaTimeout,
)


class Session:
    def __init__(self, exc):
        self.exc = exc

    def get(self, url, **kw):
        raise self.exc


def test_ollama_unavailable_on_connection_error():
    """Test that ConnectionError raises OllamaUnavailable with correct message."""
    try:
        client = OllamaClient("http://127.0.0.1:9", session=Session(requests.ConnectionError("refused")))
        client.list_models()
        assert False, "expected OllamaUnavailable"
    except OllamaUnavailable as e:
        assert "Ollama" in str(e)
        assert "http://127.0.0.1:9" in str(e)


def test_ollama_timeout_on_timeout_error():
    """Test that Timeout raises OllamaTimeout with correct message."""
    try:
        client = OllamaClient(session=Session(requests.Timeout("slow")))
        client.list_models()
        assert False, "expected OllamaTimeout"
    except OllamaTimeout as e:
        assert "seconds" in str(e)


def test_exception_hierarchy():
    """Test that exception classes have correct inheritance."""
    assert issubclass(OllamaUnavailable, OllamaError)
    assert issubclass(OllamaTimeout, OllamaError)
