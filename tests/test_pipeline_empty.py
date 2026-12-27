def test_t0124_05():
    from meeting_notes.pipeline import generate_notes, GenerationError
    from meeting_notes.fake_client import FakeOllamaClient
    c = FakeOllamaClient()
    try:
        generate_notes("   ", c, "fake-model")
    except GenerationError as e:
        assert "empty" in str(e).lower()
    else:
        raise AssertionError("expected GenerationError")
    assert c.calls == []
