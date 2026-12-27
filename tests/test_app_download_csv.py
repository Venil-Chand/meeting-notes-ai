import os
from streamlit.testing.v1 import AppTest
from meeting_notes.models import MeetingNotes


def page(task):
    at = AppTest.from_file(os.path.abspath("app.py"))
    at.session_state["transcript"] = "Alex: hi"
    at.session_state["notes"] = MeetingNotes(action_items=[{"task": task}])
    at.run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    return at


def link(at):  # the address of the file changes with its content
    return [b.proto.url for b in at.get("download_button") if b.proto.label == "Download action items (CSV)"]


def test_download_csv_button_exists():
    at = page("First")
    assert link(at) and link(at)[0].endswith(".csv"), link(at)


def test_download_csv_updates_on_edit():
    at = page("Edited")
    for field in [t for t in at.text_input if t.label == "Task 1"]:
        field.input("Edited").run()
        assert link(at) == link(page("Edited")), "the file must hold the action items with the latest edit"
    assert link(page("Edited")) != link(page("First")), "the file must hold the action items of these notes"


def test_download_csv_button_in_popover():
    at = page("Edited")
    assert "Download action items (CSV)" in [b.proto.label for p in at.get("popover") for b in p.get("download_button")], "the button belongs into the same menu: downloads.download_button(...)"
    assert len(at.get("popover")) == 1, "one menu for both downloads"
