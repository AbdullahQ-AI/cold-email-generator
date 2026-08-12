"""
Tests for core/vectorstore.py — ChromaDB portfolio storage and retrieval.
"""

import pytest
import shutil
import os
from core.vectorstore import PortfolioStore


@pytest.fixture
def store():
    test_dir = "test_chroma_db_temp"
    s = PortfolioStore(persist_directory=test_dir)
    s.clear_all()
    yield s
    s.client = None
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir, ignore_errors=True)


def test_empty_store_is_empty(store):
    assert store.is_empty() is True


def test_add_single_project(store):
    store.add_project("Python, Django", "https://github.com/test/project1")
    assert store.is_empty() is False
    projects = store.get_all_projects()
    assert len(projects) == 1
    assert projects[0]["techstack"] == "Python, Django"


def test_add_projects_bulk(store):
    projects = [
        {"techstack": "Python, Flask", "link": "https://github.com/a"},
        {"techstack": "React, Node", "link": "https://github.com/b"},
    ]
    store.add_projects_bulk(projects)
    assert len(store.get_all_projects()) == 2


def test_query_links_returns_matching_project(store):
    store.add_project("Python, Deep Learning, TensorFlow", "https://github.com/ml-project")
    store.add_project("React, Node.js, MongoDB", "https://github.com/web-project")

    results = store.query_links(["React", "Node.js"])
    assert "https://github.com/web-project" in results


def test_query_links_excludes_empty_links(store):
    store.add_project("Python, Skills Summary", "")
    store.add_project("Python, Real Project", "https://github.com/real")

    results = store.query_links(["Python"])
    assert "" not in results
    assert all(link for link in results)


def test_query_links_on_empty_store_returns_empty_list(store):
    results = store.query_links(["Python", "React"])
    assert results == []


def test_delete_project(store):
    store.add_project("Python, Django", "https://github.com/test")
    projects = store.get_all_projects()
    project_id = projects[0]["id"]

    store.delete_project(project_id)
    assert store.is_empty() is True


def test_clear_all(store):
    store.add_project("Python", "https://github.com/a")
    store.add_project("React", "https://github.com/b")
    store.clear_all()
    assert store.is_empty() is True