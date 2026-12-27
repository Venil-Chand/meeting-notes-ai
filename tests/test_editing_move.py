from meeting_notes.editing import move_action_item
from meeting_notes.models import MeetingNotes


def test_move_down():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = move_action_item(n, "bbbbbbbb", 1)
    assert [a.task for a in result.action_items] == ["a", "b"]


def test_move_up():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = move_action_item(n, "bbbbbbbb", -1)
    assert [a.task for a in result.action_items] == ["b", "a"]


def test_move_up_first():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = move_action_item(n, "aaaaaaaa", -1)
    assert [a.task for a in result.action_items] == ["a", "b"]


def test_move_down_last():
    n = MeetingNotes(action_items=[{"task": "a", "id": "aaaaaaaa"}, {"task": "b", "id": "bbbbbbbb"}])
    result = move_action_item(n, "aaaaaaaa", 1)
    assert [a.task for a in result.action_items] == ["b", "a"]
