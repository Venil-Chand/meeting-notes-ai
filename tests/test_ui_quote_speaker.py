def test_t0211_17():
    from streamlit.testing.v1 import AppTest
    
    def page():
        from meeting_notes.models import MeetingNotes
        from meeting_notes.ui_results import render_results
        transcript = "Alex: We agreed to launch on Tuesday.\nPriya: I'll check the pricing page by Friday.\nSam: Who owns the budget?"
        render_results(MeetingNotes(decisions=[{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}],
                                    action_items=[{"task": "Check the pricing page", "owner": "Priya", "quote": "I'll check the pricing page by Friday."},
                                                  {"task": "Book a room", "owner": "Sam", "quote": "I will book a room."}],
                                    open_questions=[{"text": "Who owns the budget?", "quote": "Who owns the budget?"}]), transcript=transcript)
    
    at = AppTest.from_function(page).run(timeout=60)
    assert not (errors := [e.message for e in at.exception]), errors
    captions = [c.value for c in at.caption]
    for quote, speaker in (("We agreed to launch on Tuesday.", "Alex"), ("I'll check the pricing page by Friday.", "Priya"), ("Who owns the budget?", "Sam")):
        assert any(quote in c and c.endswith("— " + speaker) for c in captions), (quote, captions)
    assert any("I will book a room." in c and "—" not in c for c in captions), captions
