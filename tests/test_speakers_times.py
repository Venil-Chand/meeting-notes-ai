from meeting_notes.labels import clean_line
from meeting_notes.speakers import split_turns


def test_clean_line_removes_time_behind_name():
    assert clean_line("[10:02] Alex: Hi") == "Alex: Hi"
    assert clean_line("00:01:23 Alex: Hi") == "Alex: Hi"
    assert clean_line("10:02 AM - Alex: Hi") == "Alex: Hi"
    assert clean_line("Alex (10:02): Hi") == "Alex: Hi"
    assert clean_line("Alex 10:02 AM: Hi") == "Alex: Hi"
    assert clean_line("Alex [00:01:23]: Hi") == "Alex: Hi"
    assert clean_line(" Alex: Hi ") == "Alex: Hi"


def test_clean_line_preserves_other_times():
    assert clean_line("Note: 10:30 start") == "Note: 10:30 start"
    assert clean_line("10:45 is the break: be quick.") == "10:45 is the break: be quick."


def test_split_turns_with_times():
    t = "[09:00] Alex: We meet at 10:30 and\n10:45 is the break: be quick.\n[09:01] Priya: OK."
    assert split_turns(t) == [("Alex", "We meet at 10:30 and 10:45 is the break: be quick."), ("Priya", "OK.")], split_turns(t)


def test_split_turns_single_lines():
    for line in ("[10:02] Alex: Hi", "00:01:23 Alex: Hi", "Alex (10:02): Hi"):
        assert clean_line(line) == "Alex: Hi"
        assert split_turns(line) == [("Alex", "Hi")]
