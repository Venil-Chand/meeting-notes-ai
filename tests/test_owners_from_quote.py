from meeting_notes.owners import owner_from_quote


def test_owner_from_quote_i():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("I", "I'll check the pricing page by Friday.", t) == "Priya"


def test_owner_from_quote_unassigned():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("Unassigned", "I'll check the pricing page by Friday.", t) == "Priya"


def test_owner_from_quote_not_found():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("me", "Not in the meeting.", t) == "Unassigned"


def test_owner_from_quote_alex():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("Alex", "I'll check the pricing page by Friday.", t) == "Alex"
