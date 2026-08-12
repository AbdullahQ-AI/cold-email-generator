"""
quality_reviewer.py
Agent 5 — Reviews the generated email draft for accuracy, tone,
and quality. If issues are found, requests a revised version.
"""

from langchain_google_genai import ChatGoogleGenerativeAI


def review_and_improve_email(
    draft_email: str,
    jd_info: dict,
    matched_links: list[str],
    api_key: str
) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-lite-latest",
        google_api_key=api_key
    )

    links_text = "\n".join(f"- {link}" for link in matched_links) if matched_links else "None"

    prompt = f"""
    You are a strict quality reviewer for cold emails. Review the
    draft email below and fix any of these issues if present:

    0. CRITICAL: Do NOT remove any portfolio links (URLs) that are
       already present in the draft. Keep every link intact. Only fix
       the surrounding description/claims about what the project does.
    0b. CRITICAL: If the draft contains a generic or incomplete URL
        (e.g. just "https://github.com" with no specific path), replace
        it with the EXACT correct link from the "Portfolio links used"
        list below. Never leave a generic/shortened URL in the final
        email.
    1. Factual accuracy: The email must NOT claim a linked project
       uses technologies it doesn't actually use. Only the project
       link itself is guaranteed relevant — do not invent or assume
       its tech stack beyond what's reasonable. If unsure, describe
       the project generically (e.g. "one of my relevant projects")
       instead of asserting specific technologies for it.
    2. Generic language: Replace vague filler phrases with specific,
       genuine-sounding language.
    3. Clarity and conciseness: Keep it tight, no rambling.
    4. Tone consistency: Ensure tone stays consistent throughout.
    5. CRITICAL FORMATTING: If the draft has 2+ portfolio links, each
       link MUST remain in its own separate sentence/line. If you find
       links combined into one sentence (e.g. "at X and Y"), split them
       into two separate sentences, each on its own line, during your
       revision. Do not merge separated links back together.
    6. CRITICAL — MIRRORED JD REQUIREMENTS CHECK: If the draft restates
       or paraphrases the job posting's own responsibilities/requirements
       as if they are the candidate's existing skills or experience
       (especially domain-specific tasks like clinical care, campaign
       management, financial analysis, etc. that have no connection to
       the candidate's actual portfolio below), REMOVE those claims
       entirely and replace with only generic, domain-agnostic language
       (e.g. "strong attention to detail", "structured problem-solving").
       This check is CRITICAL when the portfolio links list below is
       empty — in that case the email must not claim ANY domain-specific
       skill, certification, or experience.

    Job context:
    Role: {jd_info.get('role', 'Not specified')}
    Skills required: {', '.join(jd_info.get('skills', []))}

    Portfolio links used (only reference these, do not describe
    their tech stack unless certain):
    {links_text}

    Draft email:
    {draft_email}

    Return ONLY the corrected final email text, no commentary,
    no explanation of changes made.
    """

    response = llm.invoke(prompt)

    raw = response.content
    if isinstance(raw, list):
        raw = "".join(
            block.get("text", "") for block in raw if isinstance(block, dict)
        )

    return raw.strip()