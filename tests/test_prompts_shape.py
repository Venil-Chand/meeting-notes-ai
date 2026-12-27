import json
from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_shape_sentence():
    lines = [line.strip() for line in SYSTEM_PROMPT.splitlines() if line.strip()]
    at = [i for i, line in enumerate(lines) if "as many entries in each list as the meeting has" in line]
    assert len(at) == 1, f"the sentence about the shape stands in SYSTEM_PROMPT once, not {len(at)} times"


def test_system_prompt_json_example():
    lines = [line.strip() for line in SYSTEM_PROMPT.splitlines() if line.strip()]
    at = [i for i, line in enumerate(lines) if "as many entries in each list as the meeting has" in line]
    line = (lines[at[0] + 1:] or [""])[0]
    assert line.startswith("{") and line.endswith("}"), f"directly below this sentence stands the whole JSON example on one line, not: {line!r}"
    shape = json.loads(line)
    fields = {"decisions": ["text", "quote"], "action_items": ["task", "owner", "deadline", "quote"], "open_questions": ["text", "quote"]}
    assert list(shape) == ["summary", *fields], list(shape)
    for name, keys in fields.items():
        assert [list(entry) for entry in shape[name]] == [keys, keys], f"{name} shows two entries with the fields {keys}, not {shape[name]}"
        assert all(value == "..." for entry in shape[name] for value in entry.values()), f"every value is '...', not {shape[name]}"
    assert shape["summary"] == "...", shape["summary"]


def test_system_prompt_rules_preserved():
    for phrase in ("Unassigned", "Not specified", "exact words", "confirmed", "next Friday"):
        assert phrase in SYSTEM_PROMPT, f"the rules above stay; this is missing now: {phrase}"
