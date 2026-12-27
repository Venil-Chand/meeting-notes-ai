from meeting_notes.decisions import classify_statement


def test_cases():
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


def test_precedence_order():
    # Ensure rejection is checked before deferral
    assert classify_statement("We decided against the redesign.") == "rejected"
    # Ensure suggestion is checked before decision
    assert classify_statement("Maybe we should go with this.") == "suggestion"
    # Ensure other falls through correctly
    assert classify_statement("I'll check that later.") == "other"


def test_edge_cases():
    assert classify_statement("") == "other"
    assert classify_statement("Hello world") == "other"
