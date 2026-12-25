# Contributing Guide

Thank you for contributing to **AI-Based Startup Idea Validator with Market Analysis Assistance**.
Please keep pull requests clean, focused, backward compatible, and verified with the full test and lint suite.

## Development Setup

### Prerequisites
- **Python 3.12+** (backend virtual environment recommended)
- **Node.js 20+** and **npm 10+**
- **API Keys**:
  - `GROQ_API_KEY` ([Groq Console](https://console.groq.com/))
  - `TAVILY_API_KEY` ([Tavily API](https://tavily.com/))

### Backend Setup
```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install ruff pyright pytest
```

Configure environment variables in `backend/.env` (or repository root `.env`):
```env
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
GROQ_MODEL=llama-3.3-70b-versatile
TAVILY_MAX_RESULTS=5
FRONTEND_URL=http://localhost:5173
```

Start the FastAPI backend:
```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm ci
npm run dev
```

Configure `frontend/.env` when pointing at a non-default backend:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
```

## Architecture Principles

1. **Orchestrator-Controlled Pipeline**: All multi-agent execution flows strictly through `ValidationOrchestrator` and `PipelineContext` (`backend/app/orchestrator/`). Do not bypass the orchestrator inside route handlers.
2. **Cache-Grounded Advisor**: `AdvisorAgent` and `AdvisorService` answer strictly from cached `PipelineContext` state and must never invoke live Tavily search or upstream pipeline agents.
3. **Backward Compatibility**: Preserve all existing REST API paths (`/api/v1/idea/validate`, `/api/v1/advisor/chat`, `/api/v1/health`, `/api/v1/feedback/`) and existing fields on `IdeaValidationResponse`.
4. **Honest Evidence Reporting**: Never fabricate market sizing, competitor pricing, or citations. Unverified claims must surface explicitly in `missing_evidence` or `"Not available from current search results."`.

## Quality Checks Before Opening a PR

Run every check from the project root and ensure zero failures:

```bash
# Backend linting, static type checking & tests
ruff check backend
pyright backend
pytest backend/tests -v

# Frontend production build
npm --prefix frontend run build

# End-to-end UI suite (when @playwright/test is installed)
npm --prefix frontend run test:e2e
```

## Pull Request Checklist
- [ ] New backend functions/routes have unit and FastAPI `TestClient` tests.
- [ ] No hardcoded secrets, API keys, or mock responses injected into production logic.
- [ ] `ruff check`, `pyright`, `pytest`, and `npm run build` pass with zero errors.
- [ ] Documentation (`README.md`, `CHANGELOG.md`, `docs/`) updated if behavior or endpoints changed.
