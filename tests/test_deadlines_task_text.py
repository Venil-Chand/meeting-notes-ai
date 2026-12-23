from meeting_notes.deadlines import task_without_deadline


def test_remove_deadline_by_friday():
    assert task_without_deadline("Check the pricing page by Friday", "Friday") == "Check the pricing page"


def test_remove_deadline_tomorrow():
    assert task_without_deadline("Send slides tomorrow", "tomorrow") == "Send slides"


def test_no_match_plan_fridays_party():
    assert task_without_deadline("Plan Friday's party", "Friday") == "Plan Friday's party"


def test_not_specified_unchanged():
    assert task_without_deadline("Book a room", "Not specified") == "Book a room"
