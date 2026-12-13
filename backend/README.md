# AI-Startup-Idea-Validator - Backend Service

Modular, production-ready FastAPI backend powered by **Pydantic v2**, **Groq LPU Inference** (with multi-model and optional Gemini/OpenAI fallback), and **Tavily AI Search**. Coordinates an 8-stage sequential multi-agent pipeline (`ValidationOrchestrator` + `PipelineContext`) and cached session advisory (`AdvisorService`).

---

## Architecture Overview

```
backend/
├── app/
│   ├── api/
│   │   └── routes/                 # REST routers: health, idea, search, advisor
│   ├── agents/                     # Multi-agent pipeline & coordinator
│   │   ├── orchestrator.py         # ValidationOrchestrator + PipelineContext
│   │   ├── idea_agent.py           # Stage 1: Venture extraction & core scoring
│   │   ├── search_agent.py         # Stage 2: Parallel live Tavily queries
│   │   ├── market_agent.py         # Stage 3: Quantitative TAM/SAM/SOM & CAGR
│   │   ├── competitor_agent.py     # Stage 4: Comparative competitor & moat analysis
│   │   ├── swot_agent.py           # Stage 5: Grounded SWOT & multi-axis risk analysis
│   │   ├── mvp_agent.py            # Stage 6: MoSCoW MVP feature & tech roadmap
│   │   ├── gtm_agent.py            # Stage 7: 16-section early-stage GTM strategy
│   │   ├── report_agent.py         # Consulting report dossier synthesis
│   │   └── advisor_agent.py        # Stage 8: Grounded conversational follow-up Q&A
│   ├── core/                       # Settings (`config.py`) & structured logging
│   ├── models/                     # Domain dataclasses (`StartupIdea`, `ValidationReport`, `SearchResultCache`)
│   ├── schemas/                    # Strongly typed Pydantic v2 request/response schemas
│   ├── services/                   # `LLMService`, `TavilySearchService`, `AdvisorService`
│   ├── utils/                      # Sanitizers, deduplication & shared context summarizers
│   ├── prompt.py                   # System prompts for all AI agents
│   └── main.py                     # FastAPI application factory, CORS, and routers
├── tests/                          # Pytest unit, pipeline & integration suites
│   └── manual/                     # Manual live connectivity check script
├── pytest.ini                      # Pytest discovery & asyncio configuration
├── requirements.txt                # Python dependencies
├── Dockerfile                      # Container build definition
├── .env.example                    # Environment configuration template
└── README.md                       # Backend developer documentation
```

---

## Orchestration & AI Services

- **`ValidationOrchestrator` (`app/agents/orchestrator.py`)**: Executes `IdeaAgent`, `SearchAgent`, `MarketAgent`, and `CompetitorAgent` sequentially as critical core stages (with structured stage timing logs) and runs `SWOTAgent`, `MVPRecommendationAgent`, and `GoToMarketStrategyAgent` cleanly via `PipelineContext`, gracefully isolating non-critical downstream failures.
- **`LLMService` (`app/services/llm_service.py`)**: Routes structured JSON inference primarily through **Groq** (`openai/gpt-oss-120b` with automatic cascade to `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`, `llama-3.3-70b-versatile`, and `llama-3.1-8b-instant` on rate limits), with optional Gemini and OpenAI provider support. Raises explicit `LLMConfigurationError` when keys are missing — zero fabricated fallback reports.
- **`TavilySearchService` (`app/services/tavily_service.py`)**: Executes parallel real-time web queries across competitor landscape, market sizing, and customer demand signals.
- **`AdvisorService` (`app/services/advisor_service.py`)**: Caches summarized `PipelineContext` per validated `session_id` so `POST /api/v1/advisor/chat` answers follow-up questions without re-running Tavily or upstream pipeline agents.

---

## Local Development Setup

### 1. Prerequisites
- Python 3.12+ (tested through 3.13)
- `pip`

### 2. Environment Setup
```powershell
cd backend
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Environment Variables
```powershell
cp .env.example .env
```
Configure `GROQ_API_KEY` and `TAVILY_API_KEY` in `backend/.env` (optional: `GEMINI_API_KEY`, `OPENAI_API_KEY`, `FRONTEND_URL`).

### 4. Run the Server
```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **Health Check**: [http://127.0.0.1:8000/api/v1/health/](http://127.0.0.1:8000/api/v1/health/)

---

## Testing & Quality Checks

```powershell
python -m pytest -v
ruff check backend
pyright backend
```

---

## Deployment (Render)

Configured via root [`render.yaml`](../render.yaml):
- **Build Command**: `pip install -r backend/requirements.txt`
- **Start Command**: `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --app-dir backend`
- **Environment Variables**: `ENVIRONMENT=production`, `DEFAULT_LLM_PROVIDER=groq`, `GROQ_MODEL=openai/gpt-oss-120b`, `GROQ_API_KEY`, `TAVILY_API_KEY`, `FRONTEND_URL`
