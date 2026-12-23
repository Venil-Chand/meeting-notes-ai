import re
import pytest
from meeting_notes.models import ActionItem, MeetingNotes


def test_action_item_default_id_is_hex():
    a = ActionItem(task="x")
    assert len(a.id) == 8
    assert re.fullmatch(r"[0-9a-f]{8}", a.id)


def test_two_action_items_have_different_ids():
    a, b = ActionItem(task="x"), ActionItem(task="x")
    assert a.id != b.id


def test_model_dump_preserves_id():
    a = ActionItem(task="x", id="abc12345")
    d = a.model_dump()
    assert d["id"] == "abc12345"
    a2 = ActionItem(**d)
    assert a2.id == "abc12345"


def test_model_validate_preserves_id():
    a = ActionItem(task="x", id="abc12345")
    d = a.model_dump()
    a2 = ActionItem.model_validate(d)
    assert a2.id == "abc12345"


def test_action_item_explicit_id_is_used():
    a = ActionItem(task="y", id="abc12345")
    assert a.id == "abc12345"


def test_meeting_notes_action_item_has_id():
    notes = MeetingNotes.model_validate({"action_items": [{"task": "t"}]})
    assert len(notes.action_items[0].id) == 8
