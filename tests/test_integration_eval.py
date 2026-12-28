import os

import pytest

from evaluation.cases import load_cases
from evaluation.run_eval import run_eval, summary_table
from meeting_notes.ollama_client import OllamaClient


pytestmark = pytest.mark.ollama


def test_run_eval_with_ollama():
    """Run the full evaluation suite against a real local Ollama model."""
    if not os.environ.get("OLLAMA_MODEL"):
        pytest.skip("OLLAMA_MODEL environment variable is not set")

    client = OllamaClient(timeout=900)
    model = os.environ["OLLAMA_MODEL"]
    cases = load_cases()

    results = run_eval(client, model, cases)
    print(summary_table(results))

    pricing_score = next(r["score"] for r in results if r["name"] == "pricing")
    assert pricing_score["owner_correct"] == 1
    assert pricing_score["deadline_correct"] == 1
    assert pricing_score["false_decisions"] == 0


def test_summary_table_is_printed():
    """Ensure the summary table is printed when running the evaluation."""
    if not os.environ.get("OLLAMA_MODEL"):
        pytest.skip("OLLAMA_MODEL environment variable is not set")

    client = OllamaClient(timeout=900)
    model = os.environ["OLLAMA_MODEL"]
    cases = load_cases()

    results = run_eval(client, model, cases)
    table = summary_table(results)

    assert "| pricing |" in table


def test_other_cases_are_information():
    """Other cases are processed but not asserted on."""
    if not os.environ.get("OLLAMA_MODEL"):
        pytest.skip("OLLAMA_MODEL environment variable is not set")

    client = OllamaClient(timeout=900)
    model = os.environ["OLLAMA_MODEL"]
    cases = load_cases()

    results = run_eval(client, model, cases)

    assert all(r["name"] in ["pricing", "launch", "office", "long_meeting", "questions", "reassignment", "deadlines", "withdrawn"] for r in results)
