def normalize_owner(name):
    if name is None or name.strip() == "" or name.lower() in {"someone", "we", "the team", "tbd", "unknown"}:
        return "Unassigned"
    return name.strip()
