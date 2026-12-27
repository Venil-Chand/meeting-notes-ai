import pytest

@pytest.fixture(scope="module")
def release_notes_text():
    return open("docs/release-notes.md", encoding="utf-8").read()


def test_first_line(release_notes_text):
    lines = release_notes_text.splitlines()
    assert lines[0] == "# Release notes"


def test_headings(release_notes_text):
    lines = release_notes_text.splitlines()
    heads = [l for l in lines if l.startswith("#")]
    assert heads == ["# Release notes", "## 1.0.0"]


def test_link_to_limitations(release_notes_text):
    assert "(limitations.md)" in release_notes_text


def test_features_present(release_notes_text):
    for word in ("transcript", "action item", "decision", "open question", "Markdown", "CSV", "privacy", "evaluation", "Gemma 4"):
        assert word.lower() in release_notes_text.lower(), f"this feature is missing: {word}"
