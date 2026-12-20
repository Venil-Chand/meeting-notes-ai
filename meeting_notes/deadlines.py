import re


def normalize_deadline(text):
    """
    Normalize a deadline string to a consistent format.
    
    - If text is None or empty/whitespace-only, return "Not specified".
    - Strip leading/trailing whitespace.
    - Lowercase the first word if it's a preposition like 'by' and remove it.
    - Preserve relative deadlines (e.g., 'next Friday') as spoken except for the leading preposition.
    
    Args:
        text (str | None): The input deadline text.
        
    Returns:
        str: Normalized deadline string.
    """
    if not text:
        return "Not specified"
    
    # Normalize whitespace
    text = text.strip()
    
    if not text:
        return "Not specified"

    # Define prepositions to remove at the start
    prepositions_to_remove = {'by', 'on', 'in', 'at', 'before', 'after', 'until'}
    
    lower_text = text.lower()
    
    # Check for common prepositions at the start that should be removed
    if lower_text.startswith(tuple(prepositions_to_remove)):
        # Remove the preposition and keep the rest exactly as is, preserving original casing of remaining part
        # We need to split only on the first word boundary to remove the preposition
        first_word_end = text.lower().find(' ') + 1 if ' ' in lower_text else len(text)
        # Actually, we should find where the first word ends in the original string based on whitespace
        # But simpler: just split by maxsplit=1 on the lowercase version and reconstruct with remaining part
        
        # Find the end of the first word (which is the preposition)
        # We'll use regex to match a word at the start that is in our set
        match = re.match(r'^\s*(by|on|in|at|before|after|until)\s+', text, re.IGNORECASE)
        if match:
            remaining_text = text[match.end():]
            # Preserve original casing of remaining part
            return remaining_text
        
    # If no preposition matched or the logic above didn't catch it, just return stripped text
    # The acceptance tests expect "By next Friday" -> "next Friday"
    # Our current logic handles this. Let's make sure we handle mixed case properly
    
    return text
