from meeting_notes.prompts import build_messages


def test_build_messages_with_participants():
    system, user = build_messages("Alex: hi", participants=["Alex", "Priya"])
    assert "Participants: Alex, Priya" in user, user
    assert user.index("Participants:") < user.index("<transcript>"), f"the line with the participants must stand above <transcript>, not inside the block: {user!r}"


def test_build_messages_without_participants():
    system, user = build_messages("Alex: hi")
    assert "Participants:" not in user


def test_build_messages_remains_same_without_participants():
    result_with = build_messages("Alex: hi", participants=["Alex", "Priya"])[1]
    result_without = build_messages("Alex: hi")[1]
    assert result_with.replace("Participants: Alex, Priya\n", "") == result_without, "everything else in the message stays as it was"
