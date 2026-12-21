import pydantic
from meeting_notes.models import ActionItem


def test_strip_whitespace():
    item = ActionItem(task=" Check the pricing page ", owner="Priya", deadline="Friday", quote="I'll check the pricing page by Friday.")
    assert (item.task, item.owner, item.deadline) == ("Check the pricing page", "Priya", "Friday")


def test_defaults():
    d = ActionItem(task="Send the notes")
    assert (d.owner, d.deadline, d.quote) == ("Unassigned", "Not specified", "")


def test_reject_blank_task():
    try:
        ActionItem(task="   ")
    except pydantic.ValidationError:
        pass
    else:
        raise AssertionError("a blank task must be rejected")


def test_strip_only_leading_trailing():
    item = ActionItem(task="  do something  ", owner="Bob")
    assert item.task == "do something"
