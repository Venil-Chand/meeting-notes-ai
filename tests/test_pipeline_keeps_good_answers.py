def test_t0210_10():
    import json
    from meeting_notes.fake_client import FakeOllamaClient
    from meeting_notes.pipeline import generate_notes

    transcript = """Omar: Quick stand-up. Lena, how is the login page?
    Lena: Nearly done. I'll finish the error messages today.
    Omar: Jon, what about the database move?
    Jon: We could do it on Saturday night, so users are not affected.
    Omar: Right, Saturday night works for all of us. Can you write the rollback plan?
    Jon: Yes, I'll do that by Friday.
    Lena: Someone should update the help page too.
    Omar: True. What about the old server, do we keep it?
    Jon: I don't know yet. It depends on the hosting costs.
    Omar: We agreed to stop the weekly status email, right?
    Lena: Yes, everyone was fine with that."""

    answer = {"summary": "The team planned the database move.",
              "decisions": [{"text": "Move the database on Saturday night", "quote": "Right, Saturday night works for all of us."},
                            {"text": "Stop the weekly status email", "quote": "We agreed to stop the weekly status email, right?"}],
              "action_items": [{"task": "Finish the error messages on the login page", "owner": "Lena", "deadline": "today", "quote": "I'll finish the error messages today."},
                               {"task": "Write the rollback plan", "owner": "Jon", "deadline": "Friday", "quote": "Yes, I'll do that by Friday."},
                               {"task": "Update the help page", "owner": "Unassigned", "deadline": "Not specified", "quote": "Someone should update the help page too."}],
              "open_questions": [{"text": "Do we keep the old server?", "quote": "What about the old server, do we keep it?"}]}

    n = generate_notes(transcript, FakeOllamaClient(responses=[json.dumps(answer)]), "fake-model")
    assert [d.text for d in n.decisions] == [d["text"] for d in answer["decisions"]], n.decisions
    assert [(a.task, a.owner, a.deadline) for a in n.action_items] == [(a["task"], a["owner"], a["deadline"]) for a in answer["action_items"]], n.action_items
    assert len(n.warnings) == 1 and "Move the database on Saturday night" in n.warnings[0], n.warnings
    assert [q.text for q in n.open_questions] == ["Do we keep the old server?"], n.open_questions
