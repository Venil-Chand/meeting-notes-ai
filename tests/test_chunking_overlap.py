from meeting_notes.chunking import chunk_turns


def test_chunk_turns_with_overlap():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    result = [[s for s, _ in c] for c in chunk_turns(turns, max_chars=100, overlap=1)]
    assert result == [["A", "B"], ["B", "C"], ["C", "D"]]


def test_chunk_turns_without_overlap():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    result = chunk_turns(turns, max_chars=100)
    assert result == [turns[:2], turns[2:]]


def test_chunk_turns_with_zero_overlap():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    result = chunk_turns(turns, max_chars=100, overlap=0)
    assert result == [turns[:2], turns[2:]]
