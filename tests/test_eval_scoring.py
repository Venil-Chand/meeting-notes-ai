from evaluation.cases import EvalCase
from evaluation.scoring import score_case
from meeting_notes.models import MeetingNotes


def test_t0209_07():
    case = EvalCase.model_validate({"name": "p", "transcript": "Priya: I'll check the pricing page by Friday.", "decisions": [], "open_questions": [["redesign"]],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}]})
    s = score_case(case, MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}],
                                      open_questions=[{"text": "Redesign the website?"}], decisions=[{"text": "Redesign the site"}]))
    assert (s["decisions_expected"], s["decisions_found"], s["false_decisions"], s["open_questions_expected"], s["open_questions_found"]) == (0, 0, 1, 1, 1)
    assert s["owner_correct"] == 1

    case = EvalCase.model_validate({"name": "q", "transcript": "Alex: Hi", "action_items": [], "open_questions": [["budget"]], "decisions": [["launch", "tuesday"], ["budget", "approved"]]})
    s = score_case(case, MeetingNotes(decisions=[{"text": "The Launch is on Tuesday"}, {"text": "Hire a designer"}]))
    got = (s["decisions_expected"], s["decisions_found"], s["false_decisions"], s["open_questions_expected"], s["open_questions_found"])
    assert got == (2, 1, 1, 1, 0), f"two decisions are expected, one of them is found and 'Hire a designer' is false: {got}"
