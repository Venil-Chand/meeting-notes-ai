from meeting_notes.editing import update_action_item
from meeting_notes.models import MeetingNotes


def test_t0202_03():
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}])
    m = update_action_item(n, 0, "Check the FAQ page", "  ", "")
    assert (m.action_items[0].task, m.action_items[0].owner, m.action_items[0].deadline, m.action_items[0].quote) == ("Check the FAQ page", "Unassigned", "Not specified", "q")
    assert n.action_items[0].task == "Check the pricing page"
    assert update_action_item(m, 0, "Check the FAQ page", "", " ") == m, "the same values must give equal notes"
    try:
        update_action_item(n, 0, "  ", "Priya", "Friday")
    except ValueError as e:
        assert str(e) == "Task 1 cannot be empty."
    else:
        raise AssertionError("expected ValueError")
    import inspect
    source = inspect.getsource(update_action_item)
    assert ".model_dump(" in source or ".model_copy(update" in source, "build the new item from item.model_dump(), so that every other field of the item stays, also those that are added later"
