from meeting_notes.labels import looks_like_name
from meeting_notes.speakers import split_turns


def test_looks_like_name_single_word_lowercase():
    assert looks_like_name("alex") is True


def test_looks_like_name_two_words_capitalized():
    assert looks_like_name("Maria van Dam") is True


def test_looks_like_name_not_a_name():
    assert looks_like_name("The first is simple") is False
    assert looks_like_name("10") is False
    assert looks_like_name("Dr. Lee") is True


def test_split_turns_colon_with_name_starts_new_turn():
    t = "Alex: We have two points.\nThe first is simple: we ship on Monday.\nPriya: OK.\nMy question: who tells the customers?\nMaria van Dam: I'll tell them.\nSpeaker 2: Thanks."
    turns = split_turns(t)
    assert [s for s, _ in turns] == ["Alex", "Priya", "Maria van Dam", "Speaker 2"], turns
    assert turns[0][1] == "We have two points. The first is simple: we ship on Monday.", turns[0]
    assert turns[1][1] == "OK. My question: who tells the customers?", turns[1]
