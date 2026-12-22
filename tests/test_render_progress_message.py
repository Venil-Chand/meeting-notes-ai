import os
from meeting_notes.render import progress_message


def test_progress_message_initial():
    assert progress_message("gemma4:e4b") == "Generating notes with gemma4:e4b. This can take a minute on a laptop."


def test_progress_message_part():
    assert progress_message("gemma4:e4b", 2, 3) == "Generating notes with gemma4:e4b: part 2 of 3."


def test_app_uses_progress_message():
    app_content = open("app.py", encoding="utf-8").read()
    assert "progress_message(" in app_content, "use progress_message in app.py"
