from meeting_notes.summary_checks import limit_sentences


def test_limit_sentences_basic():
    assert limit_sentences("One. Two! Three? Four. Five. Six. Seven.") == "One. Two! Three? Four. Five."


def test_limit_sentences_single():
    assert limit_sentences("Only one.") == "Only one."


def test_limit_sentences_custom_n():
    assert limit_sentences("A. B. C.", n=2) == "A. B."
