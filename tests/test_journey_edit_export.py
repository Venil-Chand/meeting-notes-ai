import csv
import io
import os
from meeting_notes.export_csv import action_items_to_csv
import streamlit.testing.v1 as st_testing


def find(widgets, label):
    return [w for w in widgets if w.label == label][0]


def test_add_edit_delete_export(monkeypatch):
    monkeypatch.setenv('MEETING_NOTES_FAKE_MODEL', '1')
    at = st_testing.AppTest.from_file(os.path.abspath('app.py'))
    at.session_state['transcript'] = "Priya: I'll check the pricing page by Friday."
    at.run(timeout=60)

    find(at.button, 'Generate notes').click()
    at.run(timeout=60)

    find(at.button, 'Add action item').click()
    at.run(timeout=60)

    find(at.text_input, 'Task 2').input('Send the slides')
    find(at.text_input, 'Owner 2').input('Sam')
    at.run(timeout=60)

    assert len(at.session_state['notes'].action_items) == 2

    find(at.button, 'Delete action item 1').click()
    at.run(timeout=60)

    items = at.session_state['notes'].action_items
    assert [(i.task, i.owner) for i in items] == [('Send the slides', 'Sam')]

    csv_text = action_items_to_csv(items)
    rows = list(csv.reader(io.StringIO(csv_text)))
    assert len(rows) == 2
    assert rows[1][0] == 'Send the slides'
    assert rows[1][1] == 'Sam'
