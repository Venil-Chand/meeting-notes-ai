from meeting_notes.decisions import is_suggestion


def test_is_suggestion_positive():
    assert is_suggestion("Maybe we should redesign the website.")
    assert is_suggestion("What if we moved the launch?")
    assert is_suggestion("How about a blue logo?")
    assert is_suggestion("We could hire a designer.")


def test_is_suggestion_negative():
    assert not is_suggestion("We agreed to launch on Tuesday.")
    assert not is_suggestion("I'll check the pricing page by Friday.")
