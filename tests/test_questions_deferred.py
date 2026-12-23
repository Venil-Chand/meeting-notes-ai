def test_t0131_r1():
    from meeting_notes.questions import question_label
    t = "Sam: Who owns the budget review?\nAlex: Let's pick this up next week."
    assert question_label("Who owns the budget review?", t) == "(deferred)"
    assert question_label("Who owns the budget review?", "Sam: Who owns the budget review?") == ""
