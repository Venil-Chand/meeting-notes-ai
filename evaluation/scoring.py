from meeting_notes.quotes import quote_in_transcript


def score_action_items(case, notes):
    left = list(notes.action_items)
    found_count = 0
    owner_correct = 0
    deadline_correct = 0
    quotes_total = 0
    quotes_verified = 0

    for expected in case.action_items:
        matched_item = None
        for item in left:
            task_lower = item.task.lower()
            keywords_lower = [kw.lower() for kw in expected.task_keywords]
            if all(kw in task_lower for kw in keywords_lower):
                matched_item = item
                break

        if matched_item is not None:
            found_count += 1
            owner_correct += 1 if matched_item.owner.lower() == expected.owner.lower() else 0
            deadline_correct += 1 if matched_item.deadline.lower() == expected.deadline.lower() else 0
            left.remove(matched_item)

    extra_action_items = len(left)
    quotes_total = sum(1 for item in notes.action_items if item.quote)
    quotes_verified = sum(1 for item in notes.action_items if item.quote and quote_in_transcript(item.quote, case.transcript))

    return {
        "action_items_expected": len(case.action_items),
        "action_items_found": found_count,
        "owner_correct": owner_correct,
        "deadline_correct": deadline_correct,
        "extra_action_items": extra_action_items,
        "quotes_verified": quotes_verified,
        "quotes_total": quotes_total,
    }


def score_case(case, notes):
    action_score = score_action_items(case, notes)

    decisions_expected = len(case.decisions)
    decisions_found = 0
    false_decisions = 0

    for item in notes.decisions:
        text_lower = item.text.lower()
        found_for_this = False
        for expected_keywords in case.decisions:
            if all(kw.lower() in text_lower for kw in expected_keywords):
                decisions_found += 1
                found_for_this = True
                break
        if not found_for_this:
            false_decisions += 1

    open_questions_expected = len(case.open_questions)
    open_questions_found = 0

    for item in notes.open_questions:
        text_lower = item.text.lower()
        found_for_this = False
        for expected_keywords in case.open_questions:
            if all(kw.lower() in text_lower for kw in expected_keywords):
                open_questions_found += 1
                found_for_this = True
                break

    return {
        **action_score,
        "decisions_expected": decisions_expected,
        "decisions_found": decisions_found,
        "false_decisions": false_decisions,
        "open_questions_expected": open_questions_expected,
        "open_questions_found": open_questions_found,
    }
