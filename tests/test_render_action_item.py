import pytest
from meeting_notes.render import format_action_item


def test_format_action_item_basic():
    item = {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}
    assert format_action_item(item) == "Check the pricing page — Owner: Priya; Deadline: Friday"


def test_format_action_item_missing_keys():
    with pytest.raises(KeyError):
        format_action_item({"task": "Do something"})


def test_format_action_item_empty_values():
    item = {"task": "", "owner": "", "deadline": ""}
    assert format_action_item(item) == " — Owner: ; Deadline: "


def test_format_action_item_unicode():
    item = {"task": "María", "owner": "José", "deadline": "2024-12-31"}
    assert format_action_item(item) == "María — Owner: José; Deadline: 2024-12-31"
