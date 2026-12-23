from meeting_notes.summary_checks import split_sentences


def test_split_simple():
    assert split_sentences("One. Two! Three? Four") == ["One.", "Two!", "Three?", "Four"]


def test_split_empty():
    assert split_sentences("  ") == []


def test_split_preserve_punctuation():
    text = "Hello world. How are you? I am fine!"
    expected = ["Hello world.", "How are you?", "I am fine!"]
    assert split_sentences(text) == expected
