from meeting_notes.owners import owner_from_quote


def test_owner_from_quote_i_resolves_to_speaker():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("I", "I'll check the pricing page by Friday.", t) == "Priya"


def test_owner_from_quote_unassigned_resolves_to_speaker():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("Unassigned", "I'll check the pricing page by Friday.", t) == "Priya"


def test_owner_from_quote_me_not_in_transcript():
    t = "Alex: Maybe we should redesign the website.\nPriya: Not in the meeting."
    assert owner_from_quote("me", "Not in the meeting.", t) == "Unassigned"


def test_owner_from_quote_alex_stays_alex():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert owner_from_quote("Alex", "I'll check the pricing page by Friday.", t) == "Alex"
