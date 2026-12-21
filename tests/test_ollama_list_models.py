from meeting_notes.ollama_client import OllamaClient


class Resp:
    status_code = 200

    def json(self):
        return {"models": [{"name": "qwen2.5:7b"}, {"name": "gemma4:e4b"}]}

    def raise_for_status(self):
        pass


class Session:
    def __init__(self):
        self.calls = []

    def get(self, url, **kw):
        self.calls.append((url, kw))
        return Resp()


def test_list_models_sorts_names():
    s = Session()
    assert OllamaClient(session=s, timeout=7).list_models() == ["gemma4:e4b", "qwen2.5:7b"]


def test_list_models_sends_correct_request():
    s = Session()
    OllamaClient(session=s, timeout=7).list_models()
    assert s.calls[0] == ("http://127.0.0.1:11434/api/tags", {"timeout": 7})


def test_list_models_uses_custom_timeout():
    s = Session()
    client = OllamaClient(session=s, timeout=99)
    client.list_models()
    assert s.calls[0][1]["timeout"] == 99


def test_list_models_handles_empty_models():
    class RespEmpty:
        status_code = 200

        def json(self):
            return {"models": []}

        def raise_for_status(self):
            pass

    class SessionEmpty:
        def __init__(self):
            self.calls = []

        def get(self, url, **kw):
            self.calls.append((url, kw))
            return RespEmpty()

    s = SessionEmpty()
    assert OllamaClient(session=s).list_models() == []
