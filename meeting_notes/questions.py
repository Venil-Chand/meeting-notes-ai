import re
from typing import List, Tuple, Set

from meeting_notes.decisions import is_suggestion
from meeting_notes.models import Decision, OpenQuestion
from meeting_notes.owners import normalize_owner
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
    "did everyone get that",
)

COMMON_WORDS = {
    'which', 'what', 'should', 'would', 'could', 'there', 'about',
    'with', 'this', 'that'
}


REQUEST = r'\b(?:you|who|someone|somebody|anyone|please)\b'


def move_non_tasks(notes: 'MeetingNotes') -> 'MeetingNotes':
    """Move non-task action items to open_questions or not_decided.

    - Unassigned action items with a question quote become OpenQuestion, unless already listed.
    - Questions containing request words (you, who, someone, somebody, anyone, please) stay as tasks.
    - Unassigned action items with an idea quote go to not_decided.
    - All other action items stay in action_items.
    """
    notes = notes.model_copy(deep=True)
    tasks: List[object] = []

    for a in notes.action_items:
        quote = a.quote.strip()
        owner = normalize_owner(a.owner)

        if owner != 'Unassigned' or re.search(REQUEST, quote, re.IGNORECASE):
            tasks.append(a)
        elif quote.endswith('?'):
            # Check if this question is already listed
            is_listed = False
            for q in notes.open_questions:
                if (q.text == quote or q.quote == quote):
                    is_listed = True
                    break
            if not is_listed:
                notes.open_questions.append(OpenQuestion(text=quote, quote=quote))
        elif is_suggestion(quote):
            notes.not_decided.append(Decision(text=a.task, quote=quote))
        else:
            tasks.append(a)

    notes.action_items = tasks
    return notes


def find_questions(transcript: str) -> List[Tuple[str, str]]:
    """Extract questions from a transcript with their speakers.

    Returns a list of (speaker, question) tuples for sentences ending in '?',
    without surrounding double quotes. Small talk questions are excluded.
    """
    result = []
    for speaker, text in split_turns(transcript):
        # Split text into sentences by punctuation followed by whitespace
        for s in re.split(r'(?<=[.!?])\s+', text.strip().strip('"')):
            s = s.strip().strip('"')
            if s.endswith('?') and not is_small_talk(s):
                result.append((speaker, s))
    return result


def is_small_talk(question: str) -> bool:
    """Check if a question is small talk.

    Returns True if the lower-cased question starts with any phrase in SMALL_TALK.
    """
    return question.strip().lower().startswith(SMALL_TALK)


def was_answered(question: str, transcript: str) -> bool:
    """Check if a question was answered later in the meeting.

    Returns True if a turn by another person follows the question and contains an unsure phrase.
    Unsure phrases: not sure, don't know, no idea, good question, good point, let me check, come back to, next week, next meeting.
    """
    turns = split_turns(transcript)

    # Find the first turn containing the question
    i = None
    for idx, (speaker, text) in enumerate(turns):
        if question.lower() in text.lower():
            i = idx
            break

    if i is None:
        return False

    asker = turns[i][0]

    # NO_ANSWER phrases that indicate the question was not answered
    NO_ANSWER = (
        "not sure", "don't know", "no idea", "good question", "good point",
        "let me check", "come back to", "next week", "next meeting"
    )

    # Check every turn after the question turn
    for j in range(i + 1, len(turns)):
        speaker, text = turns[j]
        if speaker != asker:
            # First turn by another person determines the result
            return not any(phrase in text.lower() for phrase in NO_ANSWER)

    return False


