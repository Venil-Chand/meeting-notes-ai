from meeting_notes.editing import delete_action_item
from meeting_notes.models import MeetingNotes


def test_delete_action_item_by_id():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = delete_action_item(n, "aaaaaaaa")
    assert [a.task for a in result.action_items] == ["b"]


def test_delete_action_item_unknown_id():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = delete_action_item(n, "zzzzzzzz")
    assert [a.task for a in result.action_items] == ["a", "b"]
    assert len(result.action_items) == 2


def test_delete_action_item_preserves_other_fields():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa", "owner": "Alice"}])
    result = delete_action_item(n, "aaaaaaaa")
    assert result.summary == n.summary
    assert result.decisions == n.decisions
    assert result.open_questions == n.open_questions
