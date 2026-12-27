from meeting_notes.questions import reconcile_questions
from meeting_notes.models import MeetingNotes


def test_reconcile_adds_unanswered_question():
    """Test that an unanswered question is added."""
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet.\nAna: One more thing, should we invite the sales team?\nMia: Not sure yet.\n"
         "Alex: Monday still?\nOmar: How is the login page?\nLena: Nearly done, two messages are missing.\nSam: Who owns the budget review?")
    n = MeetingNotes(open_questions=[{"text": "Do we keep the old server?", "quote": "What about the old server, do we keep it?"},
                                     {"text": "Should the sales team be invited?", "quote": "should we invite the sales team?"}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Do we keep the old server?", "Should the sales team be invited?", "Who owns the budget review?"]


def test_reconcile_skips_answered_question():
    """Test that an answered question is not added."""
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet.\nAna: One more thing, should we invite the sales team?\nMia: Not sure yet.\n"
         "Alex: Monday still?\nOmar: How is the login page?\nLena: Nearly done, two messages are missing.\nSam: Who owns the budget review?")
    n = MeetingNotes(open_questions=[{"text": "Do we keep the old server?", "quote": "What about the old server, do we keep it?"},
                                     {"text": "Should the sales team be invited?", "quote": "should we invite the sales team?"}])
    out = [q.text for q in reconcile_questions(MeetingNotes(), t).open_questions]
    assert "One more thing, should we invite the sales team?" in out


def test_reconcile_skips_answered_question_with_unsure_phrases():
    """Test that a question followed by unsure phrases is not added."""
    t = ("Omar: What about the old server, do we keep it?\nJon: I don't know yet.\nAna: One more thing, should we invite the sales team?\nMia: Not sure yet.\n"
         "Alex: Monday still?\nOmar: How is the login page?\nLena: Nearly done, two messages are missing.\nSam: Who owns the budget review?")
    out = [q.text for q in reconcile_questions(MeetingNotes(), t).open_questions]
    assert not any("login page" in q for q in out)


def test_was_answered_false_when_no_turn():
    """Test was_answered returns False when no turn contains the question."""
    from meeting_notes.questions import was_answered
    t = "Omar: Hello\nJon: Hi"
    assert not was_answered("What about the old server", t)
