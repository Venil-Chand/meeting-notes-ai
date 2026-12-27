def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"


def count_label(n: int, singular: str, plural: str) -> str:
    return f'{n} {singular if n == 1 else plural}'


def results_sections(notes: dict) -> list[tuple[str, list[str]]]:
    if hasattr(notes, 'model_dump'):
        notes = notes.model_dump()

    summary = notes.get("summary", "")
    decisions = notes.get("decisions", [])
    action_items = notes.get("action_items", [])
    open_questions = notes.get("open_questions", [])

    lines_summary = [summary] if summary else []
    lines_decisions = [d["text"] for d in decisions] if decisions else []
    lines_action_items = [format_action_item(a) for a in action_items] if action_items else []
    lines_open_questions = [q["text"] for q in open_questions] if open_questions else []

    def normalize(lines):
        return ["None recorded."] if not lines else lines

    return [
        ("Summary", normalize(lines_summary)),
        ("Decisions", normalize(lines_decisions)),
        ("Action items", normalize(lines_action_items)),
        ("Open questions", normalize(lines_open_questions)),
    ]
