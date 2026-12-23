import pytest
from meeting_notes.questions import is_small_talk


def test_is_small_talk_any_updates():
    assert is_small_talk("Any updates?")


def test_is_small_talk_shall_we_wrap_up():
    assert is_small_talk("Shall we wrap up?")


def test_is_small_talk_anything_else():
    assert is_small_talk("Anything else?")


def test_is_small_talk_is_that_everything():
    assert is_small_talk("Is that everything?")


def test_is_small_talk_did_everyone_get_that():
    assert is_small_talk("Did everyone get that?")


def test_is_small_talk_not_business_question():
    assert not is_small_talk("Who signs the contract?")


def test_is_small_talk_case_insensitive():
    assert is_small_talk("any updates?")
    assert is_small_talk("ANY UPDATES?")
