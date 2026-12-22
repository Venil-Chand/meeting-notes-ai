def test_t0129_05():
    from meeting_notes.deadlines import revised_deadline
    t = "Priya: I'll send it by Friday.\nAlex: Can we make it Monday instead?\nPriya: Sure, Monday works."
    assert revised_deadline("Friday", t) == "Monday"
    assert revised_deadline("Friday", "Priya: I'll send it by Friday.") == "Friday"
    assert revised_deadline("Monday", "Sam: Report by Monday.\nAlex: Let's push it to next Wednesday, please.") == "next Wednesday"
    t3 = "Priya: Pricing by Friday.\nSam: Slides by Monday.\nAlex: Can we make it Tuesday instead?"
    assert revised_deadline("Friday", t3) == "Friday" and revised_deadline("Monday", t3) == "Tuesday"
    assert revised_deadline("Not specified", t3) == "Not specified"
