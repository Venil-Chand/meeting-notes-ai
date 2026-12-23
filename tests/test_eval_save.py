import json
import tempfile
import os
from evaluation.run_eval import save_results


def test_save_results_writes_json():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.json")
        results = [{"name": "pricing", "model": "m", "score": {"owner_correct": 1}}]
        save_results(results, p)
        assert json.load(open(p, encoding="utf-8"))[0]["score"]["owner_correct"] == 1


def test_save_results_writes_indented_json():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.json")
        results = [{"name": "test", "model": "m", "score": {"owner_correct": 0}}]
        save_results(results, p)
        content = open(p, encoding="utf-8").read()
        assert "\n" in content


def test_save_results_handles_empty_list():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.json")
        save_results([], p)
        assert json.load(open(p, encoding="utf-8")) == []
