import json
import re


from evaluation.cases import EvalCase


def test_doc_exists():
    """Ensure docs/evaluation.md exists and is readable."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    assert len(text) > 0


def test_doc_contains_required_sections_and_strings():
    """Check that the doc contains all required headings and strings."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    for needle in ("# Evaluation", "python -m evaluation.run_eval --model", "evaluation/cases", "owner_correct", "false_decisions", "quotes_verified", "## Adding a case"):
        assert needle in text, needle


def test_doc_contains_valid_example_case():
    """Extract the example JSON block and validate it as an EvalCase."""
    text = open("docs/evaluation.md", encoding="utf-8").read()
    blocks = re.findall(r"```json\n(.*?)```", text, re.S)
    assert blocks, "show one complete example case in a ```json block"
    case = EvalCase.model_validate(json.loads(blocks[0]))
    said = case.transcript.lower()
    missing = [w for words in [*case.decisions, *case.open_questions, *(a.task_keywords for a in case.action_items)] for w in words if w.lower() not in said]
    assert case.action_items and not missing, f"these expected words do not stand in the transcript of the example: {missing}"
