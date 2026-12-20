import re


def quote_in_transcript(quote: str, transcript: str) -> bool:
    """Check if a quote appears in the transcript, tolerant of case, spacing and curly quotes.

    Args:
        quote: The text to search for.
        transcript: The full meeting transcript text.

    Returns:
        True if the quote (normalized) is found in the normalized transcript, False otherwise.
    """
    if not quote or not transcript:
        return False

    # Normalize curly quotes to straight quotes
    def normalize_quotes(text):
        return (
            text.replace('"', '"')
                 .replace('“', '"')
                 .replace('”', '"')
                 .replace('‘', "'")
                 .replace('’', "'")
        )

    # Normalize whitespace: collapse multiple spaces/newlines to single space, strip leading/trailing
    def normalize_whitespace(text):
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    normalized_quote = normalize_quotes(normalize_whitespace(quote.lower()))
    normalized_transcript = normalize_quotes(normalize_whitespace(transcript.lower()))

    return normalized_quote in normalized_transcript
