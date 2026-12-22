def test_t0131_04():
    from meeting_notes.questions import answered_later
    t = ("Alex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?\n"
         "Alex: Good point.\nPriya: Which venue do we book?\nSam: We agreed the venue is the library.\nPriya: Can we afford new laptops?")
    assert answered_later("Should we move the launch?", t) and answered_later("Which venue do we book?", t)
    assert not answered_later("Who owns the budget review?", t) and not answered_later("Can we afford new laptops?", t)
