# 📧 ColdMail AI

**AI-powered cold email generator** — job description se personalized, honest, and portfolio-grounded cold emails automatically generate karta hai using an agentic AI pipeline.

![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-LangGraph-1C3C3C)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=google&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorStore-FF6F00)
![Tests](https://img.shields.io/badge/Tests-24%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🔗 Live Demo

> 🚧 **Coming soon** — deployment in progress. Link will be added here once live.

- Frontend: `<placeholder — Vercel link>`
- Backend API: `<placeholder — Render link>`

---

## ✨ Features

- 🤖 **Full AI Pipeline** — JD input (text, URL, or image) → JD analysis → portfolio matching → optional company research → email writing → quality review, orchestrated with LangGraph
- 🛡️ **Safety Guardrails**
  - No fabricated experience — if portfolio doesn't match, generates an honest generic email instead of faking domain expertise
  - Company research hallucination prevention — only verified facts used, no invented stats
  - Portfolio-link grounding — tech claims only from verified stack, never copied from JD requirements
  - Relevance threshold filtering for irrelevant job descriptions
- 🔒 **Session-based Portfolio Isolation** — each browser session gets its own isolated ChromaDB collection
- ⏱️ **Rate Limiting** — session-based (not IP-based), 5/minute + 20/day, with graceful error handling
- 📱 **Responsive UI** — mobile-friendly with hamburger menu, premium Tailwind design
- ✅ **Fully Tested** — automated backend (pytest) + frontend (Vitest) test suites
- 🧪 **Extensively QA'd** — manually tested across diverse job descriptions and edge cases

---

## 🛠️ Tech Stack

**Backend:** FastAPI · LangChain · LangGraph · Google Gemini (`gemini-flash-lite-latest`) · ChromaDB · pytest

**Frontend:** React (Vite) · Tailwind CSS · Vitest

**DevOps:** GitHub Actions (CI/CD) · Render (backend hosting) · Vercel (frontend hosting)

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Node.js 20+
- A [Google Gemini API key](https://ai.google.dev/)

### 1. Clone the repository

```bash
git clone https://github.com/AbdullahQ-AI/cold-email-generator.git
cd cold-email-generator
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

Create a `.env` file in `backend/`:

```
GOOGLE_API_KEY=your_gemini_api_key_here
```

Run the backend:

```bash
uvicorn main:app --reload
```

### 3. Frontend setup

```bash
cd frontend
npm install
```

Create a `.env` file in `frontend/` (see `.env.example`):

```
VITE_API_URL=http://localhost:8000
```

Run the frontend:

```bash
npm run dev
```

---

## 🧪 Running Tests

**Backend:**

```bash
cd backend
pytest tests/ -v
```

**Frontend:**

```bash
cd frontend
npm run test -- --run
```

---

## 📁 Project Structure

```
cold-email-generator/
├── backend/
│   ├── agents/        # JD ingestion, analysis, portfolio matching,
│   │                     company research, email writing, quality review
│   ├── core/           # vectorstore, resume parser, GitHub fetcher, logger
│   ├── tests/          # pytest suite
│   └── main.py         # FastAPI entry point
├── frontend/
│   ├── src/
│   │   ├── components/ # UI components + tests
│   │   ├── api.js
│   │   └── App.jsx
└── .github/workflows/  # CI/CD pipeline
```

---

## 👤 Author

**Abdullah**
GitHub: [@AbdullahQ-AI](https://github.com/AbdullahQ-AI)

---

## 📄 License

This project is licensed under the MIT License.
