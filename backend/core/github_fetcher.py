"""
github_fetcher.py
Fetches a user's public GitHub repositories and converts them
into the same {"techstack": ..., "link": ...} format used by
the portfolio vector store.
"""
from core.logger import get_logger

logger = get_logger(__name__)
import requests


def _extract_username(input_str: str) -> str:
    """
    Accepts either a plain username or a full GitHub URL and
    returns just the username.
    """
    input_str = input_str.strip()
    if "github.com" in input_str:
        input_str = input_str.rstrip("/")
        return input_str.split("github.com/")[-1].split("/")[0]
    return input_str


def fetch_github_projects(username: str) -> list[dict]:
    """
    Given a GitHub username (or full profile URL), fetch their
    public repositories and return a list of portfolio-ready
    project entries.
    """
    username = _extract_username(username)
    url = f"https://api.github.com/users/{username}/repos"
    params = {"sort": "updated", "per_page": 30}

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        logger.warning(f"GitHub fetch failed for username '{username}': {e}")
        return []

    repos = response.json()
    if not isinstance(repos, list):
        return []

    projects = []
    for repo in repos:
        if repo.get("fork"):
            continue  # skip forked repos, keep only original work

        name = repo.get("name", "")
        description = repo.get("description") or ""
        language = repo.get("language") or ""
        link = repo.get("html_url", "")

        techstack_parts = [p for p in [name, language, description] if p]
        techstack = ", ".join(techstack_parts)

        if techstack and link:
            projects.append({"techstack": techstack, "link": link})

    return projects