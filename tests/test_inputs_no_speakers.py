from meeting_notes.inputs import transcript_stats, describe_transcript


def test_transcript_stats_with_speakers():
    t = "Alex: Hi all.\nPriya: Hello."
    assert transcript_stats(t) == {"words": 3, "lines": 2, "speakers": 2}
    assert describe_transcript(t) == "Transcript ready: 3 words, 2 lines, 2 speakers."


def test_transcript_stats_without_speakers():
    t = "We met about the new site.\nThe team agreed to launch on Tuesday."
    assert transcript_stats(t) == {"words": 13, "lines": 2, "speakers": 0}
    assert describe_transcript(t) == "Transcript ready: 13 words, 2 lines, 0 speakers. No speaker names were found, so tasks may stay unassigned."


def test_transcript_stats_empty():
    assert transcript_stats("") == {"words": 0, "lines": 0, "speakers": 0}
    assert describe_transcript("") == "Transcript ready: 0 words, 0 lines, 0 speakers."
