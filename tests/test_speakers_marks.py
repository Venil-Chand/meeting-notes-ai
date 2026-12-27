from meeting_notes.labels import clean_line
from meeting_notes.speakers import split_turns


def test_clean_line_zoom_mark():
    assert clean_line("[Alex] 10:05:20") == "Alex:"


def test_split_turns_teams():
    teams = ("WEBVTT\n\n2a5dc8b4-0a36-4bbc-b5ff-fb5bb64dcd1f/13-0\n00:00:03.850 --> 00:00:05.060\n<v Priya Shah>I'll check the\npricing page by Friday.</v>\n\n"
             "2a5dc8b4-0a36-4bbc-b5ff-fb5bb64dcd1f/14-0\n00:00:05.500 --> 00:00:07.000\n<v Alex>Thanks.</v>")
    want = [("Priya Shah", "I'll check the pricing page by Friday."), ("Alex", "Thanks.")]
    assert split_turns(teams) == want


def test_split_turns_zoom():
    zoom = "[Priya Shah] 10:05:12\nI'll check the pricing page by Friday.\n\n[Alex] 10:05:20\nThanks."
    want = [("Priya Shah", "I'll check the pricing page by Friday."), ("Alex", "Thanks.")]
    assert split_turns(zoom) == want


def test_split_turns_bold():
    bold = "**Priya Shah:** I'll check the pricing page by Friday.\n**Alex**: Thanks."
    want = [("Priya Shah", "I'll check the pricing page by Friday."), ("Alex", "Thanks.")]
    assert split_turns(bold) == want
