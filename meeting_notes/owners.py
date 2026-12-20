def normalize_owner(name: str | None) -> str:
    if not name or name.strip().lower() in ("someone", "we", "the team", "tbd", "unknown"):
        return "Unassigned"
    return name.strip()
