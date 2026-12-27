def test_t0125_04():
    from meeting_notes.summary_checks import hedged_sentences
    
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nSam: I\'m not sure the budget covers it. We might need more time.'
    assert hedged_sentences(t) == ["Maybe we should redesign the website.", "I'm not sure the budget covers it.", "We might need more time."]
    
    assert hedged_sentences("Alex: We ship on Monday.") == []
