# 📧 ColdMail AI

**AI-powered cold email generator** that turns any job description into a personalized, honest, and portfolio-grounded cold email — powered by an agentic AI pipeline.

![React](https://img.shields.io/badge/React-Vite-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-LangGraph-1C3C3C)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?logo=google&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorStore-FF6F00)
![Tests](https://img.shields.io/badge/Tests-24%20passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🔗 Live Demo

- **Frontend:** [coldmailai-app.vercel.app](https://coldmailai-app.vercel.app)
- **Backend API:** [coldmail-ai-backend-h3efcvg5fua8cpa5.centralindia-01.azurewebsites.net](https://coldmail-ai-backend-h3efcvg5fua8cpa5.centralindia-01.azurewebsites.net/docs)

> ⚠️ The backend runs on Azure's free tier, which spins down after periods of inactivity. The first request after idle time may take 30–60 seconds to respond while the server wakes up.

---

## 📸 Screenshot

![ColdMail AI demo](./docs/demo-screenshot.png)

---

## ✨ Features

- 🤖 **Full AI Pipeline** — job description input (text, URL, or image) → JD analysis → portfolio matching → optional company research → email writing → quality review, all orchestrated with LangGraph
- 🛡️ **Safety Guardrails**
  - No fabricated experience — if the portfolio doesn't match, the system generates an honest, generic email instead of faking domain expertise
  - Company research hallucination prevention — only verified facts are used, no invented statistics
  - Portfolio-link grounding — technical claims are drawn only from the verified tech stack, never copied from job requirements
  - Relevance threshold filtering for irrelevant job descriptions
- 🔒 **Session-based Portfolio Isolation** — each browser session gets its own isolated ChromaDB collection
- ⏱️ **Rate Limiting** — session-based (not IP-based), 5/minute + 20/day, with graceful error handling
- 📱 **Responsive UI** — mobile-friendly with a hamburger menu and a premium Tailwind design
- ✅ **Fully Tested** — automated backend (pytest) and frontend (Vitest) test suites
- 🧪 **Extensively QA'd** — manually tested across diverse job descriptions and edge cases

---

## 🛠️ Tech Stack

**Backend:** FastAPI · LangChain · LangGraph · Google Gemini (`gemini-flash-lite-latest`) · ChromaDB · pytest

**Frontend:** React (Vite) · Tailwind CSS · Vitest

**DevOps:** GitHub Actions (CI/CD) · Microsoft Azure (backend hosting) · Vercel (frontend hosting)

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

The API will be available at `http://localhost:8000`.

### 3. Frontend setup

```bash
cd frontend
npm install
```

Create a `.env` file in `frontend/` (see `.env.example`):

```
VITE_API_BASE=http://localhost:8000/api
```

Run the frontend:

```bash
npm run dev
```

The app will be available at `http://localhost:5173`.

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
├── docs/                # screenshots and documentation assets
└── .github/workflows/  # CI/CD pipeline
```

---

## 👤 Author

**Abdullah**
GitHub: [@AbdullahQ-AI](https://github.com/AbdullahQ-AI)

---

## 📄 License

This project is licensed under the MIT License.
