from meeting_notes.export_md import escape_md


def test_escape_asterisks():
    assert escape_md("*urgent* fix") == "\\*urgent\\* fix"


def test_escape_hash():
    assert escape_md("#2 priority") == "\\#2 priority"


def test_escape_mixed_chars():
    assert escape_md("a_b [x](y) | <b>") == "a\\_b \\[x\\](y) \\| &lt;b&gt;"


def test_escape_apostrophe():
    assert escape_md("I'll check it.") == "I'll check it."
