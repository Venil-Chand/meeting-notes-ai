from meeting_notes.editing import lines_to_questions, items_to_lines_questions
from meeting_notes.models import OpenQuestion


def test_lines_to_questions_single():
    """Test converting a single open question line."""
    text = "Who owns QA?"
    previous = [OpenQuestion(text="Who owns QA?", quote="Sam: who owns QA?")]
    out = lines_to_questions(text, previous)
    assert [(q.text, q.quote) for q in out] == [("Who owns QA?", "Sam: who owns QA?")]


def test_lines_to_questions_empty():
    """Test converting empty text returns empty list."""
    out = lines_to_questions(" ", [])
    assert out == []


def test_items_to_lines_questions():
    """Test joining OpenQuestion items back to lines."""
    items = [OpenQuestion(text="First?", quote="A: first?"), OpenQuestion(text="Second?", quote="B: second?")]
    result = items_to_lines_questions(items)
    assert result == "First?\nSecond?"


def test_items_to_lines_questions_empty():
    """Test joining empty list returns empty string."""
    assert items_to_lines_questions([]) == ""
