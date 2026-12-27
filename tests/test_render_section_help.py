from meeting_notes.render import SECTION_HELP


def test_section_help_keys():
    assert set(SECTION_HELP) == {"Summary", "Decisions", "Action items", "Open questions"}


def test_decisions_mentions_confirmed():
    assert "confirmed" in SECTION_HELP["Decisions"] and "unresolved" not in SECTION_HELP["Decisions"]


def test_open_questions_mentions_unresolved():
    assert "unresolved" in SECTION_HELP["Open questions"] and "confirmed" not in SECTION_HELP["Open questions"]


def test_action_items_explains_unassigned_and_not_specified():
    action_text = SECTION_HELP["Action items"]
    assert "Unassigned" in action_text
    assert "Not specified" in action_text
    assert "owner" in action_text.lower()
    assert "deadline" in action_text.lower()
