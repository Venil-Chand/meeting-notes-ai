import re


def unsupported_numbers(summary: str, transcript: str) -> list[str]:
    """Return numbers in summary that do not appear in transcript (without commas)."""
    def find_numbers(text: str) -> list[tuple[str, str]]:
        # Returns tuples of (original_string, normalized_string_without_commas)
        return [(m.group(), re.sub(r',', '', m.group())) for m in re.finditer(r'\d[\d,]*(?:\.\d+)?', text)]

    # Use a set for O(1) lookup of exact digit sequences from the transcript (normalized)
    transcript_nums = {norm for _, norm in find_numbers(transcript)}
    
    result = []
    seen_norms = set()
    for orig, norm in find_numbers(summary):
        if norm not in transcript_nums and norm not in seen_norms:
            result.append(orig)
            seen_norms.add(norm)
    return result


def unknown_names(summary: str, transcript: str) -> list[str]:
    """Return capitalised words from summary that do not occur in transcript (case-insensitive)."""
    GROUP_WORDS = {'everyone', 'everybody', 'nobody', 'someone', 'they', 'we', 'it', 'participants', 'attendees', 'members', 'all', 'both', 'others', 'team', 'group', 'meeting', 'discussion'}
    PERSON = re.compile(r'([A-Z][a-z]+)\s+(?:(?:will|agreed|said|asked|suggested|offered|promised|confirmed|proposed)\b|and [A-Z])')

    # Build a set of all lowercase words found in the transcript
    words = set(w.lower() for w in re.findall(r'[A-Za-z]+', transcript))

    result = []
    seen_norms = set()

    for sentence in split_sentences(summary):
        names = re.findall(r'(?<!^)\b[A-Z][a-z]+\b', sentence)
        first_match = PERSON.match(sentence)
        if first_match and first_match[1].lower() not in GROUP_WORDS:
            names.insert(0, first_match[1])

        for name in names:
            norm = name.lower()
            if norm not in words and norm not in seen_norms:
                result.append(name)
                seen_norms.add(norm)
    return result


def split_sentences(text: str) -> list[str]:
    """Split text into sentences, stripping each and dropping empty pieces."""
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


CUES = {'maybe', 'might', 'not sure', 'possibly', 'perhaps', 'could', 'what if'}


def hedged_sentences(transcript: str) -> list[str]:
    """Return sentences from speakers' turns containing uncertainty cues."""
    from meeting_notes.speakers import split_turns

    result = []
    for speaker, text in split_turns(transcript):
        # Strip surrounding double quotes from the turn text
        clean_text = text.strip().strip('"')
        sentences = split_sentences(clean_text)
        for s in sentences:
            if any(cue in s.lower() for cue in CUES):
                result.append(s.strip('"'))
    return result


def summary_warnings(summary: str, transcript: str) -> list[str]:
    """Return plain-language warnings about unsupported numbers, unknown names, overstated certainty, and length."""
    messages = []

    if len(split_sentences(summary)) > 5:
        messages.append('The summary is longer than 5 sentences.')

    for n in unsupported_numbers(summary, transcript):
        messages.append(f'The number {n} does not appear in the transcript.')

    for name in unknown_names(summary, transcript):
        messages.append(f'{name} is not mentioned in the transcript.')

    for s in overstated(summary, transcript):
        messages.append(f'This sounds more certain than the meeting: {s}')

    return messages


def overstated(summary: str, transcript: str) -> list[str]:
    """Return summary sentences that are more certain than the meeting."""

    # Certainty words to look for as whole words
    CERTAINTY_WORDS = {'decided', 'agreed', 'will', 'confirmed'}

    # Hedge words to exclude from key word matching
    HEDGE_WORDS = {'maybe', 'might', 'should', 'could', 'perhaps', 'possibly'}

    # Split summary into sentences
    summary_sentences = split_sentences(summary)

    # Get hedged sentences from the transcript
    hedged_transcript_sentences = hedged_sentences(transcript)

    # Collect key words from all hedged sentences, then remove words from confirmed decisions
    from meeting_notes.decisions import classify_statement
    from meeting_notes.speakers import split_turns

    all_hedged_words = set()
    for s in hedged_transcript_sentences:
        all_hedged_words.update(w.lower() for w in re.findall(r'[a-z]+', s.lower())
                                if len(w) >= 5 and w not in HEDGE_WORDS)

    # Remove words from confirmed decisions
    for speaker, text in split_turns(transcript):
        sentences = split_sentences(text)
        for sentence in sentences:
            if classify_statement(sentence) == 'decision':
                all_hedged_words.difference_update(w.lower() for w in re.findall(r'[a-z]+', sentence.lower()))

    overstated_sentences = []

    for sent in summary_sentences:
        sent_lower = sent.lower()

        # Check if sentence contains a certainty word as a whole word
        words = set(re.findall(r"[a-z']+", sent_lower))
        has_certainty = bool(words & CERTAINTY_WORDS)

        # Check if sentence contains a hedge word
        has_hedge = any(hedge in sent_lower for hedge in CUES)

        # If it has a hedge word, skip it (it's not overstated, just hedged)
        if has_hedge:
            continue

        # Extract key words: 5+ letters, not a hedge word
        key_words = {w for w in re.findall(r'[a-z]+', sent_lower)
                     if len(w) >= 5 and w not in HEDGE_WORDS}

        # Check if any key word appears in the remaining set of hedged words
        shares_key_word = bool(key_words & all_hedged_words)

        # If sentence is certain, has no hedge, and shares a key word with a hedged sentence
        if has_certainty and shares_key_word:
            overstated_sentences.append(sent)

    return overstated_sentences
