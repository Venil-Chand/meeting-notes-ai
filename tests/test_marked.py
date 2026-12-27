from meeting_notes.marked import marked_transcript
from meeting_notes.models import MeetingNotes


def test_marked_transcript_with_speakers():
    t = "Priya: I'll update the <b>pricing</b> page by Friday.\nAlex: Good. Then we agree, the new plans go live on Monday.\nTomas: Do they keep their old price?"
    n = MeetingNotes(
        decisions=[{"text": "New plans", "quote": "Then we agree, the new plans go live on Monday."}],
        action_items=[{"task": "Update the page", "owner": "Priya", "quote": "I'll update the <b>pricing</b> page by Friday."}],
        open_questions=[{"text": "Old price?", "quote": "do they keep their old price?"}]
    )
    page = marked_transcript(t, n)
    assert page.startswith('<div class="talk">') and page.endswith("</div>") and page.count("<p>") == 3, page
    assert "<p><b>Priya</b> <span><mark" in page, page
    assert '<mark class="action">I&#x27;ll update the &lt;b&gt;pricing&lt;/b&gt; page by Friday.</mark>' in page, page
    assert 'Good. <mark class="decision">Then we agree, the new plans go live on Monday.</mark></span></p>' in page, page
    assert '<mark class="question">Do they keep their old price?</mark>' in page, page


def test_marked_transcript_overlapping_quotes():
    two = MeetingNotes(action_items=[{"task": "a", "quote": "send the slides to Ben"}, {"task": "b", "quote": "slides to Ben and Kim"}, {"task": "c"}])
    page = marked_transcript("Sam: I'll send the slides to Ben and Kim.", two)
    assert page.count("<mark") == 1 and "send the slides to Ben</mark> and Kim." in page, ("quotes that overlap give one mark", page)


def test_marked_transcript_no_speakers():
    page = marked_transcript("We met today.\nWe ship on Tuesday.", MeetingNotes())
    assert page == '<div class="talk"><p><span>We met today.</span></p><p><span>We ship on Tuesday.</span></p></div>', page
