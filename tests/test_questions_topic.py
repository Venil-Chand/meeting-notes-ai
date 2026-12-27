from meeting_notes.questions import reconcile_questions
from meeting_notes.models import MeetingNotes


def test_postponed_redesign_already_listed():
    """When a question asks about redesigning the website and another sentence says
    'Let's decide about the redesign after that', only the explicit question should be listed."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: Let's decide about the redesign after that."
    n = MeetingNotes(open_questions=[{"text": "Should we redesign the website?", "quote": "Maybe we should redesign the website."}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Should we redesign the website?"], ("the postponed redesign is listed already", out)


def test_postponed_redesign_not_listed():
    """If nobody listed the question about redesigning, the postponed sentence should be added."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: Let's decide about the redesign after that."
    n = MeetingNotes()
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert len(out) == 1 and "redesign" in out[0], ("nobody listed it, so it is added", out)


def test_another_topic_still_added():
    """A different topic (venue) should still be added even if the first one is postponed."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: Let's decide about the redesign after that.\nSam: Let's decide about the venue next week."
    n = MeetingNotes(open_questions=[{"text": "Should we redesign the website?", "quote": "Maybe we should redesign the website."}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert len(out) == 2 and "venue" in out[1], ("another topic is still added", out)


def test_postponed_topic_with_different_phrasing():
    """Test that different phrasings of the same topic are recognized."""
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: Let's decide about the redesign after that."
    n = MeetingNotes(open_questions=[{"text": "Should we redesign the website?", "quote": "Maybe we should redesign the website."}])
    out = [q.text for q in reconcile_questions(n, t).open_questions]
    assert out == ["Should we redesign the website?"], ("postponed topic with different phrasing", out)
