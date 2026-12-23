from meeting_notes.editing import move_action_item
from meeting_notes.models import MeetingNotes


def test_t0203_04():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    assert [a.task for a in move_action_item(n, "bbbbbbbb", -1).action_items] == ["b", "a"]
    assert [a.task for a in move_action_item(n, "aaaaaaaa", -1).action_items] == ["a", "b"]
    assert [a.task for a in move_action_item(n, "aaaaaaaa", 1).action_items] == ["b", "a"]
