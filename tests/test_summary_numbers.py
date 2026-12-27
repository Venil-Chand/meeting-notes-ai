def test_t0125_01():
    from meeting_notes.summary_checks import unsupported_numbers
    t = "Alex: The budget is $4,500 and we have 3 weeks.\nPriya: Conversion is 2.5% today."
    assert unsupported_numbers("Budget $4,500, 3 weeks, conversion 2.5%.", t) == []
    assert unsupported_numbers("Budget $5,000 over 3 weeks; 40% growth.", t) == ["5,000", "40"]
    assert unsupported_numbers("No figures here.", t) == []