def answered_later(question: str, transcript: str) -> bool:
    """Check if a question was answered later in the meeting.

    A question is considered answered if a turn after the one containing the question,
    by a different speaker, starts with a clear reply (yes, no, yeah, yep, nope, sure, definitely, correct, right, exactly)
    or contains a key word of the question (4+ letters, not a common word) together with
    decision words (agreed, decided, let's go with, we will, we'll).

    Replies containing 'not sure', 'don't know', 'no idea', 'let me check', 'come back to',
    'next week' or 'next meeting' never answer the question.
    """
    turns = split_turns(transcript)

    # Find the first turn containing the question
    i = None
    for idx, (speaker, text) in enumerate(turns):
        if question.lower() in text.lower():
            i = idx
            break

    if i is None:
        return False

    asker = turns[i][0]

    # Collect replies from all later turns by other people
    replies = []
    for j in range(i + 1, len(turns)):
        speaker, text = turns[j]
        if speaker != asker:
            replies.append(text.lower().strip())

    if not replies:
        return False

    # The yes/no rule looks only at the first reply
    first_reply = replies[0]

    # UNSURE phrases that never answer a question
    UNSURE = {
        'not sure', "don't know", 'no idea', 'let me check',
        'come back to', 'next week', 'next meeting'
    }

    # Check if the first reply contains any unsure phrase
    has_unsure = any(unsure in first_reply for unsure in UNSURE)

    if not has_unsure:
        # Find the first word of the first reply
        match = re.match(r'[a-z]+', first_reply)
        if match:
            first_word = match.group()
            # Set of answer words (yes, no, yeah, yep, nope, sure, definitely, correct, right, exactly)
            ANSWER_WORDS = {'yes', 'no', 'yeah', 'yep', 'nope', 'sure', 'definitely', 'correct', 'right', 'exactly'}

            if first_word in ANSWER_WORDS:
                return True

    # Check for fact questions answered with a number, day, month, or time word
    ASKS_FOR_FACT = r"(?:and |so |ok, |okay, )?(?:what is|what's|what was|how much|how many|how long|when|which day|what time)\b"
    FACT = r"\d|\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|\b(?:january|february|march|april|june|july|august|september|october|november|december)\b|\b(?:today|tomorrow|tonight)\b"

    names_fact = re.match(ASKS_FOR_FACT, question.strip().lower())
    fact_match = re.search(FACT, first_reply)

    still_open = any(unsure in first_reply for unsure in UNSURE) or re.search(r'\b(?:maybe|perhaps)\b', first_reply)

    if names_fact and fact_match and not still_open:
        return True

    # Loop over all replies and check for key word + decision word combination
    # Decision words
    DECISION_WORDS = {'agreed', 'decided', "let's go with", 'we will', "we'll"}

    for reply in replies:
        text_words = set(re.findall(r'\b\w{4,}\b', reply))

        # Extract words from the question (4+ letters, not common)
        question_words = set()
        for word in re.findall(r'\b\w{4,}\b', question):
            if word.lower() not in COMMON_WORDS:
                question_words.add(word.lower())

        # Check if any key word from question appears with a decision word
        if question_words & DECISION_WORDS:
            return True

        for q_word in question_words:
            if q_word in text_words and (text_words & DECISION_WORDS):
                return True

    return False


def norm(text: str) -> str:
    """Normalize text for matching: lower case, without double quotes, single spaces, without final punctuation."""
    s = text.lower()
    s = s.strip('"')
    s = re.sub(r'[.!?]+$', '', s)
    s = ' '.join(s.split())
    return s


def is_listed(found: OpenQuestion, questions: List[OpenQuestion]) -> bool:
    """Check if a found question is already covered by any listed question."""
    new = norm(found.quote or found.text)
    for q in questions:
        knowns = [norm(q.text), norm(q.quote)]
        for known in knowns:
            if known and (known in new or new in known):
                return True
    return False


