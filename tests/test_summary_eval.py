"""Tests for summary evaluation functions."""
import pytest
from evaluation.summary_eval import fact_coverage


def test_fact_coverage_full_match():
    """Test that all facts are covered returns 1.0."""
    facts = [["Priya", "pricing"], ["redesign", "undecided"]]
    summary = "Priya checks pricing; the redesign is undecided."
    assert fact_coverage(summary, facts) == 1.0


def test_fact_coverage_partial_match():
    """Test that only some facts are covered returns partial score."""
    facts = [["Priya", "pricing"], ["redesign", "undecided"]]
    summary = "Priya checks pricing."
    assert fact_coverage(summary, facts) == 0.5


def test_fact_coverage_empty_facts():
    """Test that no facts provided returns 1.0."""
    assert fact_coverage("anything", []) == 1.0


def test_fact_coverage_case_insensitive():
    """Test that matching is case-insensitive."""
    facts = [["PRIYA", "PRICING"]]
    summary = "priya checks pricing"
    assert fact_coverage(summary, facts) == 1.0


def test_fact_coverage_no_match():
    """Test that no facts match returns 0.0."""
    facts = [["Priya", "pricing"], ["redesign", "undecided"]]
    summary = "nothing relevant here"
    assert fact_coverage(summary, facts) == 0.0
