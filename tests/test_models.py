import pytest
import pydantic
from meeting_notes.models import ActionItem


def test_action_item_with_values():
    item = ActionItem(
        task="Check the pricing page",
        owner="Priya",
        deadline="Friday",
        quote="I'll check the pricing page by Friday."
    )
    assert (item.owner, item.deadline) == ("Priya", "Friday")


def test_action_item_with_defaults():
    d = ActionItem(task="Send the notes")
    assert (d.owner, d.deadline, d.quote) == ("Unassigned", "Not specified", "")


def test_action_item_with_blank_owner_and_deadline():
    blank = ActionItem(task="Book a room", owner="  ", deadline="")
    assert (blank.owner, blank.deadline) == ("Unassigned", "Not specified")


def test_action_item_rejects_blank_task():
    with pytest.raises(pydantic.ValidationError):
        ActionItem(task="   ")
