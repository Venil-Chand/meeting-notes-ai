from meeting_notes.deadlines import revised_deadline


def test_basic_revision():
    t = "Priya: I'll send it by Friday.\nAlex: Can we make it Monday instead?\nPriya: Sure, Monday works."
    assert revised_deadline("Friday", t) == "Monday"


def test_no_change_if_no_suggestion():
    assert revised_deadline("Friday", "Priya: I'll send it by Friday.") == "Friday"


def test_push_it_to_next_wednesday():
    t = "Sam: Report by Monday.\nAlex: Let's push it to next Wednesday, please."
    assert revised_deadline("Monday", t) == "next Wednesday"


def test_multiple_deadlines_in_transcript():
    t3 = "Priya: Pricing by Friday.\nSam: Slides by Monday.\nAlex: Can we make it Tuesday instead?"
    assert revised_deadline("Friday", t3) == "Friday" and revised_deadline("Monday", t3) == "Tuesday"
