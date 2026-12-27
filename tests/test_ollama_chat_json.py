def test_t0123_04():
    from meeting_notes.ollama_client import OllamaClient
    class Resp:
        status_code = 200
        def json(self): return {"message": {"role": "assistant", "content": '{"summary": "ok"}'}}
        def raise_for_status(self): pass
    class Session:
        def __init__(self): self.calls = []
        def post(self, url, **kw): self.calls.append((url, kw)); return Resp()
    s = Session()
    assert OllamaClient(session=s, timeout=30).chat_json("gemma4:e4b", "rules", "transcript", schema={"type": "object"}) == '{"summary": "ok"}'
    url, kw = s.calls[0]
    body = kw["json"]
    assert url == "http://127.0.0.1:11434/api/chat" and kw["timeout"] == 30
    assert body["model"] == "gemma4:e4b" and body["stream"] is False and body["think"] is False
    assert body["messages"] == [{"role": "system", "content": "rules"}, {"role": "user", "content": "transcript"}]
    assert body["format"] == {"type": "object"} and body["options"]["temperature"] == 0
    OllamaClient(session=s).chat_json("m", "s", "u")
    assert s.calls[1][1]["json"]["format"] == "json"
