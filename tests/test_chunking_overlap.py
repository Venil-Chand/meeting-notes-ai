from meeting_notes.chunking import chunk_turns


def test_no_overlap():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    assert chunk_turns(turns, max_chars=100) == [turns[:2], turns[2:]]


def test_with_overlap():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    assert [[s for s, _ in c] for c in chunk_turns(turns, max_chars=100, overlap=1)] == [["A", "B"], ["B", "C"], ["C", "D"]]


def test_overlap_zero():
    turns = [("A", "x" * 40), ("B", "y" * 40), ("C", "z" * 40), ("D", "w" * 40)]
    assert chunk_turns(turns, max_chars=100, overlap=0) == [turns[:2], turns[2:]]
