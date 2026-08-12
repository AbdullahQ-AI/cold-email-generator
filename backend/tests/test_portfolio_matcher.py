"""
Tests for agents/portfolio_matcher.py
"""

import pytest
import shutil
import os
from core.vectorstore import PortfolioStore
from agents.portfolio_matcher import match_portfolio


@pytest.fixture
def store():
    test_dir = "test_chroma_db_matcher_temp"
    s = PortfolioStore(persist_directory=test_dir)
    s.clear_all()
    yield s
    s.client = None
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir, ignore_errors=True)


def test_match_portfolio_empty_store_returns_empty_list(store):
    result = match_portfolio(["Python"], store)
    assert result == []


def test_match_portfolio_empty_skills_returns_empty_list(store):
    store.add_project("Python", "https://github.com/test")
    result = match_portfolio([], store)
    assert result == []


def test_match_portfolio_returns_relevant_links(store):
    store.add_project("Python, TensorFlow, Deep Learning", "https://github.com/ml")
    store.add_project("React, Node.js", "https://github.com/web")

    result = match_portfolio(["Python", "TensorFlow"], store)
    assert "https://github.com/ml" in result