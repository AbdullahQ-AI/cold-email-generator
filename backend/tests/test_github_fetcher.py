"""
Tests for core/github_fetcher.py — GitHub repo fetching and username parsing.
"""

from core.github_fetcher import _extract_username, fetch_github_projects


def test_extract_username_from_plain_username():
    assert _extract_username("AbdullahQ-AI") == "AbdullahQ-AI"


def test_extract_username_from_full_url():
    assert _extract_username("https://github.com/AbdullahQ-AI") == "AbdullahQ-AI"


def test_extract_username_from_url_with_trailing_slash():
    assert _extract_username("https://github.com/AbdullahQ-AI/") == "AbdullahQ-AI"


def test_extract_username_strips_whitespace():
    assert _extract_username("  AbdullahQ-AI  ") == "AbdullahQ-AI"


def test_fetch_github_projects_invalid_username_returns_empty_list():
    # A username that is very unlikely to exist
    result = fetch_github_projects("this-username-should-not-exist-xyz-123456789")
    assert result == []


def test_fetch_github_projects_returns_list_type():
    result = fetch_github_projects("AbdullahQ-AI")
    assert isinstance(result, list)
    if result:
        assert "techstack" in result[0]
        assert "link" in result[0]