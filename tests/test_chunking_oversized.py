from meeting_notes.chunking import chunk_turns


def test_chunk_turns_splits_long_turn():
    """chunk_turns splits any turn larger than max_chars with split_long_turn before chunking."""
    chunks = chunk_turns([("Alex", "One two three. Four five six. Seven eight nine.")], max_chars=40)
    assert len(chunks) == 2 and all(len(c) == 1 and c[0][0] == "Alex" for c in chunks), chunks


def test_chunk_turns_handles_short_turns():
    """chunk_turns keeps short turns intact."""
    chunks = chunk_turns([("Alex", "Short.")], max_chars=40)
    assert len(chunks) == 1 and len(chunks[0]) == 1 and chunks[0][0] == ("Alex", "Short.")


def test_chunk_turns_handles_multiple_turns():
    """chunk_turns handles multiple turns correctly."""
    chunks = chunk_turns([("Alex", "One."), ("Bob", "Two.")], max_chars=40)
    assert len(chunks) == 1 and len(chunks[0]) == 2
