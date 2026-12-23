import pytest

from meeting_notes.editing import lines_to_questions, items_to_lines_questions
from meeting_notes.models import OpenQuestion


def test_lines_to_questions_single():
    """Test converting a single line to an OpenQuestion."""
    text = "Who owns QA?"
    previous = [OpenQuestion(text="Who owns QA?", quote="Sam: who owns QA?")]
    
    result = lines_to_questions(text, previous)
    
    assert len(result) == 1
    assert result[0].text == "Who owns QA?"
    assert result[0].quote == "Sam: who owns QA?"


def test_lines_to_questions_empty():
    """Test that empty input returns an empty list."""
    text = " "
    previous = []
    
    result = lines_to_questions(text, previous)
    
    assert result == []


def test_lines_to_questions_multiple():
    """Test converting multiple lines to OpenQuestion objects."""
    text = "First question?\nSecond question?"
    previous = [
        OpenQuestion(text="First question?", quote="Speaker: first?"),
        OpenQuestion(text="Second question?", quote="Speaker: second?")
    ]
    
    result = lines_to_questions(text, previous)
    
    assert len(result) == 2
    assert result[0].text == "First question?"
    assert result[0].quote == "Speaker: first?"
    assert result[1].text == "Second question?"
    assert result[1].quote == "Speaker: second?"


def test_lines_to_questions_new_text():
    """Test that new text gets an empty quote."""
    text = "New question?"
    previous = [OpenQuestion(text="Old question?", quote="Old quote")]
    
    result = lines_to_questions(text, previous)
    
    assert len(result) == 1
    assert result[0].text == "New question?"
    assert result[0].quote == ""


def test_items_to_lines_questions():
    """Test converting OpenQuestion objects back to text."""
    items = [
        OpenQuestion(text="First?", quote="Quote 1"),
        OpenQuestion(text="Second?", quote="Quote 2")
    ]
    
    result = items_to_lines_questions(items)
    
    assert result == "First?\nSecond?"


def test_items_to_lines_questions_empty():
    """Test converting empty list to text."""
    items = []
    
    result = items_to_lines_questions(items)
    
    assert result == ""
