from meeting_notes.questions import answered_later

def test_answered_later_budget():
    t = "Mia: What is the budget for this project?\nTom: We have 50,000 dollars.\n"
    assert answered_later("What is the budget for this project?", t) is True

def test_answered_later_start_day():
    t = "Liam: And when will we start?\nTom: On Monday.\n"
    assert answered_later("And when will we start?", t) is True

def test_answered_later_chairs_not_answered():
    t = "Mia: How many chairs do we need?\nTom: Maybe 20, maybe 30.\n"
    assert answered_later("How many chairs do we need?", t) is False

def test_answered_later_ana_join_not_answered():
    t = "Liam: When can Ana join us?\nTom: I don't know yet, 3 people asked her.\n"
    assert answered_later("When can Ana join us?", t) is False
