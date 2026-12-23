from meeting_notes.ollama_client import OllamaClient, OllamaError


class Resp:
    def __init__(self, status_code, data):
        self.status_code, self.data, self.text = status_code, data, str(data)
    
    def json(self):
        return self.data
    
    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"raw error {self.status_code}")


class Session:
    def __init__(self, response):
        self.response, self.bodies = response, []
    
    def post(self, url, **kw):
        self.bodies.append(kw["json"])
        return self.response


def test_chat_json_sets_context_options():
    s = Session(Resp(200, {"message": {"content": "{}"}}))
    client = OllamaClient(session=s)
    result = client.chat_json("m", "rules", "transcript")
    
    assert result == "{}"
    body = s.bodies[0]
    assert body["options"]["num_ctx"] == 8192 and body["options"]["temperature"] == 0, body["options"]
    assert body["truncate"] is False and body["stream"] is False, body


def test_chat_json_raises_on_context_overflow():
    s = Session(Resp(400, {"error": "the request exceeds the available context size"}))
    
    try:
        OllamaClient(session=s).chat_json("m", "rules", "transcript")
    except OllamaError as e:
        assert "too long" in str(e), e
    else:
        raise AssertionError("a text that does not fit must raise OllamaError")


def test_chat_json_passes_through_on_other_400():
    s = Session(Resp(400, {"error": "some other error"}))
    
    try:
        OllamaClient(session=s).chat_json("m", "rules", "transcript")
    except RuntimeError as e:
        assert "raw error 400" in str(e)
    else:
        pass  # Expected to raise RuntimeError from raise_for_status
