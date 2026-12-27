def test_t0206_04():
    from meeting_notes.chunking import chunk_turns
    chunks = chunk_turns([("Alex", "One two three. Four five six. Seven eight nine.")], max_chars=40)
    assert len(chunks) == 2 and all(len(c) == 1 and c[0][0] == "Alex" for c in chunks), chunks
