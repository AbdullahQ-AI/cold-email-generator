"""
resume_parser.py
Extracts text from an uploaded PDF resume, then uses Gemini
to identify structured project/skill entries suitable for
the portfolio vector store.
"""

from core.logger import get_logger

logger = get_logger(__name__)
import json
from pypdf import PdfReader
from langchain_google_genai import ChatGoogleGenerativeAI


def extract_text_from_pdf(file_path: str) -> str:
    """Reads a PDF file and returns its raw text content."""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def extract_projects_from_resume(resume_text: str, api_key: str) -> list[dict]:
    """
    Uses Gemini to read resume text and pull out a list of
    projects/skills in the same format used by the portfolio store:
    [{"techstack": "...", "link": "..."}]
    If no link is found for an item, link is set to an empty string.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-lite-latest",
        google_api_key=api_key
    )

    prompt = f"""
    You are analyzing a resume. Extract every distinct project or
    significant skill-set mentioned, along with any associated link
    (GitHub, live demo, portfolio site) if present.

    Return ONLY valid JSON, no extra text, in this exact format:
    [
      {{"techstack": "Python, Machine Learning, Scikit-learn", "link": "https://github.com/..."}},
      {{"techstack": "React, Node.js, MongoDB", "link": ""}}
    ]

    Resume text:
    {resume_text}
    """

    response = llm.invoke(prompt)

    raw = response.content
    if isinstance(raw, list):
        raw = "".join(
            block.get("text", "") for block in raw if isinstance(block, dict)
        )

    raw = raw.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]

    try:
        projects = json.loads(raw)
        return projects
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse resume extraction JSON: {e}. Raw response: {raw[:200]}")
        return []