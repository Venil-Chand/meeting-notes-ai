def test_t0211_25():
    import os
    from streamlit.testing.v1 import AppTest
    from meeting_notes.marked import example_talk
    from meeting_notes.models import MeetingNotes
    os.environ["MEETING_NOTES_FAKE_MODEL"] = "1"

    talk = example_talk()
    assert talk.count("<p>") == 3 and all(talk.count(f'<mark class="{k}">') == 1 for k in ("action", "decision", "question")), talk
    assert "<b>Priya</b> <span><mark class=\"action\">" in talk and "<b>Tomas</b> <span><mark class=\"question\">" in talk, talk

    at = AppTest.from_file(os.path.abspath("app.py")).run(timeout=60)
    assert at.title[0].value == "Meeting Notes AI" and len(at.title) == 1 and "your computer" in at.caption[0].value
    assert talk in [h.value for h in at.get("html")], "the example is missing on the start page"

    at.session_state["transcript"] = "Priya: Hi."
    at.session_state["notes"] = MeetingNotes(summary="Prices.")
    at.run(timeout=60)
    assert talk not in [h.value for h in at.get("html")], "the example must disappear once notes exist"
    assert at.title[0].value == "Meeting Notes AI" and "your computer" in at.caption[0].value
