from meeting_notes.inputs import validate_transcript


def test_subtitle_with_speaker_names():
    t = ("WEBVTT\n\n1\n00:00:01.000 --> 00:00:04.000\nPriya Shah: I'll check the pricing page\n\n"
         "2\n00:00:04.000 --> 00:00:06.000\nPriya Shah: by Friday.\n\n"
         "3\n00:00:06.000 --> 00:00:08.000\nAlex: Thanks.\n\n"
         "4\n00:00:08.000 --> 00:00:09.000\nPriya Shah: Bye.")
    got = validate_transcript(t)
    assert got == "Priya Shah: I'll check the pricing page by Friday.\nAlex: Thanks.\nPriya Shah: Bye.", ascii(got)


def test_plain_text_unchanged():
    plain = "Alex: Hi.\nAlex: We start.\n\nPriya: OK."
    assert validate_transcript(plain) == plain, ("a normal transcript stays as it is", validate_transcript(plain))


def test_subtitle_without_speaker_names():
    nobody = "1\n00:00:01,000 --> 00:00:04,000\nHello there."
    assert validate_transcript(nobody) == nobody, ("no names, so the text stays", validate_transcript(nobody))


def test_subtitle_with_empty_lines():
    t = "WEBVTT\n\n1\n00:00:01.000 --> 00:00:04.000\nPriya Shah: Hi.\n\n2\n00:00:04.000 --> 00:00:06.000\nAlex: Hello."
    got = validate_transcript(t)
    assert "Priya Shah: Hi.\nAlex: Hello." in got
