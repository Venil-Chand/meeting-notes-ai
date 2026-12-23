from unittest.mock import MagicMock
import pytest

from meeting_notes.ollama_client import OllamaClient


class Resp:
    status_code = 200
    def json(self):
        return {"message": {"role": "assistant", "content": '{"summary": "ok"}'}}
    def raise_for_status(self):
        pass


class Session:
    def __init__(self):
        self.calls = []

    def post(self, url, **kw):
        self.calls.append((url, kw))
        return Resp()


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
    assert body["think"] is False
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


def test_chat_json_default_timeout():
    s = Session()
    client = OllamaClient(session=s)  # default timeout=120
    client.chat_json("m", "s", "u")
    
    url, kw = s.calls[0]
    assert kw["timeout"] == 120
