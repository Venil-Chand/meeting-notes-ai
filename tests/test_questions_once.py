import pytest
from meeting_notes.questions import reconcile_questions
from meeting_notes.models import MeetingNotes


def test_t0131_10():
    from meeting_notes.questions import reconcile_questions
    from meeting_notes.models import MeetingNotes
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet.\nAna: One more thing, should we invite the sales team?\nMia: Not sure yet.\n"
         "Alex: Monday still?\nOmar: How is the login page?\nLena: Nearly done, two messages are missing.\nSam: Who owns the budget review?")
    n = MeetingNotes(open_questions=[{"text": "Do we keep the old server?", "quote": "What about the old server, do we keep it?"},
                                     {"text": "Should the sales team be invited?", "quote": "should we invite the sales team?"}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Do we keep the old server?", "Should the sales team be invited?", "Who owns the budget review?"], out
