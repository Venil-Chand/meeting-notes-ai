def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def results_sections(notes: dict) -> list[tuple[str, list[str]]]:
    summary_lines = [notes.get("summary", "")] if notes.get("summary") else []
    decisions_lines = [d["text"] for d in notes.get("decisions", [])]
    action_items_lines = [format_action_item(a) for a in notes.get("action_items", [])]
    open_questions_lines = [q["text"] for q in notes.get("open_questions", [])]

    def format_section(lines: list) -> list[str]:
        if not lines:
            return ["None recorded."]
        return lines

    return [
        ("Summary", format_section(summary_lines)),
        ("Decisions", format_section(decisions_lines)),
        ("Action items", format_section(action_items_lines)),
        ("Open questions", format_section(open_questions_lines)),
    ]
