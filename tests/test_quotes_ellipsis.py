import pytest
from meeting_notes.quotes import quote_in_transcript


def test_ellipsis_parts_match():
    """Test that quotes with ellipsis match when all parts appear in order."""
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    
    # Should match: parts are "I'll check" and "by Friday"
    assert quote_in_transcript("I'll check ... by Friday", t)
    # Should match: parts are "I'll check the pricing page" and "Friday"
    assert quote_in_transcript("I'll check the pricing page … Friday.", t)


def test_ellipsis_parts_order_matters():
    """Test that order of parts matters for ellipsis matching."""
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    
    # Should not match: "by Friday" comes after "I'll check" in transcript, 
    # but quote has them reversed
    assert not quote_in_transcript("by Friday ... I'll check", t)
    
    # Should not match: "Monday" is not in transcript
    assert not quote_in_transcript("I'll check ... by Monday", t)


def test_ellipsis_single_part():
    """Test that single part quotes without ellipsis still work."""
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    
    # Simple substring match should still work
    assert quote_in_transcript("I'll check", t)
    assert quote_in_transcript("by Friday", t)
    assert not quote_in_transcript("not in transcript", t)
