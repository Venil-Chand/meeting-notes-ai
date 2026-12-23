import re
from typing import List, Tuple

from meeting_notes.speakers import split_turns


SMALL_TALK = (
    "how are you",
    "can everyone hear me",
    "can you hear me",
    "can you see my screen",
    "any questions",
    "ready",
    "shall we start",
    "is everyone here",
    "any updates",
    "shall we wrap up",
    "anything else",
    "is that everything",
    "did everyone get that"
)


def is_small_talk(question: str) -> bool:
    """Check if a question is small talk.
    
    Args:
        question: The question text to check.
        
    Returns:
        True if the lower-cased, stripped question starts with any small talk phrase.
    """
    return question.strip().lower().startswith(SMALL_TALK)


def find_questions(transcript: str) -> List[Tuple[str, str]]:
    """Find all questions in a transcript with their speakers.
    
    Args:
        transcript: The full meeting transcript text.
        
    Returns:
        A list of (speaker, question) tuples for sentences ending in '?'.
        Surrounding double quotes are stripped from the question text.
    """
    if not transcript.strip():
        return []
    
    result = []
    for speaker, text in split_turns(transcript):
        # Split text into sentences by punctuation followed by whitespace
        sentences = re.split(r'(?<=[.!?])\s+', text.strip().strip('"'))
        
        for s in sentences:
            s = s.strip().strip('"')
            if s.endswith('?') and not is_small_talk(s):
                result.append((speaker, s))
    
    return result


def answered_later(question: str, transcript: str) -> bool:
    """Check if a question was answered later in the meeting.
    
    Args:
        question: The question text to check for answers.
        transcript: The full meeting transcript.
        
    Returns:
        True if a turn after the one containing the question, by a different speaker,
        starts with yes/no/yeah/yep/nope/sure/definitely/correct/right/exactly or contains 
        a key word of the question (4+ letters, not common) together with agreed/decided/let's go with/we will/we'll.
    """
    turns = split_turns(transcript)
    
    if not turns:
        return False
    
    # Normalize question for matching
    question_lower = question.lower().strip()
    
    # Find the first turn that contains the question
    i = None
    asker = None
    for idx, (speaker, text) in enumerate(turns):
        if question_lower in text.lower():
            i = idx
            asker = speaker
            break
    
    if i is None:
        return False
    
    # Common words to exclude from key word matching
    COMMON = {'which', 'what', 'should', 'would', 'could', 'there', 'about', 'with', 'this', 'that'}
    
    # Decision phrases
    DECISION_PHRASES = ['agreed', 'decided', "let's go with", "we will", "we'll"]
    
    # Answer starters - whole words only
    ANSWER_STARTERS = {'yes', 'no', 'yeah', 'yep', 'nope', 'sure', 'definitely', 'correct', 'right', 'exactly'}
    
    # Phrases that indicate no answer (unsure)
    UNSURE_PHRASES = [
        'not sure', 'don\'t know', 'no idea', 
        'let me check', 'come back to', 'next week', 'next meeting'
    ]
    
    # Check turns after the question turn
    for j, (speaker, text) in enumerate(turns[i + 1:], start=i + 1):
        # Must be a different speaker
        if speaker == asker:
            continue
        
        text_lower = text.lower()
        
        # Skip texts containing unsure phrases
        if any(phrase in text_lower for phrase in UNSURE_PHRASES):
            continue
        
        # For the very first of these texts only (j == i + 1), check first word
        if j == i + 1:
            stripped_text = text.strip().lower()
            match = re.match(r'[a-z]+', stripped_text)
            if match:
                first_word = match.group()
                if first_word in ANSWER_STARTERS:
                    return True
        
        # For every text (including subsequent ones), check key word + decision phrase
        # Extract words from the question (4+ letters, not common)
        question_words = set()
        for word in re.findall(r'\b\w{4,}\b', question_lower):
            if word not in COMMON:
                question_words.add(word)
        
        # Check if any key word appears with a decision phrase
        text_words = set(re.findall(r'\b\w{4,}\b', text_lower))
        
        for kw in question_words:
            if kw in text_words:
                has_decision = any(phrase in text_lower for phrase in DECISION_PHRASES)
                if has_decision:
                    return True
    
    return False


