from meeting_notes.quotes import normalize_for_match


def test_normalizes_curly_apostrophes():
    """Test that curly apostrophes are converted to straight ones."""
    assert normalize_for_match("I'll") == "i'll"
    assert normalize_for_match("It's") == "it's"


def test_normalizes_curly_quotes_and_dashes():
    """Test that curly quotes and dashes are converted correctly."""
    result = normalize_for_match("  I’ll  “Check”\n—now ")
    expected = 'i\'ll "check" -now'
    assert result == expected


def test_normalizes_en_em_dashes():
    """Test that en-dash and em-dash are converted to hyphen."""
    assert normalize_for_match("A – B") == "a - b"
    assert normalize_for_match("") == ""
