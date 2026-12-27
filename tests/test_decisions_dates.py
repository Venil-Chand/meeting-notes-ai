def test_t0126_10():
    from meeting_notes.decisions import classify_statement
    for t in ("We agreed to launch next week.", "We decided to move the launch until after the holidays.", "Approved: the new prices start next month.",
              "We agreed not to print the report.", "No, we agreed on Monday."):
        assert classify_statement(t) == "decision", f"{t!r} is {classify_statement(t)!r}: the new question for a confirmed decision must stand above if is_deferral(text):"
    for t in ("Let's decide about the redesign after that.", "We agreed to decide about the budget next week.", "We'll revisit pricing next week.",
              "We haven't agreed on the budget yet.", "We have not decided about the venue.", "Nothing was agreed about the colour.", "We never agreed on a date."):
        assert classify_statement(t) == "deferred", (t, classify_statement(t))
    assert classify_statement("We decided against moving the launch to next week.") == "rejected"
