from meeting_notes.decisions import is_rejection


def test_is_rejection_positive_cases():
    assert is_rejection("We decided against the redesign.")
    assert is_rejection("Let's not change the logo.")
    assert is_rejection("We won't ship on Friday.")
    assert is_rejection("We will not proceed with that feature.")
    assert is_rejection("The vendor was ruled out.")
    assert is_rejection("No to this proposal.")


def test_is_rejection_negative_cases():
    assert not is_rejection("We agreed to launch on Tuesday.")
    assert not is_rejection("Maybe later.")
