from meeting_notes.models import ActionItem


def test_action_item_key_normalisation():
    a = ActionItem(task="Check the pricing page.", owner="Priya")
    b = ActionItem(task="  check the  Pricing page ", owner="priya")
    c = ActionItem(task="Check the pricing page", owner="Alex")
    assert a.key() == b.key() and a.key() != c.key()


def test_action_item_key_empty_task_rejected():
    try:
        ActionItem(task="", owner="Priya")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "blank" in str(e).lower()


def test_action_item_key_normalisation_punctuation_removed():
    a = ActionItem(task="Check the pricing page!", owner="Priya.")
    b = ActionItem(task="check the pricing page", owner="priya")
    assert a.key() == b.key()
