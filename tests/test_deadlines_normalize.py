from meeting_notes.deadlines import normalize_deadline


def test_simple_relative():
    assert normalize_deadline("Friday") == "Friday"
    assert normalize_deadline("by Friday") == "Friday"


def test_complex_normalization():
    assert normalize_deadline("next Friday") == "next Friday"
    assert normalize_deadline("By next Friday.") == "next Friday"


def test_whitespace_and_punctuation():
    assert normalize_deadline("  end   of day ") == "end of day"
    assert normalize_deadline(None) == "Not specified"
    assert normalize_deadline("   ") == "Not specified"
