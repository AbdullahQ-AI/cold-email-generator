"""
portfolio_matcher.py
Agent 3 — Given a list of required skills, retrieves the most
relevant portfolio project links (and their verified tech stacks)
using ChromaDB.
"""

from core.vectorstore import PortfolioStore


def match_portfolio(skills: list[str], store: PortfolioStore, n_results: int = 2) -> list[str]:
    """
    Returns a list of matched project links only.
    Kept for backward compatibility (used by tests).
    """
    if not skills or store.is_empty():
        return []
    return store.query_links(skills, n_results=n_results)


def match_portfolio_details(skills: list[str], store: PortfolioStore, n_results: int = 2) -> list[dict]:
    """
    Returns matched projects as [{"link": ..., "techstack": ...}],
    so the email writer can ground its claims in verified facts.
    """
    if not skills or store.is_empty():
        return []
    return store.query_links_with_techstack(skills, n_results=n_results)