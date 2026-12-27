import pydantic
import pytest
from meeting_notes.models import ActionItem


def test_strip_and_validate_task():
    item = ActionItem(task=" Check the pricing page ", owner="Priya", deadline="Friday", quote="I'll check the pricing page by Friday.")
    assert (item.task, item.owner, item.deadline) == ("Check the pricing page", "Priya", "Friday")


def test_default_values():
    d = ActionItem(task="Send the notes")
    assert (d.owner, d.deadline, d.quote) == ("Unassigned", "Not specified", "")


def test_reject_blank_task():
    with pytest.raises(pydantic.ValidationError):
        ActionItem(task="   ")
