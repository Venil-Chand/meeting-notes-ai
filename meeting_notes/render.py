def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def results_sections(notes: dict) -> list[tuple[str, list[str]]]:
    summary = notes.get("summary", "")
    decisions = notes.get("decisions", [])
    action_items = notes.get("action_items", [])
    open_questions = notes.get("open_questions", [])

    lines_summary = [summary] if summary else ["None recorded."]
    lines_decisions = [d["text"] for d in decisions] if decisions else ["None recorded."]
    lines_actions = [format_action_item(a) for a in action_items] if action_items else ["None recorded."]
    lines_questions = [q["text"] for q in open_questions] if open_questions else ["None recorded."]

    return [
        ("Summary", lines_summary),
        ("Decisions", lines_decisions),
        ("Action items", lines_actions),
        ("Open questions", lines_questions),
    ]
