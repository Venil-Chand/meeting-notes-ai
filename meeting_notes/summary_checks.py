import re


def unsupported_numbers(summary: str, transcript: str) -> list[str]:
    """Return numbers in summary whose digit sequences (without commas) are not found in transcript.
    
    Matches integers and decimals like 4,500 or 2.5. Compares the normalized form (no commas)
    against all matches from the transcript. Returns original spelling of unsupported numbers.
    """
    def find_numbers(text: str) -> list[str]:
        return re.findall(r'\d[\d,]*(?:\.\d+)?', text)

    summary_nums = find_numbers(summary)
    transcript_nums = find_numbers(transcript)
    
    transcript_set = {n.replace(',', '') for n in transcript_nums}
    
    result = []
    seen = set()
    for num in summary_nums:
        normalized = num.replace(',', '')
        if normalized not in transcript_set and normalized not in seen:
            result.append(num)
            seen.add(normalized)
    
    return result


def unknown_names(summary: str, transcript: str) -> list[str]:
    """Return capitalised words from the summary that do not occur anywhere in the transcript.
    
    Compares case-insensitively, returns original spelling from summary, in order without repeats.
    """
    GROUP_WORDS = {'everyone', 'everybody', 'nobody', 'someone', 'they', 'we', 'it', 
                   'participants', 'attendees', 'members', 'all', 'both', 'others', 
                   'team', 'group', 'meeting', 'discussion'}
    
    PERSON = re.compile(r'\s+(?:(?:will|agreed|said|asked|suggested|offered|promised|confirmed|proposed)\b|and [A-Z])')
    
    words = set(w.lower() for w in re.findall(r'[A-Za-z]+', transcript))
    result = []
    seen = set()
    
    sentences = split_sentences(summary)
    for sentence in sentences:
        words_in_sentence = re.findall(r'\b[A-Z][a-z]+\b', sentence)
        for word in words_in_sentence:
            if sentence.startswith(word):
                rest = sentence[len(word):]
                
                skip_group = word.lower() in GROUP_WORDS
                skip_person = PERSON.match(rest) is None
                
                if skip_group or skip_person:
                    continue
            
            if word.lower() not in words and word.lower() not in seen:
                result.append(word)
                seen.add(word.lower())
        else:
            for word in words_in_sentence:
                if sentence.startswith(word):
                    rest = sentence[len(word):]
                    
                    skip_group = word.lower() in GROUP_WORDS
                    skip_person = PERSON.match(rest) is None
                    
                    if not (skip_group or skip_person):
                        if word.lower() not in words and word.lower() not in seen:
                            result.append(word)
                            seen.add(word.lower())
    
    return result


def split_sentences(text: str) -> list[str]:
    """Split text into sentences, stripping whitespace and dropping empty pieces.
    
    Splits after . ! or ? followed by whitespace.
    """
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]


def hedged_sentences(transcript: str) -> list[str]:
    """Return sentences from the transcript that contain uncertainty cues.
    
    Checks each speaker turn for sentences containing 'maybe', 'might', not sure, 
    possibly', 'perhaps', 'could' or 'what if'. Uses whole-word matching for 'might' and 'could'.
    Returns sentences without speaker labels or surrounding double quotes.
    """
    from meeting_notes.speakers import split_turns
    
    CUES = {'maybe', 'not sure', 'possibly', 'perhaps', 'what if'}
    
    turns = split_turns(transcript)
    result = []
    
    for _, text in turns:
        text = text.strip().strip('"')
        sentences = split_sentences(text)
        
        for s in sentences:
            s_lower = s.lower()
            # Check for 'not sure' first as it's two words
            if 'not sure' in s_lower:
                result.append(s.strip('"'))
                continue
            
            # Use whole-word matching for 'might' and 'could'
            if re.search(r'\bmight\b', s_lower) or re.search(r'\bcould\b', s_lower):
                result.append(s.strip('"'))
                continue
            
            # Check single-word cues
            found = False
            for cue in CUES:
                if cue == 'not sure':
                    continue  # Already handled above
                if cue in s_lower:
                    found = True
                    break
            
            if found:
                result.append(s.strip('"'))
    
    return result


def overstated(summary: str, transcript: str) -> list[str]:
    """Return summary sentences that are more certain than the meeting.
    
    A sentence is considered overstated if:
    1. It contains a certainty word (decided, agreed, will, confirmed)
    2. It does not contain any hedge words (maybe, might, should, could, perhaps, possibly)
    3. It shares at least one key word (5+ letters, not a hedge word) with a hedged sentence from the transcript
    
    Returns original spelling of matching sentences from summary, in order without repeats.
    """
    CERTAINTY_WORDS = {'decided', 'agreed', 'will', 'confirmed'}
    HEDGE_WORDS = {'maybe', 'might', 'should', 'could', 'perhaps', 'possibly'}
    
    def get_key_words(text: str) -> set[str]:
        words = re.findall(r'[a-z]+', text.lower())
        return {w for w in words if len(w) >= 5 and w not in HEDGE_WORDS}
    
    hedged_sentences_list = hedged_sentences(transcript)
    transcript_key_words = set()
    for sent in hedged_sentences_list:
        transcript_key_words.update(get_key_words(sent))
    
    summary_sentences = split_sentences(summary)
    result = []
    seen = set()
    
    for s in summary_sentences:
        s_lower = s.lower()
        
        # Check if sentence contains certainty words
        has_certainty = any(word in s_lower for word in CERTAINTY_WORDS)
        if not has_certainty:
            continue
        
        # Check if sentence does not contain hedge words
        has_hedge = any(word in s_lower for word in HEDGE_WORDS)
        if has_hedge:
            continue
        
        # Check if sentence shares a key word with hedged sentences
        summary_key_words = get_key_words(s)
        shared_keys = summary_key_words & transcript_key_words
        
        if not shared_keys:
            continue
        
        # Add original spelling if not already added
        result.append(s.strip('"'))
        seen.add(s.lower())
    
    return result


def limit_sentences(text: str, n: int = 5) -> str:
    """Limit text to the first n sentences joined with single spaces."""
    sentences = split_sentences(text)
    return ' '.join(sentences[:n])


def summary_warnings(summary: str, transcript: str) -> list[str]:
    """Return a list of plain-language warnings about unsupported numbers, unknown names, and overstated claims.
    
    Each warning mentions the issue and provides context from the summary or transcript.
    """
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
