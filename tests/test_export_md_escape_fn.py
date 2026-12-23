from meeting_notes.export_md import escape_md


def test_asterisks():
    assert escape_md("*urgent* fix") == "\\*urgent\\* fix"


def test_hash():
    assert escape_md("#2 priority") == "\\#2 priority"


def test_mixed():
    assert escape_md("a_b [x](y) | <b>") == "a\\_b \\[x\\](y) \\| &lt;b&gt;"


def test_apostrophe():
    assert escape_md("I'll check it.") == "I'll check it."
