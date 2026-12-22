def test_t0130_02():
    from meeting_notes.quotes import quote_in_transcript
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript("I'll check the pricing page by Friday.", t)
    assert quote_in_transcript('"I\'ll check the pricing page by Friday"', t)
    assert quote_in_transcript("i’ll  check the pricing\npage", t)
    assert not quote_in_transcript("I'll redesign the website", t)
    assert not quote_in_transcript("", t) and not quote_in_transcript(" . ", t)
