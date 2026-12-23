import pytest
from meeting_notes.decisions import classify_statement


def test_confirmed_decision_next_week():
    assert classify_statement("We agreed to launch next week.") == "decision"


def test_confirmed_decision_after_holidays():
    assert classify_statement("We decided to move the launch until after the holidays.") == "decision"


def test_confirmed_decision_approved_next_month():
    assert classify_statement("Approved: the new prices start next month.") == "decision"


def test_confirmed_decision_agreed_not_print():
    assert classify_statement("We agreed not to print the report.") == "decision"


def test_confirmed_decision_monday():
    assert classify_statement("No, we agreed on Monday.") == "decision"


def test_deferral_decide_after():
    assert classify_statement("Let's decide about the redesign after that.") == "deferred"


def test_deferral_agreed_to_decide_next_week():
    assert classify_statement("We agreed to decide about the budget next week.") == "deferred"


def test_deferral_revisit_pricing():
    assert classify_statement("We'll revisit pricing next week.") == "deferred"


def test_deferral_haven_t_agreed():
    assert classify_statement("We haven't agreed on the budget yet.") == "deferred"


def test_deferral_have_not_decided():
    assert classify_statement("We have not decided about the venue.") == "deferred"


def test_deferral_nothing_was_agreed():
    assert classify_statement("Nothing was agreed about the colour.") == "deferred"


def test_deferral_never_agreed():
    assert classify_statement("We never agreed on a date.") == "deferred"


def test_rejection_decided_against():
    assert classify_statement("We decided against moving the launch to next week.") == "rejected"
