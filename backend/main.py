"""
main.py
FastAPI server exposing the cold email generation pipeline
(agents/graph.py) and portfolio management (core/vectorstore.py)
as REST endpoints for the React frontend.

Each browser session gets its own isolated ChromaDB collection via
an X-Session-Id header, so concurrent users never see each other's
portfolio data. Rate limiting protects the expensive generate/
regenerate endpoints from abuse.
"""

import os
import tempfile
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded


def get_session_key(request: Request) -> str:
    return request.headers.get("x-session-id", "anonymous")

from core.vectorstore import PortfolioStore
from core.resume_parser import extract_text_from_pdf, extract_projects_from_resume
from core.github_fetcher import fetch_github_projects
from agents.jd_ingestion import ingest_from_url, ingest_from_image
from agents.graph import run_pipeline

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

app = FastAPI(title="ColdMail AI API")

limiter = Limiter(key_func=get_session_key)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

from slowapi.middleware import SlowAPIMiddleware
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://coldmailai-app.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}

session_stores: dict[str, PortfolioStore] = {}


def get_store(x_session_id: str = Header(...)) -> PortfolioStore:
    """Resolves the ChromaDB store for the calling browser session,
    creating a fresh one on first use."""
    if not x_session_id or not x_session_id.strip():
        raise HTTPException(status_code=400, detail="Missing session ID.")

    if x_session_id not in session_stores:
        store = PortfolioStore(persist_directory=f"chroma_db_sessions/{x_session_id}")
        store.clear_all()
        session_stores[x_session_id] = store

    return session_stores[x_session_id]


class ManualProjectRequest(BaseModel):
    name: str = ""
    techstack: str
    link: str = ""
    description: str = ""


class GitHubRequest(BaseModel):
    username: str


class GenerateEmailRequest(BaseModel):
    jd_text: str
    tone: str = "Formal"
    include_company_research: bool = False


class RegenerateEmailRequest(BaseModel):
    jd_text: str
    tone: str = "Formal"
    include_company_research: bool = False
    instruction: str = ""


# ---------- Portfolio Endpoints ----------

@app.get("/api/portfolio")
def get_portfolio(x_session_id: str = Header(...)):
    store = get_store(x_session_id)
    return {"projects": store.get_all_projects()}


@app.post("/api/portfolio/manual")
def add_manual_project(req: ManualProjectRequest, x_session_id: str = Header(...)):
    store = get_store(x_session_id)

    if not req.techstack.strip():
        raise HTTPException(status_code=400, detail="Tech stack is required.")
    if req.link.strip() and not req.link.strip().startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Link must be a valid URL.")

    parts = [req.name.strip(), req.techstack.strip(), req.description.strip()]
    combined_techstack = ", ".join(p for p in parts if p)
    store.add_project(combined_techstack, req.link.strip())
    return {"success": True, "projects": store.get_all_projects()}


@app.post("/api/portfolio/github")
def add_github_projects(req: GitHubRequest, x_session_id: str = Header(...)):
    store = get_store(x_session_id)

    repos = fetch_github_projects(req.username)
    if not repos:
        raise HTTPException(status_code=404, detail="No public repositories found for this username.")
    store.add_projects_bulk(repos)
    return {"success": True, "added": len(repos), "projects": store.get_all_projects()}


@app.post("/api/portfolio/resume")
async def add_resume_projects(file: UploadFile = File(...), x_session_id: str = Header(...)):
    store = get_store(x_session_id)

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    resume_text = extract_text_from_pdf(tmp_path)
    extracted = extract_projects_from_resume(resume_text, API_KEY)
    os.unlink(tmp_path)

    extracted = [p for p in extracted if p.get("link", "").strip()]
    if not extracted:
        raise HTTPException(status_code=422, detail="No projects with links could be extracted from this resume.")

    store.add_projects_bulk(extracted)
    return {"success": True, "added": len(extracted), "projects": store.get_all_projects()}


@app.delete("/api/portfolio/{project_id}")
def delete_project(project_id: str, x_session_id: str = Header(...)):
    store = get_store(x_session_id)
    store.delete_project(project_id)
    return {"success": True, "projects": store.get_all_projects()}


@app.delete("/api/portfolio")
def clear_portfolio(x_session_id: str = Header(...)):
    store = get_store(x_session_id)
    store.clear_all()
    return {"success": True, "projects": []}


# ---------- JD Ingestion Endpoints ----------

@app.post("/api/jd/url")
def ingest_jd_url(url: str = Form(...)):
    text = ingest_from_url(url)
    if not text:
        raise HTTPException(status_code=422, detail="Couldn't extract text from this URL.")
    return {"jd_text": text}


@app.post("/api/jd/image")
async def ingest_jd_image(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Only JPEG, PNG, or WebP images are allowed.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 5MB.")

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(content)
        tmp_path = tmp.name

    text = ingest_from_image(tmp_path, API_KEY)
    os.unlink(tmp_path)

    if not text:
        raise HTTPException(status_code=422, detail="Couldn't extract text from this image.")
    return {"jd_text": text}


# ---------- Email Generation Endpoints ----------

@app.post("/api/generate")
@limiter.limit("5/minute")
@limiter.limit("20/day")
def generate_email(request: Request, req: GenerateEmailRequest, x_session_id: str = Header(...)):
    store = get_store(x_session_id)

    if not req.jd_text.strip():
        raise HTTPException(status_code=400, detail="Job description is required.")
    if store.is_empty():
        raise HTTPException(status_code=400, detail="Add at least one project to your portfolio first.")

    try:
        result = run_pipeline(
            req.jd_text, API_KEY, store,
            tone=req.tone,
            include_company_research=req.include_company_research
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail="Our AI service is temporarily unavailable or busy. Please try again in a few minutes."
        )

    return {
        "role": result["jd_info"].get("role", "Unknown role"),
        "email": result["final_email"],
        "matched_count": len(result.get("matched_links", []))
    }


@app.post("/api/regenerate")
@limiter.limit("5/minute")
@limiter.limit("20/day")
def regenerate_email(request: Request, req: RegenerateEmailRequest, x_session_id: str = Header(...)):
    store = get_store(x_session_id)

    jd_with_instruction = req.jd_text
    if req.instruction.strip():
        jd_with_instruction += f"\n\nAdditional instruction from user: {req.instruction.strip()}"

    try:
        result = run_pipeline(
            jd_with_instruction, API_KEY, store,
            tone=req.tone,
            include_company_research=req.include_company_research
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail="Our AI service is temporarily unavailable or busy. Please try again in a few minutes."
        )

    return {
        "role": result["jd_info"].get("role", "Unknown role"),
        "email": result["final_email"],
        "matched_count": len(result.get("matched_links", []))
    }


@app.get("/api/health")
def health_check():
    return {"status": "ok"}