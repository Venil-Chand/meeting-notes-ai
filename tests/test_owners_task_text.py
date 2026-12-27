from meeting_notes.owners import clean_task_text


def test_clean_task_text_removes_owner_to():
    assert clean_task_text("Priya to check the pricing page", "Priya") == "Check the pricing page"


def test_clean_task_text_removes_owner_will():
    assert clean_task_text("priya will send slides", "Priya") == "Send slides"


def test_clean_task_text_removes_owner_colon():
    assert clean_task_text("Sam: book the room", "Sam") == "Book the room"
    assert clean_task_text("Check with Priya", "Priya") == "Check with Priya"


def test_clean_task_text_preserves_full_name_with_will():
    assert clean_task_text("Sam Tomlinson will call the bank", "Sam") == "Sam Tomlinson will call the bank"
