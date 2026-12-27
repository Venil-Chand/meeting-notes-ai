def test_t0131_07():
    from meeting_notes.questions import reconcile_questions
    from meeting_notes.models import MeetingNotes
    t = "Alex: Should we move the launch?\nPriya: Yes, let's move it to May.\nSam: Who owns the budget review?"
    out = reconcile_questions(MeetingNotes(open_questions=[{"text": "Should we move the launch?", "quote": "Should we move the launch?"}]), t)
    assert [q.text for q in out.open_questions] == ["Who owns the budget review?"]
    assert [q.text for q in reconcile_questions(out, t).open_questions] == ["Who owns the budget review?"]
    t = "Omar: What about the old server, do we keep it?\nJon: I don't know yet.\nSam: Who owns the budget review?"
    n = MeetingNotes(open_questions=[{"text": "Do we keep the old server?", "quote": "What about the old server, do we keep it?"}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Do we keep the old server?", "Who owns the budget review?"], ("the found question is compared with the texts and the quotes of the listed ones", out)
