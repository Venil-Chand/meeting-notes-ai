from meeting_notes.quotes import repair_quote

def test_repair_quote_exact_match():
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    assert repair_quote("I will check the pricing page by Friday.", t) == "I'll check the pricing page by Friday."

def test_repair_quote_no_match():
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    assert repair_quote("We should hire more people.", t) is None

def test_repair_quote_case_insensitive():
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Great, thanks."
    assert repair_quote("I'LL CHECK THE PRICING PAGE BY FRIDAY.", t) == "I'll check the pricing page by Friday."

def test_repair_quote_with_curly_quotes():
    t = 'Priya: I\'ll check the pricing page by Friday.\nAlex: Great, thanks.'
    assert repair_quote('I\'ll check the pricing page by Friday.', t) == "I'll check the pricing page by Friday."
