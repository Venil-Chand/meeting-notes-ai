import re
from meeting_notes.decisions import is_deferral


def test_is_deferral_with_after():
    assert is_deferral("Let's decide about the redesign after that.")


def test_is_deferral_with_revisit():
    assert is_deferral("We'll revisit pricing next week.")


def test_is_deferral_with_park_it():
    assert is_deferral("Let's park it for now.")


def test_is_deferral_with_come_back_to():
    assert is_deferral("Come back to this later.")


def test_is_deferral_with_next_meeting():
    assert is_deferral("We'll discuss next meeting.")


def test_is_deferral_with_decision_and_later():
    assert is_deferral("The decision will be made later.")


def test_is_not_deferral_agreement():
    assert not is_deferral("We agreed to launch on Tuesday.")


def test_is_not_deferral_question():
    assert not is_deferral("Maybe we should redesign the website.")


def test_is_deferral_with_next_word():
    assert is_deferral("Let's decide next week.")


def test_is_deferral_with_decision_and_after():
    assert is_deferral("We will make a decision after the meeting.")


def test_is_not_deferral_without_keywords():
    assert not is_deferral("The team discussed the topic.")


def test_is_deferral_with_park_it_for_now():
    assert is_deferral("Let's park it for now.")
