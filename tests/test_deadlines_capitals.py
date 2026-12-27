from meeting_notes.deadlines import normalize_deadline


def test_capitalises_weekday_names():
    assert normalize_deadline("next friday") == "next Friday"
    assert normalize_deadline("by monday morning") == "Monday morning"
    assert normalize_deadline("wednesday night") == "Wednesday night"


def test_capitalises_month_names():
    assert normalize_deadline("3 march") == "3 March"
    assert normalize_deadline("in january") == "in January"
    assert normalize_deadline("december 25th") == "December 25th"


def test_leaves_other_words_unchanged():
    assert normalize_deadline("tomorrow") == "tomorrow"
    assert normalize_deadline("next week") == "next week"
    assert normalize_deadline("see you later") == "see you later"
