from meeting_notes.decisions import filter_decisions
from meeting_notes.models import Decision


def test_filter_decisions_keeps_only_real_decisions():
    ds = [
        Decision(text="Redesign the website", quote="Maybe we should redesign the website."),
        Decision(text="Launch on Tuesday", quote="We agreed to launch on Tuesday."),
        Decision(text="Keep the current price", quote=""),
        Decision(text="Decision: keep the logo", quote="")
    ]
    kept, removed = filter_decisions(ds)
    assert [d.text for d in kept] == ["Launch on Tuesday", "Decision: keep the logo"]
    assert [d.text for d in removed] == ["Redesign the website", "Keep the current price"]


def test_filter_decisions_empty_input():
    kept, removed = filter_decisions([])
    assert kept == []
    assert removed == []


def test_filter_decisions_all_kept():
    ds = [Decision(text="We agreed to proceed", quote="")]
    kept, removed = filter_decisions(ds)
    assert len(kept) == 1
    assert len(removed) == 0
