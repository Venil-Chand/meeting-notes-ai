import os
os.environ['MEETING_NOTES_FAKE_MODEL'] = '1'

from meeting_notes.reconcile import remove_withdrawn
from meeting_notes.models import ActionItem


def test_remove_never_mind():
    t = "Sam: I'll update the FAQ.\nAlex: Never mind the FAQ, it's fine.\nPriya: I'll book the room."
    items = [ActionItem(task="Update the FAQ", owner="Sam"), ActionItem(task="Book the room", owner="Priya")]
    assert [a.task for a in remove_withdrawn(items, t)] == ["Book the room"]


def test_remove_no_need_after_all():
    transcript = "Priya: I'll book the room.\nPriya: No need to book the room after all."
    items = [ActionItem(task="Book the room", owner="Priya")]
    assert remove_withdrawn(items, transcript) == []


def test_remove_multiple_withdrawn():
    two = [
        ActionItem(task="Send the slides", owner="Sam"), 
        ActionItem(task="Send the old report", owner="Sam"), 
        ActionItem(task="Prepare the budget slides", owner="Priya")
    ]
    transcript = "Alex: No need to send the old report.\nAlex: Forget about the budget for a moment, Sam."
    left = [a.task for a in remove_withdrawn(two, transcript)]
    assert left == ["Send the slides", "Prepare the budget slides"]


def test_remove_never_mind_about():
    transcript = "Mia: Actually, never mind about the proposal, we decided to cancel it."
    items = [ActionItem(task="Draft the proposal document", owner="Mia")]
    assert remove_withdrawn(items, transcript) == []
