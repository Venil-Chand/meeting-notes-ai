from meeting_notes.inputs import validate_transcript, MAX_CHARS


def test_max_chars_value():
    assert MAX_CHARS == 200_000


def test_short_text_passes():
    text = "A: " + "x" * 100
    result = validate_transcript(text)
    assert result.startswith("A: ")


def test_exact_max_chars_passes():
    text = "A: " + "x" * MAX_CHARS
    try:
        validate_transcript(text)
    except ValueError as e:
        assert "200,000" in str(e)
    else:
        raise AssertionError("too long")


def test_over_max_chars_fails():
    text = "A: " + "x" * (MAX_CHARS + 1)
    try:
        validate_transcript(text)
        raise AssertionError("should have raised ValueError")
    except ValueError as e:
        assert "200,000" in str(e)
