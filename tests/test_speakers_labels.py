import pytest
from meeting_notes.speakers import split_turns, looks_like_name


def test_looks_like_name_single_word_lowercase():
    assert looks_like_name("alex") is True


def test_looks_like_name_two_words_with_capitals():
    assert looks_like_name("Maria van Dam") is True


def test_looks_like_name_colon_not_a_new_speaker():
    t = "Alex: We have two points.\nThe first is simple: we ship on Monday."
    turns = split_turns(t)
    assert len(turns) == 1
    assert turns[0][0] == "Alex"
    assert turns[0][1] == "We have two points. The first is simple: we ship on Monday."


def test_looks_like_name_colon_with_real_speaker():
    t = "Alex: We have two points.\nPriya: OK."
    turns = split_turns(t)
    assert len(turns) == 2
    assert turns[0][0] == "Alex"
    assert turns[1][0] == "Priya"
