"""Tests for evaluation/run_eval."""
import pytest
from unittest.mock import patch

from evaluation.run_eval import run_eval, summary_table
from evaluation.cases import load_cases
from meeting_notes.fake_client import FakeOllamaClient


def test_run_eval_with_fake_model():
    """Test that run_eval works with a fake model and returns correct structure."""
    pricing = [c for c in load_cases() if c.name == "pricing"]
    assert len(pricing) == 1
    
    client = FakeOllamaClient()
    results = run_eval(client, "fake-model", pricing)
    
    assert len(results) == 1
    assert results[0]["name"] == "pricing"
    assert results[0]["model"] == "fake-model"
    assert results[0]["score"]["owner_correct"] == 1


def test_summary_table_format():
    """Test that summary_table produces correct markdown format."""
    pricing = [c for c in load_cases() if c.name == "pricing"]
    client = FakeOllamaClient()
    results = run_eval(client, "fake-model", pricing)
    
    table = summary_table(results)
    
    assert table.splitlines()[0].startswith("| Case |")
    assert "| pricing |" in table


def test_run_eval_with_broken_client():
    """Test that run_eval handles broken client gracefully."""
    pricing = [c for c in load_cases() if c.name == "pricing"]
    client = FakeOllamaClient(broken=True)
    
    results = run_eval(client, "fake-model", pricing)
    
    assert len(results) == 1
    assert results[0]["score"] == {}
    
    table = summary_table(results)
    assert "failed" in table.splitlines()[-1]
