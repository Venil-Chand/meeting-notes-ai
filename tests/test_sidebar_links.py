import os
from streamlit.testing.v1 import AppTest
from meeting_notes.ui_sidebar import help_links


def test_help_links_content():
    """Check that help_links returns the expected markdown with three links."""
    md = help_links()
    assert "[User guide](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/user-guide.md)" in md
    assert "[Troubleshooting](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/troubleshooting.md)" in md
    assert "[Privacy](https://github.com/Venil-Chand/meeting-notes-ai/blob/main/docs/privacy.md)" in md


def test_help_links_format():
    """Check that help_links returns a single line with links joined by ', '."""
    md = help_links()
    lines = md.splitlines()
    assert len(lines) == 1, f"Expected one line, got {len(lines)}: {md!r}"


def test_sidebar_shows_help_links():
    """Check that the sidebar renders the help links via st.sidebar.markdown(help_links())."""
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"
    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    md = help_links()
    assert md in [m.value for m in at.sidebar.markdown], "the sidebar does not show the links yet: st.sidebar.markdown(help_links()) in render_sidebar"
