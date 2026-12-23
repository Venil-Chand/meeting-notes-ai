from meeting_notes.ollama_client import OllamaClient


class Resp:
    status_code = 200
    def json(self): return {"models": [{"name": "qwen2.5:7b"}, {"name": "gemma4:e4b"}]}
    def raise_for_status(self): pass


class Session:
    def __init__(self): self.calls = []
    def get(self, url, **kw): self.calls.append((url, kw)); return Resp()


def test_list_models_sorts_and_calls():
    s = Session()
    assert OllamaClient(session=s, timeout=7).list_models() == ["gemma4:e4b", "qwen2.5:7b"]
    assert s.calls[0] == ("http://127.0.0.1:11434/api/tags", {"timeout": 7})


def test_list_models_raises_on_error():
    class BadResp:
        status_code = 500
        def raise_for_status(self): raise RuntimeError("bad")
        def json(self): return {}

    class BadSession:
        def __init__(self): self.calls = []
        def get(self, url, **kw): self.calls.append((url, kw)); return BadResp()

    s = BadSession()
    client = OllamaClient(session=s, timeout=7)
    try:
        client.list_models()
        assert False, "Should have raised"
    except RuntimeError:
        pass


def test_list_models_empty_models():
    class Resp:
        status_code = 200
        def json(self): return {"models": []}
        def raise_for_status(self): pass

    class Session:
        def __init__(self): self.calls = []
        def get(self, url, **kw): self.calls.append((url, kw)); return Resp()

    s = Session()
    assert OllamaClient(session=s, timeout=7).list_models() == []
