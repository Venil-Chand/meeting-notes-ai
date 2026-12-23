from meeting_notes.render import progress_text


def test_progress_text():
    assert progress_text(2, 5) == "Processing part 2 of 5"
    assert progress_text(1, 1) == "Processing part 1 of 1"


def test_progress_text_zero_done():
    assert progress_text(0, 3) == "Processing part 0 of 3"


def test_progress_text_large_numbers():
    assert progress_text(100, 200) == "Processing part 100 of 200"
