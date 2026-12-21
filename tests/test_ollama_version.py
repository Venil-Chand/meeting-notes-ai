from meeting_notes.ollama_client import OllamaClient


class Resp:
    def json(self):
        return {"version": "0.40.20"}

    def raise_for_status(self):
        pass


class Session:
    def get(self, url, **kw):
        assert url.endswith("/api/version")
        return Resp()


def test_version():
    assert OllamaClient(session=Session()).version() == "0.40.20"
