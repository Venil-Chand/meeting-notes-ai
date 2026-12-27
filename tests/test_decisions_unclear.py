from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_t0130_11():
    t = ("Jon: We could move the database on Saturday night.\nOmar: Right, Saturday night works for all of us.\nAlex: Maybe we should redesign the website.\n"
         "Priya: I'll check the pricing page by Friday.")
    n = MeetingNotes(decisions=[{"text": "Move the database on Saturday night", "quote": "Right, Saturday night works for all of us."},
                                {"text": "Redesign the website", "quote": "Maybe we should redesign the website."},
                                {"text": "Check the pricing page", "quote": "I'll check the pricing page by Friday."},
                                {"text": "Keep the current price", "quote": ""}])
    out = clean_notes(n, t)
    kept = [d.text for d in out.decisions]
    assert "Move the database on Saturday night" in kept, f"filter_decisions must keep d also when is_unclear(d) is True, as it is for the quote 'Right, Saturday night works for all of us.'; it kept only {kept}"
    assert kept == ["Move the database on Saturday night"], f"a suggestion, a personal promise and a decision without a quote must go, but these were kept: {kept}"
    assert {"Redesign the website", "Keep the current price"} <= {d.text for d in out.not_decided}, out.not_decided
    assert "Please check this decision, its quote does not clearly confirm it: Move the database on Saturday night" in out.warnings, out.warnings

    agreed = clean_notes(MeetingNotes(decisions=[{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}]), "Alex: We agreed to launch on Tuesday.")
    assert [d.text for d in agreed.decisions] == ["Launch on Tuesday"] and not agreed.warnings, agreed.warnings

    made_up = clean_notes(MeetingNotes(decisions=[{"text": "Hire two people", "quote": "Two new people start next month."}]), t)
    asked = [w for w in made_up.warnings if w.startswith("Please check")]
    assert not asked, f"the quote is made up, so this decision is removed later and nobody should be asked to check it: {asked}"
