from meeting_notes.quotes import quote_in_transcript, normalize_for_match


def test_quote_in_transcript_basic():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript("I'll check the pricing page by Friday.", t)


def test_quote_in_transcript_with_quotes_and_punctuation():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript('"I\'ll check the pricing page by Friday"', t)


def test_quote_in_transcript_case_insensitive_whitespace_tolerant():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript("i’ll  check the pricing\npage", t)


def test_quote_in_transcript_not_found():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert not quote_in_transcript("I'll redesign the website", t)
