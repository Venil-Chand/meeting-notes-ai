import pytest
from meeting_notes.speakers import split_turns


def test_name_and_time_on_one_line():
    t = "Alex 10:02\nMaybe we should redesign the website.\n\nPriya Shah (10:03 AM)\nI'll check the pricing page\nby Friday."
    assert split_turns(t) == [("Alex", "Maybe we should redesign the website."), ("Priya Shah", "I'll check the pricing page by Friday.")], f"the words below a name belong to it, without a space in front: {split_turns(t)}"


def test_webvtt_format():
    s = "WEBVTT\n\n1\n00:00:01.000 --> 00:00:04.000\nAlex: Hi all.\n\n2\n00:00:05.000 --> 00:00:07.000\nPriya: Hello."
    assert split_turns(s) == [("Alex", "Hi all."), ("Priya", "Hello.")], split_turns(s)


def test_time_only_line():
    turns = split_turns("Alex: The workshop starts at\n10:30\nPriya: OK.")
    assert [name for name, _ in turns] == ["Alex", "Priya"], f"a line with only a time is not a new speaker: {turns}"