def open_questions_in(transcript: str):
    """Return OpenQuestion items for questions that were not answered later, plus implicit ones.
    
    Args:
        transcript: The full meeting transcript.
        
    Returns:
        A list of OpenQuestion objects with text and quote fields set to the question text.
        Includes explicit questions (ending in '?') not answered later, and implicit 
        statements containing phrases like 'still need to figure out', 'not sure whether', 
        'unclear', or 'decide about/on ... after/later/next'.
    """
    from meeting_notes.models import OpenQuestion
    
    result = []
    
    # Process explicit questions first (ending in '?')
    for speaker, text in split_turns(transcript):
        sentences = re.split(r'(?<=[.!?])\s+', text.strip().strip('"'))
        
        for s in sentences:
            s = s.strip().strip('"')
            if s.endswith('?'):
                # Check if small talk
                if is_small_talk(s):
                    continue
                
                # Check if answered later
                if not answered_later(s, transcript):
                    result.append(OpenQuestion(text=s, quote=s))
    
    # Process implicit questions (statements with specific patterns)
    for speaker, text in split_turns(transcript):
        sentences = re.split(r'(?<=[.!?])\s+', text.strip().strip('"'))
        
        for s in sentences:
            s = s.strip().strip('"')
            low = s.lower()
            
            # Check for implicit question patterns
            is_implicit = False
            
            if any(c in low for c in ('still need to figure out', 'not sure whether', 'unclear')):
                is_implicit = True
            
            if re.search(r'decide (about|on)\b.*\b(after|later|next)\b', low):
                is_implicit = True
            
            if is_implicit:
                result.append(OpenQuestion(text=s, quote=s))
    
    return result


def open_implicit_questions_in(transcript: str):
    """Return OpenQuestion items for sentences that are phrased as statements but imply an open question.
    
    Args:
        transcript: The full meeting transcript.
        
    Returns:
        A list of OpenQuestion objects with text and quote fields set to the sentence text.
    """
    from meeting_notes.models import OpenQuestion
    
    result = []
    for speaker, text in split_turns(transcript):
        # Split text into sentences by punctuation followed by whitespace
        sentences = re.split(r'(?<=[.!?])\s+', text.strip().strip('"'))
        
        for s in sentences:
            s = s.strip().strip('"')
            low = s.lower()
            
            # Check for implicit question patterns
            is_implicit = False
            
            if any(c in low for c in ('still need to figure out', 'not sure whether', 'unclear')):
                is_implicit = True
            
            if re.search(r'decide (about|on)\b.*\b(after|later|next)\b', low):
                is_implicit = True
            
            if is_implicit:
                result.append(OpenQuestion(text=s, quote=s))
    
    return result


def open_questions_in_full(transcript: str):
    """Return all OpenQuestion items (explicit questions and implicit ones).
    
    Args:
        transcript: The full meeting transcript.
        
    Returns:
        A list of OpenQuestion objects with text and quote fields set to the question text.
    """
    explicit = open_questions_in(transcript)
    implicit = open_implicit_questions_in(transcript)
    
    # Combine, keeping order (explicit first, then implicit)
    return explicit + implicit


def reconcile_questions(notes, transcript: str):
    """Reconcile the model's open questions with the transcript.
    
    Removes questions whose quote (or text) was answered later in the meeting,
    and adds any open questions from the transcript that are not already present.
    
    Args:
        notes: MeetingNotes object containing open_questions.
        transcript: The full meeting transcript.
        
    Returns:
        A new MeetingNotes object with reconciled open_questions.
    """
    from meeting_notes.models import MeetingNotes, OpenQuestion
    
    # Normalize function for comparison: lower case, single spaces, without final punctuation and double quotes
    def normalize_for_match(text: str) -> str:
        s = text.lower()
        s = re.sub(r'[^\w\s]', '', s)
        s = ' '.join(s.split())
        return s
    
    # Helper to check if a question has a real reply from another person
    OPEN_REPLIES = (
        'not sure', 'don\'t know', 'no idea', 
        'good question', 'good point', 'let me check', 
        'come back to', 'next week', 'next meeting'
    )
    
    def has_reply(question: str, transcript: str) -> bool:
        """Check if a question has been replied to by another person.
        
        Returns:
            True if there is a reply from another person that does not contain any of the OPEN_REPLIES phrases,
            False otherwise (no reply or reply contains one of the phrases).
        """
        turns = split_turns(transcript)
        
        if not turns:
            return False
        
        # Normalize question for matching
        question_lower = question.lower().strip()
        
        # Find the first turn that contains the question
        i = None
        asker = None
        for idx, (speaker, text) in enumerate(turns):
            if question_lower in text.lower():
                i = idx
                asker = speaker
                break
        
        if i is None:
            return False
        
        # Check turns after the question turn
        for j, (speaker, text) in enumerate(turns[i + 1:], start=i + 1):
            # Must be a different speaker
            if speaker == asker:
                continue
            
            text_lower = text.lower()
            
            # If this turn contains any of the OPEN_REPLIES phrases, it's not a real reply
            if any(phrase in text_lower for phrase in OPEN_REPLIES):
                continue
            
            # This is a real reply from another person
            return True
        
        # No valid reply found
        return False
    
    def word_count(text: str) -> int:
        """Count words in text."""
        return len(text.split())
    
    # Keep questions that were NOT answered later
    keep = [q for q in notes.open_questions if not answered_later(q.quote or q.text, transcript)]
    
    # Get all open questions from the transcript
    transcript_open = open_questions_in(transcript)
    
    # Build a set of normalized texts from kept questions to avoid duplicates
    kept_norms = {normalize_for_match(q.text) for q in keep}
    
    # Add missing ones from transcript (same normalised text or quote)
    added = []
    for tq in transcript_open:
        norm_tq_text = normalize_for_match(tq.text)
        norm_tq_quote = normalize_for_match(tq.quote)
        
        # Skip if already kept
        if norm_tq_text in kept_norms:
            continue
        
        # Check word count (at least three words)
        if word_count(tq.text) < 3:
            continue
        
        # Check if it ends with '?' and has a real reply
        if tq.text.endswith('?') and has_reply(tq.quote, transcript):
            continue
        
        # Add this question
        added.append(tq)
        kept_norms.add(norm_tq_text)
    
    # Combine kept and added questions
    reconciled_questions = keep + added
    
    # Return a new MeetingNotes object with the same fields as input, but updated open_questions
    return MeetingNotes(
        summary=notes.summary,
        decisions=notes.decisions,
        action_items=notes.action_items,
        open_questions=reconciled_questions,
        not_decided=notes.not_decided,
        warnings=notes.warnings
    )


