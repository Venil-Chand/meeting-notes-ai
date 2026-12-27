from meeting_notes.chunking import chunk_turns


def test_basic_split():
    turns = [("Alex", "a" * 40), ("Priya", "b" * 40), ("Sam", "c" * 40)]
    assert chunk_turns(turns, max_chars=100) == [[("Alex", "a" * 40), ("Priya", "b" * 40)], [("Sam", "c" * 40)]]


def test_large_max_chars():
    turns = [("Alex", "a" * 40), ("Priya", "b" * 40), ("Sam", "c" * 40)]
    assert chunk_turns(turns, max_chars=10_000) == [turns]


def test_empty_input():
    assert chunk_turns([], max_chars=100) == []
