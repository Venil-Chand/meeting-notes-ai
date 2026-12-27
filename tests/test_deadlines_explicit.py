from meeting_notes.deadlines import is_explicit_date


def test_is_explicit_date_positive_cases():
    """Test that explicit dates are recognized."""
    assert is_explicit_date("5 February 2027")
    assert is_explicit_date("February 5, 2027")
    assert is_explicit_date("3 March")
    assert is_explicit_date("March 3rd")
    assert is_explicit_date("2027-03-03")


def test_is_explicit_date_negative_cases():
    """Test that relative words and ambiguous dates are not recognized."""
    assert not is_explicit_date("next Friday")
    assert not is_explicit_date("Friday")
    assert not is_explicit_date("March")
    assert not is_explicit_date("end of day")
    assert not is_explicit_date("Not specified")
    assert not is_explicit_date("3/4/2027")


def test_is_explicit_date_case_insensitive():
    """Test that date recognition is case insensitive."""
    assert is_explicit_date("5 february 2027")
    assert is_explicit_date("FEBRUARY 5, 2027")
