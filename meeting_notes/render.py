def format_action_item(item: dict) -> str:
    return f"{item['task']} — Owner: {item['owner']}; Deadline: {item['deadline']}"
