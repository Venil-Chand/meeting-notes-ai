import pytest
from meeting_notes.owners import clean_task_text


def test_clean_task_text_removes_owner_to():
    assert clean_task_text("Priya to check the pricing page", "Priya") == "Check the pricing page"


def test_clean_task_text_removes_owner_will_case_insensitive():
    assert clean_task_text("priya will send slides", "Priya") == "Send slides"


def test_clean_task_text_removes_owner_colon_and_preserves_other_tasks():
    assert clean_task_text("Sam: book the room", "Sam") == "Book the room"
    assert clean_task_text("Check with Priya", "Priya") == "Check with Priya"
