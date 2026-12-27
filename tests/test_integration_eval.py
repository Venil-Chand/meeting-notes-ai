import os
import pytest
from evaluation.cases import load_cases
from evaluation.run_eval import run_eval, summary_table
from meeting_notes.ollama_client import OllamaClient


@pytest.mark.ollama
def test_ollama_evaluation_runs_and_prices_correct():
    """Integration test: run real inference against Ollama and verify the pricing case."""
    model = os.environ.get("OLLAMA_MODEL")
    assert model, "this check needs a real local model"

    client = OllamaClient(timeout=900)
    cases = load_cases()
    results = run_eval(client, model, cases)
    
    table_text = summary_table(results)
    print(table_text)  # -s flag ensures this appears in pytest output
    
    pricing_result = next(r['score'] for r in results if r['name'] == 'pricing')
    
    assert pricing_result['owner_correct'] == 1, f"Pricing case owner incorrect: {pricing_result}"
    assert pricing_result['deadline_correct'] == 1, f"Pricing case deadline incorrect: {pricing_result}"
    assert pricing_result['false_decisions'] == 0, f"Pricing case has false decisions: {pricing_result}"


@pytest.mark.ollama
def test_ollama_evaluation_main_command():
    """Integration test: run the main command and verify output contains table."""
    model = os.environ.get("OLLAMA_MODEL")
    assert model, "this check needs a real local model"

    client = OllamaClient(timeout=900)
    cases = load_cases()
    results = run_eval(client, model, cases)
    
    table_text = summary_table(results)
    print(table_text)  # -s flag ensures this appears in pytest output
    
    assert "| pricing |" in table_text, "Pricing case not found in table output"


@pytest.mark.ollama
def test_ollama_evaluation_skips_when_model_unset():
    """Integration test: ensure the test skips when OLLAMA_MODEL is unset."""
    if "OLLAMA_MODEL" not in os.environ:
        pytest.skip("OLLAMA_MODEL not set")


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v", "-s"])
