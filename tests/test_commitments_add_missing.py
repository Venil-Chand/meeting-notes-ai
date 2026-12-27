from meeting_notes.commitments import add_missing_commitments, key_words
from meeting_notes.models import MeetingNotes


def test_key_words_excludes_small_and_time_words():
    text = "The quick brown fox jumps over the lazy dog next week."
    words = key_words(text)
    assert "the" not in words
    assert "quick" in words
    assert "next" not in words
    assert "week" not in words


def test_add_missing_commitments_finds_missed_slides():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    out = add_missing_commitments(n, t)
    assert [(a.owner, a.task) for a in out.action_items] == [("Priya", "Check the pricing page"), ("Sam", "Send the slides tomorrow")]
    assert out.action_items[1].quote == "I will send the slides tomorrow." and out.action_items[1].deadline == "Not specified"
    assert len(n.action_items) == 1


def test_add_missing_commitments_deduplicates_by_owner_and_words():
    bank = MeetingNotes(action_items=[{"task": "Call the printer", "owner": "Priya", "quote": "I'll call the printer."}])
    found = [a.task for a in add_missing_commitments(bank, "Priya: I'll call the printer.\nPriya: I'll call the bank.").action_items]
    assert found == ["Call the printer", "Call the bank"], ("only half of the key words are the same, so it is another task", found)
