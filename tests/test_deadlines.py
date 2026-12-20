from meeting_notes.deadlines import normalize_deadline

def test_normalize_deadline():
    assert normalize_deadline("Friday") == "Friday"
    assert normalize_deadline("by Friday") == "Friday"
    assert normalize_deadline("next Friday") == "next Friday"
    assert normalize_deadline("By next Friday") == "next Friday"
    assert normalize_deadline(None) == "Not specified"
    assert normalize_deadline("   ") == "Not specified"
