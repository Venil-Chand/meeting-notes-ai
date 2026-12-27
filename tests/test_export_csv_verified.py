import csv, io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_t0205_08():
    t = "Priya: I'll check the pricing page by Friday."
    items = [ActionItem(task="a", quote="I'll check the pricing page"), ActionItem(task="b", quote="never said")]
    plain = list(csv.reader(io.StringIO(action_items_to_csv(items))))
    assert [len(r) for r in plain] == [4, 4, 4] and plain[1][3] == "I'll check the pricing page", ("without a transcript nothing changes", plain)
    rows = list(csv.reader(io.StringIO(action_items_to_csv(items, transcript=t))))
    assert rows == [plain[0] + ["Quote found"], plain[1] + ["yes"], plain[2] + ["no"]], ("only one more cell at the end of the header and of each row", rows)
