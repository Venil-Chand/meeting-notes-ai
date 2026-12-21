from meeting_notes.ollama_client import OllamaClient


class Resp:
    status_code = 200
    def __init__(self, content):
        self.content = content

    def json(self):
        return {"message": {"role": "assistant", "content": self.content}}

    def raise_for_status(self):
        pass


class Session:
    def __init__(self):
        self.calls = []

    def post(self, url, **kw):
        self.calls.append((url, kw))
        return Resp('{"summary": "ok"}')


def test_chat_json_with_schema():
    s = Session()
    client = OllamaClient(session=s, timeout=30)
    result = client.chat_json("gemma4:e4b", "rules", "transcript", schema={"type": "object"})
    assert result == '{"summary": "ok"}'
    url, kw = s.calls[0]
    body = kw["json"]
    assert url == "http://127.0.0.1:11434/api/chat"
    assert kw["timeout"] == 30
    assert body["model"] == "gemma4:e4b"
    assert body["stream"] is False
    assert body["messages"] == [{"role": "system", "content": "rules"}, {"role": "user", "content": "transcript"}]
    assert body["format"] == {"type": "object"}
    assert body["options"]["temperature"] == 0


def test_chat_json_without_schema():
    s = Session()
    client = OllamaClient(session=s)
    client.chat_json("m", "s", "u")
    url, kw = s.calls[0]
    body = kw["json"]
    assert body["format"] == "json"


def test_chat_json_raises_on_error():
    class BadResp:
        status_code = 500

        def json(self):
            return {"error": "oops"}

        def raise_for_status(self):
            raise RuntimeError("bad")

    s = Session()
    s.post = lambda url, **kw: BadResp()
    client = OllamaClient(session=s)
    try:
        client.chat_json("m", "s", "u")
        assert False, "Should have raised"
    except RuntimeError:
        pass


def test_chat_json_timeout_handling():
    import requests
    s = Session()

    def timed_out_post(*args, **kwargs):
        raise requests.Timeout("timed out")

    s.post = timed_out_post
    client = OllamaClient(session=s, timeout=30)
    try:
        client.chat_json("m", "s", "u")
        assert False, "Should have raised"
    except Exception as e:
        assert "timed out" in str(e)
