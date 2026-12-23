import json
import os
from pathlib import Path

def test_summary_cases_structure():
    cases = json.load(open("evaluation/summary_cases.json", encoding="utf-8"))
    assert len(cases) >= 3
    for c in cases:
        assert c["name"] and c["facts"]
        low = c["transcript"].lower()
        assert all(k.lower() in low for f in c["facts"] for k in f), c["name"]

def test_summary_cases_file_exists():
    path = Path("evaluation/summary_cases.json")
    assert path.exists()

def test_summary_cases_json_valid():
    try:
        json.load(open("evaluation/summary_cases.json", encoding="utf-8"))
    except json.JSONDecodeError:
        raise AssertionError("evaluation/summary_cases.json is not valid JSON")
