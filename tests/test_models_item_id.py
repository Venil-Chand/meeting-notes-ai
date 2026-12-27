import re
from meeting_notes.models import ActionItem, MeetingNotes


def test_action_items_have_different_ids():
    a, b = ActionItem(task="x"), ActionItem(task="x")
    assert a.id != b.id
    assert re.fullmatch(r"[0-9a-f]{8}", a.id)


def test_id_kept_through_dump_and_validate():
    a = ActionItem(task="x")
    restored = ActionItem.model_validate(a.model_dump())
    assert restored.id == a.id


def test_explicit_id_is_preserved():
    ai = ActionItem(task="y", id="abc12345")
    assert ai.id == "abc12345"


def test_meeting_notes_action_item_has_id():
    notes = MeetingNotes.model_validate({"action_items": [{"task": "t"}]})
    assert len(notes.action_items[0].id) == 8
