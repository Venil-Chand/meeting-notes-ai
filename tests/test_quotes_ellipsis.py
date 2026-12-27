from meeting_notes.quotes import quote_in_transcript


def test_quote_with_ellipsis_standard():
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    assert quote_in_transcript("I'll check ... by Friday", t)


def test_quote_with_ellipsis_unicode():
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    assert quote_in_transcript("I'll check the pricing page … Friday.", t)


def test_quote_order_matters():
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    assert not quote_in_transcript("by Friday ... I'll check", t)


def test_quote_wrong_word_after_ellipsis():
    t = "Priya: I'll check the pricing page and the FAQ by Friday."
    assert not quote_in_transcript("I'll check ... by Monday", t)
