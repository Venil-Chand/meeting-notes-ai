from streamlit.testing.v1 import AppTest


def test_gemma4_installed_no_tip():
    """When Gemma 4 is installed, no tip should appear."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["gemma4:e4b", "other:1b"]

        render_sidebar(Client())

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert not any("ollama pull" in c.value for c in at.sidebar.caption), "Gemma 4 is installed here, so there must be no tip"


def test_gemma4_not_installed_shows_tip():
    """When Gemma 4 is missing, the tip should appear."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["llama3", "mistral"]

        render_sidebar(Client())

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("ollama pull gemma4:e4b" in c.value for c in at.sidebar.caption)


def test_other_models_no_gemma_shows_tip():
    """Any models without Gemma 4 should show the tip."""
    def page():
        from meeting_notes.ui_sidebar import render_sidebar

        class Client:
            def list_models(self):
                return ["gemma2", "llama3"]

        render_sidebar(Client())

    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    assert any("ollama pull gemma4:e4b" in c.value for c in at.sidebar.caption)
