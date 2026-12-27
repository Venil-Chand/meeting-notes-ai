from meeting_notes.deadlines import revised_deadline


def test_revised_deadline_make_it_monday():
    t = "Priya: I'll send it by Friday.\nAlex: Can we make it Monday instead?\nPriya: Sure, Monday works."
    assert revised_deadline("Friday", t) == "Monday"


def test_revised_deadline_no_change():
    t = "Priya: I'll send it by Friday."
    assert revised_deadline("Friday", t) == "Friday"


def test_revised_deadline_push_to_next_wednesday():
    t = "Sam: Report by Monday.\nAlex: Let's push it to next Wednesday, please."
    assert revised_deadline("Monday", t) == "next Wednesday"


def test_revised_deadline_multiple_deadlines():
    t3 = "Priya: Pricing by Friday.\nSam: Slides by Monday.\nAlex: Can we make it Tuesday instead?"
    assert revised_deadline("Friday", t3) == "Friday"
    assert revised_deadline("Monday", t3) == "Tuesday"
