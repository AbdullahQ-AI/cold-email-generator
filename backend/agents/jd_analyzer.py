"""
jd_analyzer.py
Agent 1 — Extracts structured information (role, experience,
skills, company) from raw job description text.
"""

import json
from langchain_google_genai import ChatGoogleGenerativeAI


def analyze_jd(jd_text: str, api_key: str) -> dict:
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-lite-latest",
        google_api_key=api_key
    )

    prompt = f"""
    You are analyzing a job description. Extract the following
    information and return ONLY valid JSON, no extra text:

    {{
        "role": "the job title",
        "experience": "required experience level, e.g. '2+ years' or 'Not specified'",
        "skills": ["list", "of", "key", "technical", "skills"],
        "company": "company name if mentioned, otherwise 'Not specified'"
    }}

    Job description:
    {jd_text}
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
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "role": "Not specified",
            "experience": "Not specified",
            "skills": [],
            "company": "Not specified"
        }