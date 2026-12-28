import meeting_notes


def test_public_api_exports():
    for name in ("generate_notes", "MeetingNotes", "OllamaClient", "notes_to_markdown", "action_items_to_csv"):
        assert name in meeting_notes.__all__, f"{name} not in __all__"
        obj = getattr(meeting_notes, name)
        assert callable(obj), f"{name} is not callable"


def test_public_api_version():
    assert meeting_notes.__version__ == "1.0.0"
