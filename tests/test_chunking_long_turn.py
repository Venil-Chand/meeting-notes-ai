from meeting_notes.chunking import split_long_turn


def test_split_long_turn_basic():
    result = split_long_turn("Alex", "One two three. Four five six. Seven eight nine.", max_chars=40)
    assert result == [("Alex", "One two three. Four five six."), ("Alex", "Seven eight nine.")]


def test_split_long_turn_short():
    result = split_long_turn("Alex", "Short.", max_chars=40)
    assert result == [("Alex", "Short.")]


def test_split_long_turn_single_sentence_over_limit():
    result = split_long_turn("Alex", "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty.", max_chars=10)
    # Each sentence is its own piece since it's over the limit alone
    assert len(result) == 1
    assert result[0][0] == "Alex"
    assert result[0][1] == "One two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty."


def test_split_long_turn_empty_text():
    result = split_long_turn("Alex", "", max_chars=40)
    assert result == []
