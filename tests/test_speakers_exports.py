import pytest
from meeting_notes.speakers import split_turns


@pytest.mark.parametrize("input_text,expected", [
    (
        "Alex 10:02\nMaybe we should redesign the website.\n\nPriya Shah (10:03 AM)\nI'll check the pricing page\nby Friday.",
        [("Alex", "Maybe we should redesign the website."), ("Priya Shah", "I'll check the pricing page by Friday.")],
    ),
    (
        "WEBVTT\n\n1\n00:00:01.000 --> 00:00:04.000\nAlex: Hi all.\n\n2\n00:00:05.000 --> 00:00:07.000\nPriya: Hello.",
        [("Alex", "Hi all."), ("Priya", "Hello.")],
    ),
    (
        "Alex: The workshop starts at\n10:30\nPriya: OK.",
        [("Alex", "The workshop starts at 10:30"), ("Priya", "OK.")],
    ),
])
def test_split_turns(input_text, expected):
    result = split_turns(input_text)
    assert result == expected, f"Expected {expected}, got {result}"


@pytest.mark.parametrize("input_text,expected_names", [
    ("Alex: The workshop starts at\n10:30\nPriya: OK.", ["Alex", "Priya"]),
])
def test_split_turns_time_only_new_speaker(input_text, expected_names):
    turns = split_turns(input_text)
    assert [name for name, _ in turns] == expected_names, f"a line with only a time is not a new speaker: {turns}"
