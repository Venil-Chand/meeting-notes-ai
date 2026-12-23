def test_t0207_07():
    from meeting_notes.pipeline import generate_notes, GenerationError
    from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON
    t = "Alex: We talked about the roadmap in detail today.\n" * 400 + "Priya: I'll check the pricing page by Friday.\n"
    n = generate_notes(t, FakeOllamaClient(responses=["bad", "bad"] + [FAKE_NOTES_JSON] * 50), "fake-model")
    assert any(w.startswith("Part 1 of ") and "could not be processed" in w for w in n.warnings) and n.action_items
    try:
        generate_notes(t, FakeOllamaClient(responses=["bad"] * 200), "fake-model")
    except GenerationError:
        pass
    else:
        raise AssertionError("expected GenerationError")
