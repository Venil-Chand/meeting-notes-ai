def test_t0210_12():
    from meeting_notes.questions import reconcile_questions
    from meeting_notes.models import MeetingNotes
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet. It depends on the hosting costs.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.\nSam: Who owns the budget review?")
    n = MeetingNotes(open_questions=[{"text": "Whether the old server will be kept", "quote": "I don't know yet. It depends on the hosting costs."}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Whether the old server will be kept", "Should we invite the sales team?", "Who owns the budget review?"]
