from meeting_notes.chunking import format_turns


def test_format_turns_basic():
    assert format_turns([("Alex", "Hi."), ("Priya", "Hello.")]) == "Alex: Hi.\nPriya: Hello."


def test_format_turns_empty():
    assert format_turns([]) == ""


def test_format_turns_single():
    assert format_turns([("Bob", "Good morning.")]) == "Bob: Good morning."
