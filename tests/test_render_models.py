from meeting_notes.render import results_sections
from meeting_notes.models import MeetingNotes


def test_results_sections_with_meeting_notes_object():
    n = MeetingNotes(
        summary="Pricing.",
        action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday"}],
        open_questions=[{"text": "Redesign?"}]
    )
    s = dict(results_sections(n))
    assert s["Action items"] == ["Check the pricing page — Owner: Priya; Deadline: Friday"]
    assert s["Decisions"] == ["None recorded."]
    assert s["Open questions"] == ["Redesign?"]


def test_results_sections_with_dict():
    notes = {
        "summary": "Budget review.",
        "decisions": [{"text": "Approve Q3 budget."}],
        "action_items": [],
        "open_questions": []
    }
    s = dict(results_sections(notes))
    assert s["Summary"] == ["Budget review."]
    assert s["Decisions"] == ["Approve Q3 budget."]
    assert s["Action items"] == ["None recorded."]
    assert s["Open questions"] == ["None recorded."]


def test_results_sections_empty_meeting_notes():
    n = MeetingNotes()
    s = dict(results_sections(n))
    assert s["Summary"] == ["None recorded."]
    assert s["Decisions"] == ["None recorded."]
    assert s["Action items"] == ["None recorded."]
    assert s["Open questions"] == ["None recorded."]


def test_results_sections_with_model_dump_method():
    class FakeNotes:
        def model_dump(self):
            return {
                "summary": "Fake notes.",
                "decisions": [],
                "action_items": [{"task": "Fake task", "owner": "Alice", "deadline": "Tomorrow"}],
                "open_questions": []
            }

    n = FakeNotes()
    s = dict(results_sections(n))
    assert s["Summary"] == ["Fake notes."]
    assert s["Action items"] == ["Fake task — Owner: Alice; Deadline: Tomorrow"]
