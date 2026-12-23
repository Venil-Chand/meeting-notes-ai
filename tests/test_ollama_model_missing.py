import requests
from meeting_notes.ollama_client import OllamaClient, ModelNotFound, OllamaError, OllamaUnavailable


class Resp:
    status_code = 404
    def json(self): return {"error": "model 'tiny' not found"}
    def raise_for_status(self): raise requests.HTTPError("404", response=self)


class Session:
    def post(self, url, **kw): return Resp()


def test_model_not_found_404():
    assert issubclass(ModelNotFound, OllamaError)
    try:
        OllamaClient(session=Session()).chat_json("tiny", "s", "u")
    except ModelNotFound as e:
        assert "ollama pull tiny" in str(e)
    else:
        raise AssertionError("expected ModelNotFound")


class Down:
    def post(self, url, **kw): raise requests.ConnectionError("refused")


def test_connection_error_raises_unavailable():
    try:
        OllamaClient(session=Down()).chat_json("tiny", "s", "u")
    except OllamaUnavailable:
        pass
    else:
        raise AssertionError("expected OllamaUnavailable")
