from meeting_notes.summary_checks import split_sentences


def test_split_sentences_basic():
    assert split_sentences("One. Two! Three? Four") == ["One.", "Two!", "Three?", "Four"]


def test_split_sentences_whitespace_only():
    assert split_sentences("  ") == []


def test_split_sentences_preserves_punctuation():
    text = "Hello world. How are you? I am fine!"
    expected = ["Hello world.", "How are you?", "I am fine!"]
    assert split_sentences(text) == expected
