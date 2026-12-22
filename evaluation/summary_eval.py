"""Summary evaluation utilities."""


def fact_coverage(summary: str, facts: list[list[str]]) -> float:
    """Calculate the fraction of keyword facts covered in a summary.

    Each fact is a list of keywords that must all appear (case-insensitive).
    Returns 1.0 if no facts are provided or if all facts are fully covered.
    Returns the fraction of facts where all keywords appear in the summary.

    Args:
        summary: The text of the summary to evaluate.
        facts: A list of fact lists, where each inner list contains required keywords.

    Returns:
        A float between 0.0 and 1.0 representing the fraction of facts covered.
    """
    if not facts:
        return 1.0

    low = summary.lower()
    covered_count = sum(1 for fact in facts if all(k.lower() in low for k in fact))
    return covered_count / len(facts)
