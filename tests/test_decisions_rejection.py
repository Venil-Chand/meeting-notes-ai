from meeting_notes.decisions import is_rejection


def test_is_rejection_positive_cases():
    positive_texts = [
        "We decided against the redesign.",
        "Let's not change the logo.",
        "We won't ship on Friday.",
        "The vendor was ruled out.",
        "It's a no to the new logo."
    ]
    for text in positive_texts:
        assert is_rejection(text), f"Expected True for: {text!r}"


def test_is_rejection_negative_cases():
    negative_texts = [
        "We agreed to launch on Tuesday.",
        "Maybe later.",
        "We agreed to hire a designer because we have no tools."
    ]
    for text in negative_texts:
        assert not is_rejection(text), f"Expected False for: {text!r}"


def test_is_rejection_case_insensitive():
    texts = [
        "DECIDED AGAINST",
        "LET'S NOT",
        "WE WON'T",
        "REJECTED",
        "RULED OUT",
        "NO TO"
    ]
    for text in texts:
        assert is_rejection(text), f"Expected True for uppercase: {text!r}"
