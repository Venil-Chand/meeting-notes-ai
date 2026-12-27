from meeting_notes.chunking import drop_repeated
from meeting_notes.models import MeetingNotes


def test_t0206_12():
    from meeting_notes.chunking import drop_repeated
    from meeting_notes.models import MeetingNotes
    task, agreed, who = "I'll send the recap of the demo to the client by Friday.", "We agreed to launch the new website on Tuesday.", "Who pays for the translation of the brochure?"
    turn = f"Priya: Yes. {task} {agreed} {who}"
    def notes(tasks=(), decisions=(), questions=()):
        entries = lambda key, pairs: [{key: words, "quote": quote} for words, quote in pairs]
        return MeetingNotes(action_items=entries("task", tasks), decisions=entries("text", decisions), open_questions=entries("text", questions))
    names = lambda n: [[a.task for a in n.action_items], [d.text for d in n.decisions], [q.text for q in n.open_questions]]
    before = notes([("Send the recap of the demo to the client", task)], [("Launch the new website on Tuesday", agreed)], [(who, who)])
    after = notes([("Send a demo recap to the client", task.upper()), ("Book the hall", "I'll book the hall.")], [("The new website launches on Tuesday", agreed)], [("Who pays for translating the brochure?", who)])
    got = names(drop_repeated(after, before, turn))
    assert got == [["Book the hall"], [], []], ("only the entry from another turn stays", got)
    assert names(after)[0] == ["Send a demo recap to the client", "Book the hall"], "the notes that are passed in stay unchanged"
    other = notes([("Call the printer", task)])
    assert names(drop_repeated(other, before, turn)) == names(other), "another task from the same sentence has other key words and stays"
    assert names(drop_repeated(after, before, "Alex: Thanks.")) == names(after), "the quotes do not stand in this shared turn, so every entry stays"
    silent = notes([("Send the recap of the demo to the client", "")])
    assert names(drop_repeated(silent, before, turn)) == names(silent), "an entry without a quote stays"
    assert names(drop_repeated(after, MeetingNotes(), turn)) == names(after), "the part before has nothing, so every entry stays"
