import requests
from meeting_notes.ollama_client import (
    OllamaClient, OllamaError, OllamaUnavailable, OllamaTimeout
)


class Session:
    def __init__(self, exc):
        self.exc = exc

    def get(self, url, **kw):
        raise self.exc


def test_ollama_unavailable_on_connection_error():
    session = Session(requests.ConnectionError("refused"))
    client = OllamaClient("http://127.0.0.1:9", session=session)
    try:
        client.list_models()
        assert False, "expected OllamaUnavailable"
    except OllamaUnavailable as e:
        assert "Ollama" in str(e) and "http://127.0.0.1:9" in str(e)


def test_ollama_timeout_on_timeout_error():
    session = Session(requests.Timeout("slow"))
    client = OllamaClient(session=session)
    try:
        client.list_models()
        assert False, "expected OllamaTimeout"
    except OllamaTimeout as e:
        assert "seconds" in str(e)


def test_ollama_error_hierarchy():
    assert issubclass(OllamaUnavailable, OllamaError)
    assert issubclass(OllamaTimeout, OllamaError)


def test_ollama_default_url_and_timeout():
    client = OllamaClient()
    assert client.base_url == "http://127.0.0.1:11434"
    assert client.timeout == 120
