import json
import tempfile
from pathlib import Path


from evaluation.cases import EvalCase, ExpectedItem, load_cases


def test_expected_item_fields():
    item = ExpectedItem(task_keywords=["pricing", "page"], owner="Priya", deadline="Friday")
    assert item.task_keywords == ["pricing", "page"]
    assert item.owner == "Priya"
    assert item.deadline == "Friday"


def test_eval_case_validation():
    case_data = {
        "name": "demo",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [["launch", "tuesday"]],
        "open_questions": [["redesign"]],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}]
    }
    c = EvalCase.model_validate(case_data)
    assert isinstance(c.action_items[0], ExpectedItem)
    assert c.action_items[0].owner == "Priya"
    assert c.name == "demo"
    assert c.transcript == "Priya: I'll check the pricing page by Friday."
    assert c.decisions == [["launch", "tuesday"]]
    assert c.open_questions == [["redesign"]]


def test_load_cases_order():
    with tempfile.TemporaryDirectory() as d:
        for name in ("b.json", "a.json"):
            Path(d, name).write_text(
                json.dumps({**{"name": name[0], "transcript": "", "decisions": [], "action_items": [], "open_questions": []}}),
                encoding="utf-8"
            )
        cases = load_cases(d)
        assert [x.name for x in cases] == ["a", "b"]


def test_load_cases_empty_folder():
    with tempfile.TemporaryDirectory() as d:
        cases = load_cases(d)
        assert cases == []
