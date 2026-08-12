"""
jd_ingestion.py
Agent 0 — Normalizes job description input from multiple formats
(plain text, URL, or image) into a single plain-text JD string.
"""
from core.logger import get_logger

logger = get_logger(__name__)
import requests
from bs4 import BeautifulSoup
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
import base64


def ingest_from_text(text: str) -> str:
    """Plain pasted text — just return as-is."""
    return text.strip()


def ingest_from_url(url: str) -> str:
    """
    Fetches a job posting URL and extracts visible text.
    Best-effort — some sites (e.g. login-gated LinkedIn pages)
    may return incomplete content.
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        logger.warning(f"URL fetch failed for '{url}': {e}")
        return ""

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def ingest_from_image(image_path: str, api_key: str) -> str:
    """
    Uses Gemini's multimodal capability to read a job description
    directly from an image (e.g. a screenshot of a job post).
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-lite-latest",
        google_api_key=api_key
    )

    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode("utf-8")

    message = HumanMessage(
        content=[
            {"type": "text", "text": "Extract the full job description text from this image. Return only the extracted text, no commentary."},
            {"type": "image_url", "image_url": f"data:image/jpeg;base64,{image_data}"}
        ]
    )

    response = llm.invoke([message])
    raw = response.content
    if isinstance(raw, list):
        raw = "".join(
            block.get("text", "") for block in raw if isinstance(block, dict)
        )
    return raw.strip()