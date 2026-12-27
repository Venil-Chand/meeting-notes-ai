import pytest

from meeting_notes.ollama_client import OllamaClient, OllamaError


class Resp:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self.data = data
        self.text = str(data)

    def json(self):
        return self.data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"raw error {self.status_code}")


class Session:
    def __init__(self, response):
        self.response = response
        self.bodies = []

    def post(self, url, **kw):
        self.bodies.append(kw["json"])
        return self.response


def test_chat_json_success():
    s = Session(Resp(200, {"message": {"content": "{}"}}))
    client = OllamaClient(session=s)
    result = client.chat_json("m", "rules", "transcript")
    assert result == "{}"
    body = s.bodies[0]
    assert body["options"]["num_ctx"] == 8192 and body["options"]["temperature"] == 0, body["options"]
    assert body["truncate"] is False and body["stream"] is False, body


def test_chat_json_context_too_long():
    s = Session(Resp(400, {"error": "the request exceeds the available context size"}))
    client = OllamaClient(session=s)
    with pytest.raises(OllamaError) as exc_info:
        client.chat_json("m", "rules", "transcript")
    assert "too long" in str(exc_info.value), exc_info.value


def test_chat_json_model_not_found():
    s = Session(Resp(404, {"error": "model not found"}))
    client = OllamaClient(session=s)
    with pytest.raises(OllamaError) as exc_info:
        client.chat_json("m", "rules", "transcript")
    assert "ollama pull m" in str(exc_info.value), exc_info.value
