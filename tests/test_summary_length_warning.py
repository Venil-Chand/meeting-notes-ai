from meeting_notes.summary_checks import summary_warnings


def test_long_summary_warning():
    t = "Alex: one two three four five six seven."
    warnings = summary_warnings("One. Two. Three. Four. Five. Six.", t)
    assert any("longer than 5 sentences" in w for w in warnings)


def test_short_summary_no_length_warning():
    t = "Alex: one two three four five six seven."
    warnings = summary_warnings("One. Two.", t)
    assert not any("longer than" in w for w in warnings)


def test_long_summary_with_other_warnings():
    t = "Alex: one two three four five six seven."
    warnings = summary_warnings("One. Two. Three. Four. Five. Six. Seven.", t)
    assert any("longer than 5 sentences" in w for w in warnings)
    # Ensure other warnings still work if applicable (though not triggered here)
    assert len(warnings) >= 1
