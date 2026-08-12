"""
graph.py
Wires all agents together into a single pipeline using LangGraph.
This is the main entry point the Streamlit app will call.
"""

from typing import TypedDict
from langgraph.graph import StateGraph, END

from agents.jd_analyzer import analyze_jd
from agents.company_research import research_company
from agents.portfolio_matcher import match_portfolio_details
from agents.email_writer import write_email
from agents.quality_reviewer import review_and_improve_email
from core.vectorstore import PortfolioStore


class PipelineState(TypedDict):
    jd_text: str
    api_key: str
    tone: str
    store: PortfolioStore
    include_company_research: bool
    jd_info: dict
    company_background: str
    matched_links: list
    matched_projects: list
    draft_email: str
    final_email: str


def analyzer_node(state: PipelineState) -> dict:
    jd_info = analyze_jd(state["jd_text"], state["api_key"])
    return {"jd_info": jd_info}


def research_node(state: PipelineState) -> dict:
    if not state.get("include_company_research", False):
        return {"company_background": ""}
    company = state["jd_info"].get("company", "")
    background = research_company(company)
    return {"company_background": background}


def matcher_node(state: PipelineState) -> dict:
    skills = state["jd_info"].get("skills", [])
    matched_projects = match_portfolio_details(skills, state["store"])
    matched_links = [p["link"] for p in matched_projects]
    return {"matched_links": matched_links, "matched_projects": matched_projects}


def writer_node(state: PipelineState) -> dict:
    draft = write_email(
        state["jd_info"],
        state.get("matched_projects", []),
        state["company_background"],
        state["api_key"],
        state["tone"]
    )
    return {"draft_email": draft}


def reviewer_node(state: PipelineState) -> dict:
    final = review_and_improve_email(
        state["draft_email"],
        state["jd_info"],
        state["matched_links"],
        state["api_key"]
    )

    # Code-level guarantee: if none of the matched links made it
    # into the final email, append the top one explicitly.
    matched_links = state["matched_links"]
    if matched_links:
        link_present = any(link in final for link in matched_links)
        if not link_present:
            final += f"\n\nYou can view my relevant work here: {matched_links[0]}"

    return {"final_email": final}


def build_pipeline():
    graph = StateGraph(PipelineState)

    graph.add_node("analyze_jd", analyzer_node)
    graph.add_node("research_company", research_node)
    graph.add_node("match_portfolio", matcher_node)
    graph.add_node("write_email", writer_node)
    graph.add_node("review_email", reviewer_node)

    graph.set_entry_point("analyze_jd")
    graph.add_edge("analyze_jd", "research_company")
    graph.add_edge("research_company", "match_portfolio")
    graph.add_edge("match_portfolio", "write_email")
    graph.add_edge("write_email", "review_email")
    graph.add_edge("review_email", END)

    return graph.compile()


def run_pipeline(jd_text: str, api_key: str, store: PortfolioStore, tone: str = "Formal", include_company_research: bool = False) -> dict:
    pipeline = build_pipeline()
    result = pipeline.invoke({
        "jd_text": jd_text,
        "api_key": api_key,
        "tone": tone,
        "store": store,
        "include_company_research": include_company_research
    })
    return result