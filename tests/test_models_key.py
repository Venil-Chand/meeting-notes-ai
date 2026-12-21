import re
from meeting_notes.models import ActionItem


def test_action_item_key_normalization():
    a = ActionItem(task="Check the pricing page.", owner="Priya")
    b = ActionItem(task="  check the  Pricing page ", owner="priya")
    c = ActionItem(task="Check the pricing page", owner="Alex")
    assert a.key() == b.key() and a.key() != c.key()


def test_action_item_key_normalization_punctuation():
    a = ActionItem(task="Check the pricing page!", owner="Priya.")
    b = ActionItem(task="check the pricing page", owner="priya")
    assert a.key() == b.key()


def test_action_item_key_normalization_spaces():
    a = ActionItem(task="Check   the  pricing page.", owner="Priya")
    b = ActionItem(task="Check the pricing page.", owner="Priya")
    assert a.key() == b.key()


def test_action_item_key_normalization_mixed_case():
    a = ActionItem(task="CHECK THE PRICING PAGE", owner="PRIYA")
    b = ActionItem(task="check the pricing page", owner="priya")
    assert a.key() == b.key()
