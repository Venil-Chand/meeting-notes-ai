import requests
from meeting_notes.ollama_client import OllamaClient, OllamaUnavailable


class Resp:
    status_code = 200
    def json(self):
        return {"models": [{"name": "m:1"}]}
    def raise_for_status(self):
        pass


class Flaky:
    def __init__(self, fails):
        self.fails, self.calls = fails, 0

    def get(self, url, **kw):
        self.calls += 1
        if self.calls <= self.fails:
            raise requests.ConnectionError("refused")
        return Resp()


def test_retry_on_connection_error():
    slept, s = [], Flaky(1)
    assert OllamaClient(session=s, sleep=slept.append).list_models() == ["m:1"] and s.calls == 2 and slept == [1]


def test_exhaust_retries_raises_unavailable():
    try:
        OllamaClient(session=Flaky(5), sleep=lambda x: None).list_models()
    except OllamaUnavailable:
        pass
    else:
        raise AssertionError("expected OllamaUnavailable")
