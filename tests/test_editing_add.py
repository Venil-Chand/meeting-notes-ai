from meeting_notes.editing import add_action_item
from meeting_notes.models import MeetingNotes


def test_add_action_item_appends_new_item():
    n = MeetingNotes(action_items=[{"task": "a"}])
    m = add_action_item(n)
    assert [a.task for a in m.action_items] == ["a", "New action item"]
    assert (m.action_items[1].owner, m.action_items[1].deadline) == ("Unassigned", "Not specified")
    assert len(n.action_items) == 1


def test_add_action_item_preserves_other_fields():
    n = MeetingNotes(
        summary="Test summary",
        action_items=[{"task": "a"}],
        decisions=[{"text": "d1"}],
        open_questions=[{"text": "q1"}]
    )
    m = add_action_item(n)
    assert m.summary == n.summary
    assert len(m.decisions) == 1
    assert len(m.open_questions) == 1


def test_add_action_item_returns_new_instance():
    n = MeetingNotes(action_items=[{"task": "a"}])
    m = add_action_item(n)
    assert m is not n
    assert id(m) != id(n)
