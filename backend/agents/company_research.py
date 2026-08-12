"""
company_research.py
Agent 2 — Given a company name, searches the web for a brief,
relevant background snippet to personalize the cold email.
"""
from core.logger import get_logger

logger = get_logger(__name__)
from ddgs import DDGS 


def research_company(company_name: str) -> str:
    """
    Returns a short (1-2 sentence) background snippet about the
    company, or an empty string if nothing useful is found.
    """
    if not company_name or company_name.strip().lower() == "not specified":
        return ""

    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(f'"{company_name}" company overview', max_results=3))
    except Exception as e:
        logger.warning(f"Company research search failed for '{company_name}': {e}")
        return ""

    if not results:
        return ""

    snippets = [r.get("body", "") for r in results if r.get("body")]
    if not snippets:
        return ""

    combined = " ".join(snippets)[:400]
    return combined.strip()