from meeting_notes.reconcile import apply_corrections
from meeting_notes.models import ActionItem


def test_apply_corrections_updates_task():
    t = "Priya: I'll check the pricing page by Friday.\nPriya: Sorry, I meant the FAQ page, not the pricing page."
    items = [ActionItem(task="Check the pricing page", owner="Priya", deadline="Friday")]
    result = apply_corrections(items, t)
    assert [a.task for a in result] == ["Check the FAQ page"]


def test_apply_corrections_no_change_when_no_match():
    items = [ActionItem(task="Check the pricing page", owner="Priya", deadline="Friday")]
    result = apply_corrections(items, "Priya: All good.")
    assert result[0].task == "Check the pricing page"


def test_apply_corrections_multiple_items():
    t = "Alice: I'll fix the bug.\nAlice: Sorry, I meant the feature, not the bug."
    items = [ActionItem(task="Fix the bug", owner="Alice"), ActionItem(task="Write docs", owner="Bob")]
    result = apply_corrections(items, t)
    assert [a.task for a in result] == ["Fix the feature", "Write docs"]


def test_apply_corrections_case_insensitive():
    t = "Priya: I meant the FAQ page, not the pricing page."
    items = [ActionItem(task="check the PRICING PAGE", owner="Priya")]
    result = apply_corrections(items, t)
    assert [a.task for a in result] == ["check the FAQ page"]
