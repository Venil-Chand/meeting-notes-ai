from meeting_notes.chunking import split_long_turn


def test_split_long_turn_basic():
    result = split_long_turn("Alex", "One two three. Four five six. Seven eight nine.", max_chars=40)
    assert result == [("Alex", "One two three. Four five six."), ("Alex", "Seven eight nine.")]


def test_split_long_turn_single_sentence():
    result = split_long_turn("Alex", "Short.", max_chars=40)
    assert result == [("Alex", "Short.")]


def test_split_long_turn_empty_text():
    result = split_long_turn("Alex", "", max_chars=40)
    assert result == []
