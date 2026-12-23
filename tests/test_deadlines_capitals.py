def test_t0129_02():
    from meeting_notes.deadlines import normalize_deadline
    assert normalize_deadline("next friday") == "next Friday" and normalize_deadline("by monday morning") == "Monday morning"
    assert normalize_deadline("3 march") == "3 March" and normalize_deadline("tomorrow") == "tomorrow"
