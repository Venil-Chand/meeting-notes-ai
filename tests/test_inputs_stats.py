from meeting_notes.inputs import transcript_stats, describe_transcript


def test_transcript_stats_basic():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: OK."
    assert transcript_stats(t) == {"words": 14, "lines": 3, "speakers": 2}


def test_describe_transcript_basic():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday.\nAlex: OK."
    assert describe_transcript(t) == "Transcript ready: 14 words, 3 lines, 2 speakers."


def test_transcript_stats_empty():
    assert transcript_stats("") == {"words": 0, "lines": 0, "speakers": 0}


def test_describe_transcript_singular():
    t = "Priya: OK."
    assert describe_transcript(t) == "Transcript ready: 1 word, 1 line, 1 speaker."