def same_topic(found: OpenQuestion, questions: List[OpenQuestion]) -> bool:
    """Check if a found question shares a topic word with any listed question.

    Topic words are lower-case words of five or more letters from the text or quote,
    excluding general words: about, after, again, before, decide, decided, decision,
    first, later, let's, meeting, still, there, those, today, tomorrow, until, would.
    Returns True if any topic word is common between found and any listed question.
    """
    GENERAL_WORDS = {'about', 'after', 'again', 'before', 'decide', 'decided', 'decision',
                     'first', 'later', "let's", 'meeting', 'still', 'there', 'those',
                     'today', 'tomorrow', 'until', 'would'}

    def get_topic_words(text: str) -> Set[str]:
        words = set(re.findall(r'[a-z]{5,}', text.lower()))
        return words - GENERAL_WORDS

    found_text = (found.text or found.quote or '').lower()
    found_topics = get_topic_words(found_text)

    if not found_topics:
        return False

    for q in questions:
        knowns = [q.text or q.quote or '']
        for known in knowns:
            known_topics = get_topic_words(known.lower())
            if known_topics and found_topics & known_topics:
                return True
    return False


def reconcile_questions(notes: 'MeetingNotes', transcript: str) -> 'MeetingNotes':
    notes = move_non_tasks(notes)
    questions = notes.open_questions.copy()
    # Remove answered later questions
    filtered = []
    for q in questions:
        if not answered_later(q.quote or q.text, transcript):
            filtered.append(q)
    questions = filtered

    # Add found open questions that are not covered and have at least 3 words
    turns = split_turns(transcript)
    for found in open_questions_in(transcript):
        text_to_check = found.text
        # Skip if fewer than 3 words
        if len(text_to_check.split()) < 3:
            continue
        # Skip if it ends with '?' and was answered
        if text_to_check.endswith('?') and was_answered(text_to_check, transcript):
            continue
        # Skip postponed topics that are already listed
        if not text_to_check.endswith('?') and same_topic(found, questions):
            continue

        # Check if the found question is a reply to an already listed question
        # Skip when the normalised quote of any question already listed is not empty
        # and is contained in the turn directly after the found question
        found_norm = norm(text_to_check)
        for q in questions:
            if q.quote:
                q_quote_norm = norm(q.quote)
                if not q_quote_norm:
                    continue

                # Find the first turn whose normalised text contains the normalised found question
                i = None
                for idx, (speaker, text) in enumerate(turns):
                    if found_norm in norm(text):
                        i = idx
                        break

                if i is not None and i + 1 < len(turns):
                    reply_turn = turns[i + 1]
                    reply_norm = norm(reply_turn[1])
                    # Skip the found question when the normalised quote of any listed question
                    # is contained in the reply turn (which is the reply to the same question)
                    if q_quote_norm in reply_norm:
                        break
        else:
            if not is_listed(found, questions):
                questions.append(found)

    return notes.model_copy(update={'open_questions': questions})


def open_questions_in(transcript: str) -> List['OpenQuestion']:
    """Return OpenQuestion items for questions that were not answered later.

    Uses find_questions to extract questions, then filters out those answered_later.
    Each result is an OpenQuestion with text and quote both set to the question text.
    Additionally, sentences containing 'still need to figure out', 'not sure whether',
    'unclear', or 'decide about/decide on ... after/later/next' are included as open questions.
    """
    from meeting_notes.models import OpenQuestion

    # First, process all turns to find implicit open questions (statements)
    result = []
    for speaker, text in split_turns(transcript):
        # Split text into sentences by punctuation followed by whitespace
        for s in re.split(r'(?<=[.!?])\s+', text.strip().strip('"')):
            s = s.strip().strip('"')
            if not s:
                continue

            low = s.lower()

            # Check for implicit open question patterns
            is_implicit_open = False

            # Pattern 1: 'still need to figure out', 'not sure whether', 'unclear'
            if any(c in low for c in ('still need to figure out', 'not sure whether', 'unclear')):
                is_implicit_open = True

            # Pattern 2: 'decide about/decide on ... after/later/next'
            elif re.search(r'decide (about|on)\b.*\b(after|later|next)\b', low):
                is_implicit_open = True

            if is_implicit_open:
                result.append(OpenQuestion(text=s, quote=s))

    # Now process explicit questions from find_questions
    for speaker, q in find_questions(transcript):
        if not answered_later(q, transcript):
            result.append(OpenQuestion(text=q, quote=q))

    return result
