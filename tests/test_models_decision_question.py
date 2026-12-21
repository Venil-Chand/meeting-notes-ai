import pydantic
from meeting_notes.models import Decision, OpenQuestion


def test_decision_text_strip_and_quote():
    d = Decision(text=" Launch on Tuesday ", quote="We'll launch on Tuesday.")
    assert (d.text, d.quote) == ("Launch on Tuesday", "We'll launch on Tuesday.")


def test_open_question_defaults_and_none():
    o1 = OpenQuestion(text="Redesign the website?")
    assert o1.quote == ""
    o2 = OpenQuestion(text="x", quote=None)
    assert o2.quote == ""


def test_decision_blank_text_raises():
    try:
        Decision(text="  ")
    except pydantic.ValidationError:
        pass
    else:
        raise AssertionError("Decision")


def test_open_question_blank_text_raises():
    try:
        OpenQuestion(text="  ")
    except pydantic.ValidationError:
        pass
    else:
        raise AssertionError("OpenQuestion")
