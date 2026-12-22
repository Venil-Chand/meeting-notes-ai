from meeting_notes.prompts import build_messages


def test_build_messages_with_participants():
    system, user = build_messages("Alex: hi", participants=["Alex", "Priya"])
    assert "Participants: Alex, Priya" in user
    assert user.index("Participants:") < user.index("<transcript>")


def test_build_messages_without_participants():
    system, user = build_messages("Alex: hi")
    assert "Participants:" not in user


def test_build_messages_with_single_participant():
    system, user = build_messages("Hi", participants=["María"])
    assert "Participants: María" in user