def question_label(question: str, transcript: str) -> str:
    """Determine if a question should be marked as deferred.
    
    Args:
        question: The question text to check.
        transcript: The full meeting transcript.
        
    Returns:
        '(deferred)' if a later turn mentions next week, next meeting, pick this up later or park it; else ''.
    """
    turns = split_turns(transcript)
    
    # Find the first turn that contains the question
    question_lower = question.lower().strip()
    i = None
    asker = None
    for idx, (speaker, text) in enumerate(turns):
        if question_lower in text.lower():
            i = idx
            asker = speaker
            break
    
    if i is None:
        return ''
    
    # Phrases indicating deferral
    DEFERRAL_PHRASES = [
        'next week',
        'next meeting',
        'pick this up later',
        'park it',
        'park this',
        'take this up later',
        'come back to this later'
    ]
    
    # Check turns after the question turn
    for j, (speaker, text) in enumerate(turns[i + 1:], start=i + 1):
        # Must be a different speaker
        if speaker == asker:
            continue
        
        text_lower = text.lower()
        
        # Check for deferral phrases
        for phrase in DEFERRAL_PHRASES:
            if phrase in text_lower:
                return '(deferred)'
    
    return ''


def dedupe_questions(questions: List['OpenQuestion']) -> List['OpenQuestion']:
    """Deduplicate questions that are essentially the same.
    
    Keeps the first occurrence of each unique question, where uniqueness is determined
    by lower-casing and collapsing whitespace in the text. The trailing '?' is removed
    for comparison purposes.
    
    Args:
        questions: List of OpenQuestion objects to dedupe.
        
    Returns:
        A new list with duplicates removed, keeping the first occurrence.
    """
    seen = set()
    result = []
    
    for q in questions:
        # Normalize: lower-case, collapse whitespace, strip trailing '?'
        key = ' '.join(q.text.lower().split()).rstrip('?')
        
        if key not in seen:
            seen.add(key)
            result.append(q)
    
    return result


def _normalize_for_match(text: str) -> str:
    """Normalize text for comparison: lower case, single spaces, without final punctuation and double quotes."""
    s = text.lower()
    s = re.sub(r'[^\w\s]', '', s)
    s = ' '.join(s.split())
    return s


def _has_reply(question: str, transcript: str) -> bool:
    """Check if a question has been replied to by another person.
    
    Args:
        question: The question text to check.
        transcript: The full meeting transcript.
        
    Returns:
        True if there is a reply from another person that does not contain any of the OPEN_REPLIES phrases,
        False otherwise (no reply or reply contains one of the phrases).
    """
    turns = split_turns(transcript)
    
    if not turns:
        return False
    
    # Normalize question for matching
    question_lower = question.lower().strip()
    
    # Find the first turn that contains the question
    i = None
    asker = None
    for idx, (speaker, text) in enumerate(turns):
        if question_lower in text.lower():
            i = idx
            asker = speaker
            break
    
    if i is None:
        return False
    
    # Phrases that indicate no real reply
    OPEN_REPLIES = (
        'not sure', 'don\'t know', 'no idea', 
        'good question', 'good point', 'let me check', 
        'come back to', 'next week', 'next meeting'
    )
    
    # Check turns after the question turn
    for j, (speaker, text) in enumerate(turns[i + 1:], start=i + 1):
        # Must be a different speaker
        if speaker == asker:
            continue
        
        text_lower = text.lower()
        
        # If this turn contains any of the OPEN_REPLIES phrases, it's not a real reply
        if any(phrase in text_lower for phrase in OPEN_REPLIES):
            continue
        
        # This is a real reply from another person
        return True
    
    # No valid reply found
    return False
