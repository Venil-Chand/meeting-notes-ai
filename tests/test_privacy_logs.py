def test_t0208_01():
    import logging
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    records = []
    class H(logging.Handler):
        def emit(self, r): records.append(r.getMessage())
    h = H(level=logging.DEBUG); root = logging.getLogger(); root.addHandler(h); root.setLevel(logging.DEBUG)
    secret = "Zanzibar-quarterly-acquisition-codeword"
    generate_notes(f"Priya: I'll check the pricing page by Friday. {secret}", FakeOllamaClient(), "fake-model")
    root.removeHandler(h)
    assert any("characters" in m for m in records), records
    assert not any(secret in m or "pricing page" in m for m in records), records
