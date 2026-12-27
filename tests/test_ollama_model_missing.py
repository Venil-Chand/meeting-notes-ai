import requests
from meeting_notes.ollama_client import OllamaClient, ModelNotFound, OllamaError, OllamaUnavailable


class Resp:
    status_code = 404
    def json(self): return {"error": "model 'tiny' not found"}
    def raise_for_status(self): raise requests.HTTPError("404", response=self)


class Session:
    def post(self, url, **kw): return Resp()


def test_chat_json_404_model_not_found():
    assert issubclass(ModelNotFound, OllamaError)
    try:
        OllamaClient(session=Session()).chat_json("tiny", "s", "u")
    except ModelNotFound as e:
        assert "ollama pull tiny" in str(e)
    else:
        raise AssertionError("expected ModelNotFound")


class Down:
    def post(self, url, **kw): raise requests.ConnectionError("refused")


def test_chat_json_connection_error():
    for model in ("tiny", None):
        try:
            OllamaClient(session=Down()).chat_json(model, "s", "u")
        except OllamaUnavailable:
            pass
        else:
            raise AssertionError("expected OllamaUnavailable")


class Refused(Resp):
    status_code = 400
    text = '{"error":"model is required"}'
    def json(self): return {"error": "model is required"}
    def raise_for_status(self): raise requests.HTTPError("400 Client Error: Bad Request", response=self)


class NoModel:
    def post(self, url, **kw): return Refused()


def test_chat_json_no_model():
    try:
        OllamaClient(session=NoModel()).chat_json(None, "s", "u")
    except ModelNotFound as e:
        assert "ollama pull gemma4:e4b" in str(e) and "None" not in str(e), str(e)
    except requests.HTTPError as e:
        raise AssertionError(f"without a model raise ModelNotFound with the command, not: {e}")
    else:
        raise AssertionError("expected ModelNotFound when the model is None")
