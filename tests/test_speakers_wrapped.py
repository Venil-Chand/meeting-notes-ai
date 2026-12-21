from meeting_notes.speakers import split_turns


def test_split_turns_wrapped_lines():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nand the FAQ too.\n\nAlex: "Let\'s decide about the redesign after that."'
    turns = split_turns(t)
    assert [s for s, _ in turns] == ["Alex", "Priya", "Alex"], turns
    assert turns[1][1] == '"I\'ll check the pricing page by Friday." and the FAQ too.', turns[1]


def test_split_turns_empty_input():
    assert split_turns("") == []
    assert split_turns("   ") == []


def test_split_turns_no_wrapping_needed():
    t = 'Alex: "Hello"\nBob: "Hi"'
    turns = split_turns(t)
    assert len(turns) == 2
    assert turns[0][1] == '"Hello"'
    assert turns[1][1] == '"Hi"'


def test_split_turns_multiple_wraps():
    t = 'Speaker: "First line"\nSecond line.\nThird line.'
    turns = split_turns(t)
    assert len(turns) == 1
    expected_text = '"First line" Second line. Third line.'
    assert turns[0][1] == expected_text, f"Got {turns[0][1]}"


def test_split_turns_empty_line_between_wraps():
    t = 'Speaker: "Line one"\n\nSecond line.\nThird line.'
    turns = split_turns(t)
    assert len(turns) == 1
    expected_text = '"Line one" Second line. Third line.'
    assert turns[0][1] == expected_text, f"Got {turns[0][1]}"
