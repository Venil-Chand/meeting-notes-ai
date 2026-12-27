from meeting_notes.questions import open_questions_in
from meeting_notes.samples import SAMPLES


def test_open_questions_still_need_to_figure_out():
    """Test that 'still need to figure out' is detected as an open question."""
    t = "Alex: We still need to figure out who owns QA.\nPriya: I'm not sure whether we can afford it.\nSam: Lunch was great."
    result = [q.text for q in open_questions_in(t)]
    assert result == ["We still need to figure out who owns QA.", "I'm not sure whether we can afford it."]


def test_open_questions_decide_about_after():
    """Test that 'decide about ... after' is detected as an open question."""
    t = "Alex: Let's decide about the redesign after that.\nSam: Lunch was great."
    result = [q.text for q in open_questions_in(t)]
    assert result == ["Let's decide about the redesign after that."]


def test_open_questions_decide_on_later():
    """Test that 'decide on ... later' is detected as an open question."""
    t = "Alex: We need to decide on the budget next week.\nSam: Lunch was great."
    result = [q.text for q in open_questions_in(t)]
    assert result == ["We need to decide on the budget next week."]


def test_open_questions_unclear():
    """Test that 'unclear' is detected as an open question."""
    t = "Alex: It's unclear who will lead the project.\nSam: Lunch was great."
    result = [q.text for q in open_questions_in(t)]
    assert result == ["It's unclear who will lead the project."]
