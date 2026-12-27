from meeting_notes.export_csv import action_items_to_csv_bytes, action_items_to_csv
from meeting_notes.models import ActionItem


def test_action_items_to_csv_bytes_with_utf8_bom():
    items = [ActionItem(task="Revisar la página", owner="María", quote="¡Sí! 🎉")]
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    assert data[3:].decode("utf-8") == action_items_to_csv(items)


def test_action_items_to_csv_bytes_empty():
    items: list[ActionItem] = []
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    assert data[3:].decode("utf-8") == action_items_to_csv(items)


def test_action_items_to_csv_bytes_special_chars():
    items = [ActionItem(task="Task with \"quotes\"", owner="José", deadline="2024-01-01")]
    data = action_items_to_csv_bytes(items)
    assert data.startswith(b"\xef\xbb\xbf")
    decoded = data[3:].decode("utf-8")
    assert "José" in decoded
