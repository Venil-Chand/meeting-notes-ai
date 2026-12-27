import contextlib
import io
import sys
from unittest.mock import patch


import evaluation.run_eval as command
from evaluation.run_eval import run_eval, summary_table
from evaluation.cases import load_cases
from meeting_notes.fake_client import FakeOllamaClient


def pricing():
    return [c for c in load_cases() if c.name == "pricing"]


def cells(line):
    return [c.strip() for c in line.strip()[1:-1].split("|")]


class TestRunEval:
    def test_run_eval_with_fake_client(self):
        results = run_eval(FakeOllamaClient(), "fake-model", pricing())
        assert results[0]["name"] == "pricing"
        assert results[0]["score"]["owner_correct"] == 1

    def test_summary_table_header(self):
        table = summary_table([]).splitlines()
        assert cells(table[0]) == [
            "Case",
            "Action items",
            "Owners",
            "Deadlines",
            "Extra tasks",
            "Quotes",
            "Decisions",
            "False decisions",
            "Open questions",
        ]

    def test_summary_table_row_with_scores(self):
        score = {
            "action_items_expected": 9,
            "action_items_found": 8,
            "owner_correct": 7,
            "deadline_correct": 6,
            "extra_action_items": 5,
            "quotes_total": 4,
            "quotes_verified": 3,
            "decisions_expected": 22,
            "decisions_found": 21,
            "false_decisions": 2,
            "open_questions_expected": 12,
            "open_questions_found": 11,
        }
        row = summary_table([{"name": "demo", "model": "m", "score": score}]).splitlines()[2]
        assert cells(row) == ["demo", "8/9", "7/9", "6/9", "5", "3/4", "21/22", "2", "11/12"]

    def test_summary_table_row_with_failed_score(self):
        failed = run_eval(FakeOllamaClient(broken=True), "fake-model", pricing())
        assert failed[0]["score"] == {}
        row = summary_table(failed).splitlines()[-1]
        assert cells(row) == ["pricing", "failed"] + [""] * 7

    def test_main_prints_all_cases(self):
        with patch.object(sys, 'argv', ['run_eval', '--model', 'fake-model']):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                command.main()
            shown = [cells(line)[0] for line in out.getvalue().splitlines() if line.startswith("|")]
            assert all(c.name in shown for c in load_cases()), ("the command prints one row for every case", shown)
