import os
from streamlit.testing.v1 import AppTest


def test_gemma4_installed_no_tip():
    """When gemma4 is installed, no tip should appear."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["gemma4:e4b", "other:1b"]

        render_sidebar(Client())

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert not any("ollama pull" in c.value for c in at.sidebar.caption), "Gemma 4 is installed here, so there must be no tip"


def test_gemma4_not_installed_shows_tip():
    """When gemma4 is missing, a tip should appear."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["llama3", "mistral"]

        render_sidebar(Client())

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("ollama pull gemma4:e4b" in c.value for c in at.sidebar.caption)


def test_mixed_models_no_gemma4_shows_tip():
    """When no model starts with 'gemma4', a tip should appear."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["gemma3:e2b", "other:1b"]

        render_sidebar(Client())

    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("ollama pull gemma4:e4b" in c.value for c in at.sidebar.caption)
