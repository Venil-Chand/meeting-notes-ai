from meeting_notes.models import MeetingNotes, ActionItem, OpenQuestion, Decision
from meeting_notes.questions import move_non_tasks, reconcile_questions
from meeting_notes.owners import normalize_owner


def test_move_non_tasks_question_unassigned():
    notes = MeetingNotes(
        action_items=[ActionItem(task="Determine the start date", owner="Unassigned", quote="When will we start?")],
        open_questions=[]
    )
    out = move_non_tasks(notes)
    assert len(out.action_items) == 0
    assert len(out.open_questions) == 1
    assert out.open_questions[0].text == "When will we start?"


def test_move_non_tasks_question_with_request_word():
    notes = MeetingNotes(
        action_items=[ActionItem(task="Book the hall", owner="Unassigned", quote="Who can book the hall?")],
        open_questions=[]
    )
    out = move_non_tasks(notes)
    assert len(out.action_items) == 1
    assert out.action_items[0].task == "Book the hall"
    assert len(out.open_questions) == 0


def test_move_non_tasks_idea_unassigned():
    notes = MeetingNotes(
        action_items=[ActionItem(task="Check the budget", owner="Unassigned", quote="Maybe we should check the budget first.")],
        open_questions=[]
    )
    out = move_non_tasks(notes)
    assert len(out.action_items) == 0
    assert len(out.not_decided) == 1
    assert out.not_decided[0].text == "Check the budget"


def test_move_non_tasks_mixed():
    notes = MeetingNotes(
        action_items=[
            ActionItem(task="Determine the start date", owner="Unassigned", quote="When will we start?"),
            ActionItem(task="Check the budget", owner="N/A", quote="Maybe we should check the budget first."),
            ActionItem(task="Book the hall", owner="Unassigned", quote="Who can book the hall?"),
            ActionItem(task="Update the help page", owner="Unassigned", quote="Someone should update the help page."),
            ActionItem(task="Ask the bank", owner="Tom", quote="Maybe I can ask the bank."),
            ActionItem(task="Print the menu", owner="Unassigned", quote=""),
        ],
        open_questions=[OpenQuestion(text="Is the hall free?", quote="Is the hall free?")]
    )
    out = move_non_tasks(notes)
    assert [a.task for a in out.action_items] == ["Book the hall", "Update the help page", "Ask the bank", "Print the menu"], out.action_items
    assert [q.text for q in out.open_questions] == ["Is the hall free?", "When will we start?"], out.open_questions
    assert [d.text for d in out.not_decided] == ["Check the budget"], out.not_decided
    assert len(notes.action_items) == 6 and len(notes.open_questions) == 1, "the given notes must not change"
