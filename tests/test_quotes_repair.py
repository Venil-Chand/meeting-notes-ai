import pytest
from meeting_notes.quotes import repair_quote


def test_repair_quote_exact_match():
    """Test that exact matches (after normalization) are found."""
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    result = repair_quote("I will check the pricing page by Friday.", t)
    assert result == "I'll check the pricing page by Friday."


def test_repair_quote_no_match():
    """Test that unrelated quotes return None."""
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    result = repair_quote("We should hire more people.", t)
    assert result is None


def test_repair_quote_with_curly_quotes():
    """Test that curly quotes are handled correctly."""
    t = 'Priya: "I will check the pricing page by Friday."\nAlex: Great, thanks.'
    result = repair_quote('I will check the pricing page by Friday.', t)
    assert result == '"I will check the pricing page by Friday."'


def test_repair_quote_with_dash():
    """Test that en/em dashes are handled correctly."""
    t = "Priya: This is a long-term project.\nAlex: Great."
    result = repair_quote("This is a long term project.", t)
    assert result == "This is a long-term project."


def test_repair_quote_case_insensitive():
    """Test that matching is case-insensitive."""
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    result = repair_quote("I WILL CHECK THE PRICING PAGE BY FRIDAY.", t)
    assert result == "I'll check the pricing page by Friday."


def test_repair_quote_multiple_sentences():
    """Test that only the matching sentence is returned from a multi-sentence turn."""
    t = "Priya: I'll check the pricing page by Friday. Then I'll send you the report.\nAlex: Great, thanks."
    result = repair_quote("I'll check the pricing page by Friday.", t)
    assert result == "I'll check the pricing page by Friday."


def test_repair_quote_none_when_below_threshold():
    """Test that quotes below 90% similarity return None."""
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    # This should not match because it's too different
    result = repair_quote("I will check the pricing page next week.", t)
    assert result is None
