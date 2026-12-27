import argparse
from collections import Counter
from evaluation.cases import load_cases
from evaluation.scoring import score_case
from meeting_notes.ollama_client import OllamaClient, OllamaError
from meeting_notes.pipeline import GenerationError, generate_notes


def run_eval(client, model, cases):
    results = []
    for c in cases:
        try:
            notes = generate_notes(c.transcript, client, model)
            score = score_case(c, notes)
        except (GenerationError, OllamaError):
            score = {}
        results.append({'name': c.name, 'model': model, 'score': score})
    return results


def score_row(name, s):
    if not s:
        return f'| {name} | failed' + ' |' * 8
    cells = [
        name,
        f"{s['action_items_found']}/{s['action_items_expected']}",
        f"{s['owner_correct']}/{s['action_items_expected']}",
        f"{s['deadline_correct']}/{s['action_items_expected']}",
        str(s['extra_action_items']),
        f"{s['quotes_verified']}/{s['quotes_total']}",
        f"{s['decisions_found']}/{s['decisions_expected']}",
        str(s['false_decisions']),
        f"{s['open_questions_found']}/{s['open_questions_expected']}",
    ]
    return '| ' + ' | '.join(cells) + ' |'


def summary_table(results):
    header = '| Case | Action items | Owners | Deadlines | Extra tasks | Quotes | Decisions | False decisions | Open questions |'
    separator = '|' + ' --- |' * 9
    rows = [header, separator]
    for r in results:
        rows.append(score_row(r['name'], r['score']))
    
    scores = [r['score'] for r in results if r['score']]
    if len(scores) > 1:
        total = Counter()
        for s in scores:
            total.update(s)
        rows.append(score_row(f'Total ({len(scores)} of {len(results)} cases)', total))
    
    return '\n'.join(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    args = parser.parse_args()
    client = OllamaClient(timeout=900)
    results = run_eval(client, args.model, load_cases())
    print(summary_table(results))


if __name__ == '__main__':
    main()
