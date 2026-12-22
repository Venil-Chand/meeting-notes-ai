from meeting_notes.deadlines import is_vague_deadline


def test_is_vague_deadline_vague():
    for t in ("soon", "ASAP", "later", "at some point", "when possible"):
        assert is_vague_deadline(t), f"Expected {t!r} to be vague"


def test_is_vague_deadline_not_vague():
    for t in ("Friday", "next Friday", "Not specified", "5 February"):
        assert not is_vague_deadline(t), f"Expected {t!r} to not be vague"


def test_is_vague_deadline_case_insensitive():
    assert is_vague_deadline("SOON")
    assert is_vague_deadline("Soon")
    assert is_vague_deadline("  asap  ")
