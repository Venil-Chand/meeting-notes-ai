from meeting_notes.speakers import split_turns


def test_split_turns_basic():
    t = 'Alex: "Maybe we should redesign the website."\n\nPriya: "I\'ll check the pricing page by Friday."'
    assert split_turns(t) == [("Alex", '"Maybe we should redesign the website."'),
                              ("Priya", '"I\'ll check the pricing page by Friday."')]


def test_split_turns_empty():
    assert split_turns("") == []


def test_split_turns_note():
    result = split_turns("Note: 10:30 start")
    assert result[0] == ("Note", "10:30 start")
