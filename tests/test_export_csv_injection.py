import csv
import io
from meeting_notes.export_csv import action_items_to_csv
from meeting_notes.models import ActionItem


def test_t0205_02():
    import csv, io
    from meeting_notes.export_csv import action_items_to_csv
    from meeting_notes.models import ActionItem
    rows = list(csv.reader(io.StringIO(action_items_to_csv([ActionItem(task="=SUM(A1:A9)", owner="+Priya", deadline="-1 day", quote="@alex"), ActionItem.model_construct(task="\tTabbed", owner="Sam", deadline="Friday", quote="")]))))
    assert rows[1] == ["'=SUM(A1:A9)", "'+Priya", "'-1 day", "'@alex"] and rows[2][0] == "'\tTabbed"
