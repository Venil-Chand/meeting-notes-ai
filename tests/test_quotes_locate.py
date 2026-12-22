from meeting_notes.quotes import quote_line, count_occurrences


def test_quote_line_and_count():
    t = "Alex: Let's start.\nPriya: We ship on Monday.\nSam: Agreed, we ship on Monday."
    
    assert quote_line("We ship on Monday.", t) == 1
    assert count_occurrences("we ship on monday", t) == 2


def test_quote_not_found():
    t = "Alex: Let's start.\nPriya: We ship on Monday.\nSam: Agreed, we ship on Monday."
    
    assert quote_line("Not said", t) is None
    assert count_occurrences("Not said", t) == 0


def test_quote_with_punctuation():
    t = "Alex: Let's start.\nPriya: We ship on Monday!\nSam: Agreed, we ship on Monday."
    
    assert quote_line("We ship on Monday!", t) == 1
    assert count_occurrences("we ship on monday", t) == 2
