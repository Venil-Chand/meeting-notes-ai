from meeting_notes.summary_checks import unknown_names


def test_known_name_not_flagged():
    """A name mentioned in the transcript should not be flagged."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Priya will check the pricing page by Friday.", t) == []


def test_unknown_name_flagged():
    """A name not in the transcript should be flagged."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Priya and Jordan agreed with Alex on Monday.", t) == ["Jordan", "Monday"]


def test_common_words_not_flagged():
    """Common words like 'team' or 'pricing' should not be flagged."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("The team met. Pricing was discussed.", t) == []


def test_case_insensitive_comparison():
    """Comparison should be case-insensitive."""
    t = "alex said hello to priya."
    assert unknown_names("Alex and Priya attended.", t) == []
