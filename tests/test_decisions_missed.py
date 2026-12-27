def test_t0210_15():
    from meeting_notes.decisions import missed_decisions
    from meeting_notes.models import MeetingNotes
    t = ("Alex: We agreed to use the blue logo.\nKim: Right. And we stick with Acme for hosting.\nAlex: Should we keep the phone line?\nKim: I agreed to help Sam with the move. The plan we agreed on last week is long.\n"
         "Alex: The short menu, that's settled. Good, Tuesday it is.")
    none = missed_decisions(MeetingNotes(), t)
    assert none == ["We agreed to use the blue logo.", "And we stick with Acme for hosting.", "The short menu, that's settled."], none
    notes = MeetingNotes(decisions=[{"text": "Use the blue logo", "quote": ""}, {"text": "The new menu is the short one", "quote": "The short menu, that's settled."}, {"text": "Launch day", "quote": "Good, Tuesday it is."}])
    assert missed_decisions(notes, t) == ["And we stick with Acme for hosting."]
    assert missed_decisions(MeetingNotes(), "Ann: That's settled.\nBen: If Birch is cheaper, we'll go with them.\nAnn: We keep losing customers.") == []
    assert missed_decisions(MeetingNotes(), "") == []
