from meeting_notes.export_csv import action_items_to_csv, action_items_to_csv_bytes
from meeting_notes.models import ActionItem


def test_action_items_to_csv_bytes_with_unicode():
    items = [ActionItem(task="Revisar la página", owner="María", quote="¡Sí! 🎉")]
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = data[3:].decode("utf-8")
    expected = action_items_to_csv(items)
    assert decoded == expected


def test_action_items_to_csv_bytes_empty():
    items = []
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = data[3:].decode("utf-8")
    expected = action_items_to_csv(items)
    assert decoded == expected


def test_action_items_to_csv_bytes_with_special_chars():
    items = [ActionItem(task="Fix ñoño", owner="José", quote="¡Hola!")]
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = data[3:].decode("utf-8")
    expected = action_items_to_csv(items)
    assert decoded == expected
