from meeting_notes.speakers import split_turns


def test_split_turns_with_wrapped_lines():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nand the FAQ too.\n\nAlex: "Let\'s decide about the redesign after that."'
    turns = split_turns(t)
    assert [s for s, _ in turns] == ["Alex", "Priya", "Alex"], turns
    assert turns[1][1] == '"I\'ll check the pricing page by Friday." and the FAQ too.', turns[1]


def test_split_turns_empty_input():
    assert split_turns("") == []


def test_split_turns_single_line():
    t = "Alex: Hello"
    turns = split_turns(t)
    assert len(turns) == 1
    assert turns[0] == ("Alex", "Hello")
