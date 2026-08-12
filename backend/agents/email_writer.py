"""
email_writer.py
Agent 4 — Writes a personalized cold email using the extracted
job info, matched portfolio projects (with verified tech stacks),
and company background.
"""

from langchain_google_genai import ChatGoogleGenerativeAI


def write_email(
    jd_info: dict,
    matched_projects: list[dict],
    company_background: str,
    api_key: str,
    tone: str = "Formal"
) -> str:
    llm = ChatGoogleGenerativeAI(
        model="gemini-flash-lite-latest",
        google_api_key=api_key
    )

    background_text = company_background if company_background else "No additional background found."

    if not matched_projects:
        prompt = f"""
        You are writing a SHORT, HONEST cold email for a job application
        where the candidate's technical portfolio has NO genuine overlap
        with this role's requirements.

        Job Role: {jd_info.get('role', 'Not specified')}
        Company: {jd_info.get('company', 'Not specified')}

        ABSOLUTE RULES:
        - Do NOT restate, reword, or paraphrase ANY of the job's listed
          responsibilities or requirements as if they are the
          candidate's own skills or experience.
        - Do NOT invent any years of experience, certifications, or
          domain-specific qualifications.
        - You MAY mention only very generic, domain-agnostic traits:
          "strong attention to detail", "reliable communication",
          "eagerness to learn", "structured problem-solving approach".
        - Keep the email under 100 words.
        - Include a subject line formatted as "Subject: ..."
        - Be honest that this is a genuine interest inquiry rather than
          a strong skills match, without being self-deprecating.
        - End with a brief, low-pressure call to action.
        - Do not use placeholder brackets like [Your Name] — instead
          write "Best regards,\\n[Your name]" at the very end only.

        Write the email now.
        """
    else:
        projects_text = "\n".join(
            f"- Link: {p['link']}\n  Verified techstack for THIS project: {p['techstack']}"
            for p in matched_projects
        )

        prompt = f"""
        You are an expert at writing cold emails for job applications.
        Write a personalized, {tone.lower()} cold email based on the
        following information.

        Job Role: {jd_info.get('role', 'Not specified')}
        Required Experience: {jd_info.get('experience', 'Not specified')}
        Key Skills Needed (from the job posting): {', '.join(jd_info.get('skills', []))}
        Company: {jd_info.get('company', 'Not specified')}

        Company Background (UNVERIFIED web search result, may be about a
        completely different company). STRICT RULE: Do NOT mention any
        specific numbers, statistics, market counts, revenue figures, or
        geographic claims from this text. Use it only for a single vague
        sentence about industry, if at all:
        {background_text}

        Matched portfolio projects (each with its VERIFIED techstack):
        {projects_text}

        CRITICAL GROUNDING RULE: You may only claim experience with a
        specific named tool, framework, or technology (e.g. "Streamlit",
        "Flask", "AWS") if that exact word appears in the "Verified
        techstack" of one of the matched projects above. The "Key Skills
        Needed" list is what the JOB requires — it does NOT prove the
        candidate has those skills. Do not assume the candidate has a
        job-required skill just because it's listed in the job posting;
        only the verified techstack above is proof of the candidate's
        actual experience. If a job-required tool is not in any verified
        techstack, simply don't claim experience with it.

        Guidelines:
        - Include a clear subject line at the top, formatted as "Subject: ..."
        - CRITICAL: You MUST copy each matched project's link EXACTLY as
          given (character-for-character) into the email body.
        - If there are 2 or more portfolio links, give EACH link its own
          separate sentence/line with distinct context. Do not combine
          two links with "and" in the same sentence.
        - Keep the email concise (150-200 words)
        - Structure: greeting, interest in the role, 1-2 sentences on
          verified relevant experience, one short sentence per portfolio
          link, then a closing call to action. Short paragraphs (2-3
          sentences max each).
        - End with a clear call to action requesting an interview or conversation
        - Do not use placeholder brackets like [Your Name] — instead write
          "Best regards,\\n[Your name]" at the very end only
        - Sound genuine and specific to this role, not generic
        """

    response = llm.invoke(prompt)

    raw = response.content
    if isinstance(raw, list):
        raw = "".join(
            block.get("text", "") for block in raw if isinstance(block, dict)
        )

    return raw.strip()