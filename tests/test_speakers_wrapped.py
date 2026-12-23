import pytest
from meeting_notes.speakers import split_turns


def test_wrapped_lines_simple():
    t = 'Alex: "Maybe we should redesign the website."\nand the FAQ too.'
    turns = split_turns(t)
    assert len(turns) == 1
    assert turns[0][0] == "Alex"
    assert turns[0][1] == '"Maybe we should redesign the website." and the FAQ too.'


def test_wrapped_lines_multiple():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nand the FAQ too.\n\nAlex: "Let\'s decide about the redesign after that."'
    turns = split_turns(t)
    assert [s for s, _ in turns] == ["Alex", "Priya", "Alex"]
    assert turns[1][1] == '"I\'ll check the pricing page by Friday." and the FAQ too.'


def test_wrapped_lines_with_empty_lines():
    t = 'Alex: "Hello"\n\nand there.\n\nPriya: "Hi"'
    turns = split_turns(t)
    assert len(turns) == 2
    assert turns[0][0] == "Alex"
    assert turns[0][1] == '"Hello" and there.'
    assert turns[1][0] == "Priya"
    assert turns[1][1] == '"Hi"'
