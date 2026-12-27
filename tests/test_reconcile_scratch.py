def test_t0201_r1():
    from meeting_notes.reconcile import remove_withdrawn
    from meeting_notes.models import ActionItem
    t = "Sam: We start at nine. I'll send the deck. Scratch that.\nPriya: I'll book the room.\nSam: I'll print the menu. Scratch that, it is online."
    items = [ActionItem(task="Send the deck", owner="Sam", quote="I'll send the deck."), ActionItem(task="Book the room", owner="Priya", quote="I'll book the room."),
             ActionItem(task="Print the menu", owner="Sam", quote="I'll print the menu.")]
    left = [a.task for a in remove_withdrawn(items, t)]
    assert left == ["Book the room"], left
