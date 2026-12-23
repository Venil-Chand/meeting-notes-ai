from meeting_notes.chunking import chunk_turns


def test_chunk_turns_basic():
    turns = [("Alex", "a" * 40), ("Priya", "b" * 40), ("Sam", "c" * 40)]
    assert chunk_turns(turns, max_chars=100) == [[("Alex", "a" * 40), ("Priya", "b" * 40)], [("Sam", "c" * 40)]]


def test_chunk_turns_large():
    turns = [("Alex", "a" * 40), ("Priya", "b" * 40), ("Sam", "c" * 40)]
    assert chunk_turns(turns, max_chars=10_000) == [turns]


def test_chunk_turns_empty():
    assert chunk_turns([], max_chars=100) == []
