"""Evaluation runner for meeting notes generation."""
import argparse
import json
from pathlib import Path
from collections import Counter
from typing import Any

import requests
from meeting_notes.models import MeetingNotes
from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.ollama_client import OllamaClient, OllamaError
from evaluation.cases import load_cases
from evaluation.scoring import score_case


def run_eval(client: OllamaClient, model: str, cases) -> list[dict[str, Any]]:
    """Run the evaluation pipeline for a set of cases.

    Args:
        client: The Ollama client to use for generation.
        model: The model name to use.
        cases: A list of EvalCase objects to evaluate.

    Returns:
        A list of dicts with keys 'name', 'model', and 'score'.
        If generation fails, score is an empty dict.
    """
    results = []
    for c in cases:
        try:
            notes = generate_notes(c.transcript, client, model)
            score = score_case(c, notes)
        except (GenerationError, OllamaError):
            score = {}
        
        results.append({
            'name': c.name,
            'model': model,
            'score': score,
        })
    return results


def totals(results: list[dict[str, Any]]) -> dict[str, int]:
    """Sum all numeric score keys across results.

    Args:
        results: List of result dicts from run_eval.

    Returns:
        A dictionary with summed values for each numeric score key.
    """
    c = Counter()
    for r in results:
        c.update(r['score'])
    return dict(c)


def summary_table(results: list[dict[str, Any]]) -> str:
    """Generate a markdown table summarizing evaluation results.

    Args:
        results: List of result dicts from run_eval.

    Returns:
        A markdown-formatted string table.
    """
    lines = ['| Case | Action items | Owners | Deadlines | Decisions | False decisions | Open questions |']
    lines.append('|---|---|---|---|---|---|---|')

    for r in results:
        score = r['score']
        if not score:
            row = f"| {r['name']} | failed | | | | | |"
        else:
            action_items_str = f"{score.get('action_items_found', 0)}/{score.get('action_items_expected', 0)}"
            owners_str = f"{score.get('owner_correct', 0)}/{score.get('action_items_found', 0)}"
            deadlines_str = f"{score.get('deadline_correct', 0)}/{score.get('action_items_found', 0)}"
            decisions_str = f"{score.get('decisions_found', 0)}/{score.get('decisions_expected', 0)}"
            false_decisions_str = score.get('false_decisions', 0)
            open_questions_str = f"{score.get('open_questions_found', 0)}/{score.get('open_questions_expected', 0)}"

            row = f"| {r['name']} | {action_items_str} | {owners_str} | {deadlines_str} | {decisions_str} | {false_decisions_str} | {open_questions_str} |"

        lines.append(row)

    return '\n'.join(lines)


def save_results(results: list[dict[str, Any]], path: str) -> None:
    """Save evaluation results to a JSON file.

    Args:
        results: List of result dicts from run_eval.
        path: File path where results will be saved.
    """
    Path(path).write_text(json.dumps(results, indent=2), encoding='utf-8')


def main():
    """Run the evaluation with command line arguments."""
    parser = argparse.ArgumentParser(description='Run meeting notes evaluation')
    parser.add_argument('--model', type=str, required=True, help='Model name to use')
    args = parser.parse_args()

    client = OllamaClient(timeout=900)
    cases = load_cases()
    results = run_eval(client, args.model, cases)

    print(summary_table(results))


if __name__ == '__main__':
    main()
