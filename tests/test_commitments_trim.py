from meeting_notes.commitments import add_missing_commitments
from meeting_notes.models import MeetingNotes


def test_t0210_13():
    t = ("Zoe: I'll take the training session, Nora, you have enough to do.\nNora: Thanks.\nBen: I'll print the signs, because the shop is closed on Monday.\n"
         "Ana: I'll order tea, coffee and cake.")
    def tasks(notes):
        return [(a.owner, a.task) for a in add_missing_commitments(notes, t).action_items]
    assert tasks(MeetingNotes()) == [("Zoe", "Take the training session"), ("Ben", "Print the signs"), ("Ana", "Order tea, coffee and cake")], f"a task ends before a comma that is followed by a speaker's name or by you, so, since or because: {tasks(MeetingNotes())}"
    listed = MeetingNotes(action_items=[{"task": "Complete the training session", "owner": "Zoe", "quote": "It has to happen before May."}])
    assert tasks(listed) == [("Zoe", "Complete the training session"), ("Ben", "Print the signs"), ("Ana", "Order tea, coffee and cake")], tasks(listed)
    assert add_missing_commitments(MeetingNotes(), t).action_items[0].quote == "I'll take the training session, Nora, you have enough to do."
