from meeting_notes.summary_checks import overstated


def test_overstated_with_confirmed_decision():
    t = "Mia: We could also rent a second table, but it costs 80 dollars.\nAlex: Let's keep it simple. We agreed to take one table only."
    s = "They decided to take one table for the event."
    assert overstated(s, t) == [], ("the team confirmed one table, so this sentence is right", overstated(s, t))


def test_overstated_with_partial_confirmation():
    s = "The team agreed to redesign the website."
    u = "Alex: Maybe we should redesign the website.\nPriya: We agreed to check the pricing page."
    assert overstated(s, u) == [s], ("only the pricing page was confirmed, not the website", overstated(s, u))


def test_overstated_with_no_confirmation():
    s = "The team agreed to redesign the website."
    assert overstated(s, "Alex: Maybe we should redesign the website.") == [s], "nothing was confirmed"
