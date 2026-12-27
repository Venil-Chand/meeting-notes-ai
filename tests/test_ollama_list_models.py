from meeting_notes.ollama_client import OllamaClient
import pytest


class Resp:
    status_code = 200
    def json(self): return {"models": [{"name": "qwen2.5:7b"}, {"name": "gemma4:e4b"}]}
    def raise_for_status(self): pass


class Session:
    def __init__(self): self.calls = []
    def get(self, url, **kw): self.calls.append((url, kw)); return Resp()


def test_list_models_sorts_and_calls_api():
    s = Session()
    client = OllamaClient(session=s, timeout=7)
    assert client.list_models() == ["gemma4:e4b", "qwen2.5:7b"]
    assert s.calls[0] == ("http://127.0.0.1:11434/api/tags", {"timeout": 7})


def test_list_models_raises_on_error():
    class BadResp:
        status_code = 404
        def raise_for_status(self): raise RuntimeError("Not found")
        def json(self): return {}

    class BadSession:
        def get(self, url, **kw): return BadResp()

    client = OllamaClient(session=BadSession(), timeout=7)
    with pytest.raises(RuntimeError):
        client.list_models()
