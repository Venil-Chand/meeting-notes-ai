from meeting_notes.decisions import classify_statement


def test_classification_cases():
    cases = {
        "Maybe we should redesign the website.": "suggestion",
        "What if we moved the launch?": "suggestion",
        "Let's decide about the redesign after that.": "deferred",
        "We'll revisit pricing next week.": "deferred",
        "We agreed to launch on Tuesday.": "decision",
        "Decision: we keep the current price.": "decision",
        "Let's go with the blue logo.": "decision",
        "We decided against the redesign.": "rejected",
        "Let's not change the logo.": "rejected",
        "I'll check the pricing page by Friday.": "other"
    }
    for text, expected in cases.items():
        assert classify_statement(text) == expected, (text, classify_statement(text))


def test_classification_precedence():
    # Test that rejection takes precedence over suggestion if both match
    text = "Let's not change the logo."
    assert classify_statement(text) == 'rejected'

    # Test that deferral takes precedence over decision if both match
    text = "Let's decide about the redesign after that."
    assert classify_statement(text) == 'deferred'


def test_classification_other():
    text = "I'll check the pricing page by Friday."
    assert classify_statement(text) == 'other'
