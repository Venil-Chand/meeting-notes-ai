import pytest
from meeting_notes.speakers import speaker_names


def test_basic_order():
    assert speaker_names("Alex: a\nPriya: b\nAlex: c") == ["Alex", "Priya"]


def test_empty_text():
    assert speaker_names("") == []


def test_single_speaker():
    assert speaker_names("Alice: hello") == ["Alice"]


def test_multiple_lines_same_speaker():
    assert speaker_names("Bob: hi\nBob: there") == ["Bob"]
