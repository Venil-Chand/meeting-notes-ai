import pydantic
import pytest
from meeting_notes.models import Decision, OpenQuestion


def test_decision_strips_text_and_quote():
    d = Decision(text=" Launch on Tuesday ", quote="We'll launch on Tuesday.")
    assert (d.text, d.quote) == ("Launch on Tuesday", "We'll launch on Tuesday.")


def test_open_question_defaults_and_none_handling():
    o1 = OpenQuestion(text="Redesign the website?")
    assert o1.quote == ""
    
    o2 = OpenQuestion(text="x", quote=None)
    assert o2.quote == ""


def test_text_rejects_blank():
    for cls in (Decision, OpenQuestion):
        with pytest.raises(pydantic.ValidationError):
            cls(text="  ")
