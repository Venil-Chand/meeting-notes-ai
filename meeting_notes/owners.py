def normalize_owner(name: str | None) -> str:
    """Normalize an owner name to a consistent string.
    
    If the name is empty, whitespace-only, or vague (e.g., 'someone', 'we'),
    return 'Unassigned'. Otherwise, strip whitespace and return the name.
    """
    if not name or not name.strip():
        return "Unassigned"
    
    stripped = name.strip()
    vague_values = {"someone", "we", "the team", "tbd", "unknown"}
    if stripped.lower() in vague_values:
        return "Unassigned"
    
    return stripped
