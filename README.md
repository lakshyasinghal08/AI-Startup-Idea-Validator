# AI-Based Startup Idea Validator with Market Analysis Assistance

<div align="center">

![Infosys Springboard](https://img.shields.io/badge/Infosys_Springboard-Virtual_Internship_7.0-007acc?style=for-the-badge&logo=infosys&logoColor=white)
![Author](https://img.shields.io/badge/Author-Lakshya_Singhal-blue?style=for-the-badge&logo=github)
![Python Version](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React-19.0-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-6.0-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LPU_Inference-F05A28?style=for-the-badge&logo=groq&logoColor=white)
![Tavily](https://img.shields.io/badge/Tavily-Live_Search_API-4F46E5?style=for-the-badge&logo=tavily&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-Frontend_Deployment-000000?style=for-the-badge&logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Render-Backend_Deployment-46E3B7?style=for-the-badge&logo=render&logoColor=black)
![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

<p align="center">
  <strong>An Enterprise-Grade Multi-Agent AI System for Automated Startup Idea Feasibility Scoring, Real-Time Market Intelligence via Tavily Search, Competitor Moat Analysis, and Management Consulting Dossier Synthesis.</strong>
</p>

[Live Web Application](https://ai-startup-idea-validator-zeta.vercel.app/) • [Interactive API Docs](https://ai-startup-idea-validator-rlfz.onrender.com/docs) • [Research Note](docs/research-note.md) • [System Architecture](docs/architecture.md) • [Agent Design](docs/agent-design.md) • [Data Models](docs/data-models.md) • [Agile Sprint Plan](agile/SprintPlan.md) • [Task Sheet](agile/TaskSheet.md)

</div>

---

## 1. Live Deployment

The system is deployed and fully accessible in production across independent cloud platforms:

| Service | Platform | Environment | Live URL | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Frontend Web App** | Vercel | Production (React 19 + Vite) | [https://ai-startup-idea-validator-zeta.vercel.app/](https://ai-startup-idea-validator-zeta.vercel.app/) | ![Active](https://img.shields.io/badge/Status-Live-emerald?style=flat-square) |
| **Backend REST API** | Render | Production (FastAPI ASGI) | [https://ai-startup-idea-validator-rlfz.onrender.com/](https://ai-startup-idea-validator-rlfz.onrender.com/) | ![Active](https://img.shields.io/badge/Status-Live-emerald?style=flat-square) |
| **Interactive API Docs** | Render | Swagger UI (`/docs`) | [https://ai-startup-idea-validator-rlfz.onrender.com/docs](https://ai-startup-idea-validator-rlfz.onrender.com/docs) | ![Active](https://img.shields.io/badge/Status-Live-emerald?style=flat-square) |
| **Alternative API Docs** | Render | ReDoc (`/redoc`) | [https://ai-startup-idea-validator-rlfz.onrender.com/redoc](https://ai-startup-idea-validator-rlfz.onrender.com/redoc) | ![Active](https://img.shields.io/badge/Status-Live-emerald?style=flat-square) |
| **API Health Probe** | Render | Health Check (`/api/v1/health/`) | [https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/](https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/) | ![Active](https://img.shields.io/badge/Status-200_OK-emerald?style=flat-square) |

---

## 2. Project Status & Milestone Tracking

| Milestone | Scope & Core Deliverables | Target Timeline | Status |
| :---: | :--- | :---: | :---: |
| **Milestone 1** | Decoupled client-server architecture, single-input UI, `IdeaAgent` extraction, `SearchAgent` live Tavily queries, strict error validation, zero synthetic data, and GitHub Actions CI. | Sprint 1 | ✅ **Completed** |
| **Milestone 2** | Multi-Agent Intelligence Pipeline: `MarketAgent` quantitative sizing/trends, `CompetitorAgent` real competitor benchmarking, `SWOTAgent` 4-quadrant strategic matrix, `ReportAgent` 16-section dossier synthesis, Vercel SPA routing, and live staging on Render. | Sprint 2 | ✅ **Completed** |
| **Milestone 3** | Orchestrated Multi-Agent Intelligence & Advisory: `ValidationOrchestrator` + `PipelineContext`, LLM-backed `SWOTAgent`, lean `MVPRecommendationAgent`, 16-section `GoToMarketStrategyAgent`, `AdvisorService` + `AdvisorAgent` (`POST /api/v1/advisor/chat`), and updated React dashboard, navigation, pipeline visualization & exports. | Sprint 3 | ✅ **Completed** |
| **Milestone 4** | Downloadable PDF/DOCX consulting reports, interactive investor pitch decks, and dynamic market telemetry charts. | Sprint 4 | 📅 **Backlog** |
| **Milestone 5** | Persistent PostgreSQL storage, SQLAlchemy ORM, OAuth2 user authentication, team collaboration workspaces, and saved report history. | Sprint 5 | 📅 **Backlog** |

---

## 3. Project Overview

### Problem Statement
Over **90% of early-stage startups fail**, and the leading cause is **lack of market demand**—founders invest capital and months of effort building products before validating customer pain points, competitor landscapes, and unit economics. Traditional market research is slow, expensive, and often biased.

### Solution
The **AI-Based Startup Idea Validator** automates early-stage venture evaluation. A founder submits a raw, natural language concept (e.g., *"An AI platform that helps students prepare for interviews with real-time vocal feedback"*). The platform:
1. Deconstructs the concept into structured venture dimensions (target audience, business model, problem-solution fit).
2. Performs real-time web research using the **Tavily AI Search API** to identify live competitors, growth trends, and industry developments.
3. Synthesizes a structured, executive-grade validation brief in seconds.

---

## 4. Multi-Agent Architecture

The validation pipeline executes in a strict evidence-driven pipeline where each downstream agent builds upon the verified outputs and search intelligence of prior agents:

```
[ User Startup Idea ]
         │
         ▼
┌──────────────────────┐
│  1. Idea Agent       │ ───► Groq LLM extracts structured business attributes
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  2. Search Agent     │ ───► Live parallel queries via Tavily AI Search API
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  3. Market Agent     │ ───► TAM/SAM/SOM sizing, CAGR & market trends
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  4. Competitor Agent │ ───► Real competitor benchmarking, pricing, gaps & moats
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  5. SWOT Agent       │ ───► Evidence-grounded 4-quadrant SWOT & venture risks
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  6. MVP Agent        │ ───► MoSCoW feature scope, tech stack & validation metrics
└──────────────────────┘
         │
         ▼
┌──────────────────────┐
│  7. Go-To-Market     │ ───► ICP, beachhead, pricing, channels & First 100 plan
└──────────────────────┘
         │
         ▼
┌──────────────────────┐      ┌────────────────────────────┐
│    Report Agent      │ ───► │  PipelineContext Session   │
└──────────────────────┘      │  Cache (AdvisorService)    │
         │                    └────────────────────────────┘
         ▼                                  │
[ Structured JSON Response ]                ▼
                              ┌────────────────────────────┐
                              │  8. Conversational Advisor │
                              │  POST /api/v1/advisor/chat │
                              └────────────────────────────┘
```

---

## 5. System Workflow

The end-to-end execution flow connects the user interface to high-performance inference and real-time search:

```
User (Browser)
     │
     │ 1. Submits startup idea description
     ▼
Frontend (React 19 + Vite on Vercel)
     │
     │ 2. Sends POST /api/v1/idea/validate (Axios, 120s timeout)
     ▼
Backend Gateway (FastAPI on Render)
     │
     │ 3. Validates Pydantic schema & checks API keys
     ├──────────────────────────┐
     ▼                          ▼
Idea Agent                 Search Agent
     │                          │
     │ 4. Groq LLM Inference    │ 5. Tavily Search API
     │    (openai/gpt-oss-120b) │    (3 parallel queries)
     ▼                          ▼
Structured Idea JSON       15 Live Web Snippets
     │                          │
     └──────────┬───────────────┘
                ▼
          Market Agent ────► Groq LLM (TAM, SAM, SOM, CAGR, Trends)
                │
                ▼
        Competitor Agent ──► Groq LLM (Real Companies, Gaps, Pricing, Moats)
                │
                ▼
           SWOT Agent ─────► Strategic 4-Quadrant Matrix
                │
                ▼
          Report Agent ────► 16-Section Consulting Dossier + Scores
                │
                │ 6. Returns structured JSON envelope (HTTP 200)
                ▼
Frontend Displays McKinsey/BCG-Grade Validation Report
```

---

## 6. Agent Responsibilities

| Agent | Purpose | Primary Inputs | Standardized Outputs |
| :--- | :--- | :--- | :--- |
| **Idea Agent** | Deconstructs unstructured natural language ideas into structured business parameters. | Raw idea text string | `{ "startup_name", "industry", "problem", "solution", "target_users", "business_model", "value_proposition" }` |
| **Search Agent** | Formulates targeted research queries and collects real-time web intelligence snippets. | Startup metadata, industry, problem/solution statement | Deduplicated live Tavily search snippets (`title`, `url`, `content`, `score`) |
| **Market Agent** | Estimates addressable market scale, growth rates, customer personas, and demand signals. | Structured Idea JSON + Tavily search snippets | `tam`, `sam`, `som`, `cagr`, `customer_segments`, `trends`, `opportunities`, `challenges` |
| **Competitor Agent** | Identifies real commercial competitors, benchmarks features, extracts pricing, and maps market gaps. | Structured Idea JSON + Tavily search snippets + Market data | `direct_competitors`, `market_gaps`, `defensive_moats`, `comparison_summary` |
| **SWOT Agent** | Generates evidence-grounded SWOT quadrants, categorized risks, severities, and mitigations. | Structured Idea + Market Data + Competitor Data | `SWOTRiskOutput` (`strengths`, `weaknesses`, `opportunities`, `threats`, categorized risks, `risk_severity`, `risk_mitigation_recommendations`) |
| **MVP Recommendation Agent** | Prioritizes minimum viable features via MoSCoW, build phases, tech stack, and pilot KPIs. | Structured Idea + Market + Competitor + SWOT | `MVPRecommendationOutput` (core value proposition, MoSCoW lists, tech stack, timeline, metrics, criteria) |
| **Go-To-Market Agent** | Builds an early-stage launch strategy covering ICP, beachhead, pricing, channels, and First 100 playbook. | Structured Idea + Market + Competitor + SWOT + MVP | `GoToMarketStrategyOutput` (16 strongly-typed launch sections with evidence reasoning) |
| **Conversational Advisor** | Answers interactive founder follow-up questions strictly from cached `PipelineContext` without re-running search/agents. | `session_id` + `message` + conversation history | `ConversationalAdvisorOutput` (`success`, `answer`, `referenced_sections`, `actionable_next_steps`, `follow_up_questions`) |
| **Report Agent** | Compiles validation dossier sections and overall composite feasibility score. | Upstream agent outputs | `IdeaValidationResponse` dossier (`executive_summary`, `market_analysis`, `competitor_analysis`, `swot_analysis`, `mvp_recommendations`, `gtm_strategy`, scores) |

---

## 7. Technology Decisions & Rationale

| Technology | Role | Engineering Rationale |
| :--- | :--- | :--- |
| **FastAPI** | Backend Framework | High-performance ASGI framework with native asynchronous support, automatic OpenAPI/Swagger documentation generation, and strict runtime type validation via Pydantic v2. |
| **React 19** | Frontend Library | Component-based declarative UI leveraging modern React 19 primitives, concurrent rendering, and clean separation between UI components and API clients. |
| **Vite** | Frontend Tooling | Instant Hot Module Replacement (HMR), sub-second local dev boot times, and Rollup-optimized production bundling producing minimal gzip footprints. |
| **Tailwind CSS** | Styling | Utility-first CSS framework ensuring consistent spacing, institutional color palettes (slate, emerald, blue), full mobile responsiveness, and zero stylesheet bloat. |
| **Groq Cloud API** | Primary LLM Inference | Ultra-low latency LPU (Language Processing Unit) inference delivering 300+ tokens/second. Enables multi-turn agent reasoning without user-facing latency bottlenecks. |
| **Tavily AI Search** | Live Market Search | Search engine purpose-built for AI agents. Delivers clean, pre-parsed textual snippets, eliminates web scraping boilerplate, and returns authoritative market evidence. |
| **Render** | Backend Hosting | Native Python ASGI web service hosting, automatic SSL/TLS termination, Git-integrated zero-downtime deploys, and environment variable isolation. |
| **Vercel** | Frontend Hosting | Global Edge Network CDN, automated preview builds for pull requests, sub-second TTFB, and seamless SPA URL rewriting. |

---

## 8. Deployment Architecture

```
┌────────────────────────────────────────────────────────┐
│                   CLIENT APPLICATION                   │
│         React 19 + Vite SPA (Hosted on Vercel)         │
│     URL: https://ai-startup-idea-validator-zeta.vercel.app     │
└────────────────────────────────────────────────────────┘
                            │
                            │ HTTPS / REST (JSON)
                            │ Header: Content-Type: application/json
                            ▼
┌────────────────────────────────────────────────────────┐
│                   BACKEND API GATEWAY                  │
│            FastAPI ASGI (Hosted on Render)             │
│   URL: https://ai-startup-idea-validator-rlfz.onrender.com   │
│                                                        │
│  • CORS Middleware (Regex: https://.*\.vercel\.app)   │
│  • Dual-Route Aliasing: /api/v1/idea & /idea          │
│  • Pydantic v2 Request Validation & Schema Envelopes   │
└────────────────────────────────────────────────────────┘
            │                                │
            │ REST Inference                 │ REST Search
            │ (Bearer Auth)                  │ (API-Key Auth)
            ▼                                ▼
┌────────────────────────┐      ┌────────────────────────┐
│    Groq Cloud (LPU)    │      │    Tavily AI Search    │
│  openai/gpt-oss-120b   │      │  Real-Time Web Search  │
│  High-Velocity LLM     │      │  Market Intelligence   │
└────────────────────────┘      └────────────────────────┘
```

---

## 9. Environment Variables & Configuration

Create a `.env` file in the project root or in `backend/` (refer to `backend/.env.example`):

```bash
cp backend/.env.example backend/.env
```

| Variable | Environment | Required | Default | Description |
| :--- | :---: | :---: | :--- | :--- |
| `APP_NAME` | Backend | No | `AI-Startup-Idea-Validator` | Human-readable application title. |
| `ENVIRONMENT` | Backend | Yes | `development` | Deployment environment (`development` or `production`). |
| `HOST` | Backend | No | `0.0.0.0` | ASGI bind host. |
| `PORT` | Backend | No | `8000` | Port for ASGI server (`$PORT` dynamically injected on Render). |
| `API_PREFIX` | Backend | No | `/api/v1` | Global routing prefix for versioned endpoints. |
| `FRONTEND_URL` | Backend | Yes | `http://localhost:5173` | Allowed CORS origin (production: Vercel frontend URL). |
| `DEFAULT_LLM_PROVIDER` | Backend | Yes | `groq` | Primary LLM inference provider (`groq`, `gemini`, `openai`). |
| `GROQ_API_KEY` | Backend | Yes | `""` | Authentication key for Groq Cloud LPU inference. |
| `GROQ_MODEL` | Backend | No | `openai/gpt-oss-120b` | Model identifier on Groq (with auto-fallback cascade). |
| `GEMINI_API_KEY` | Backend | No | `""` | Optional fallback key for Google Gemini models. |
| `TAVILY_API_KEY` | Backend | Yes | `""` | Authentication key for Tavily live web market search. |
| `LOG_LEVEL` | Backend | No | `INFO` | Application logging verbosity (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |
| `VITE_API_BASE_URL` | Frontend | Yes | `/api/v1` | Base URL pointing to the deployed backend on Render. |
| `VITE_API_URL` | Frontend | No | `""` | Alternative base URL fallback supported by client. |

> [!CAUTION]
> Never commit actual API keys or secret credentials to Git. Store secrets in Render and Vercel dashboard environment settings.

---

## 10. Repository Folder Structure

```text
AI-Startup-Idea-Validator/
├── .github/
│   └── workflows/
│       ├── backend.yml            # Automated pytest, ruff & pyright CI
│       └── frontend.yml           # Automated Vite production build & lint CI
│
├── agile/
│   ├── SprintPlan.md              # Agile Scrum Sprint plan & Definition of Done
│   └── TaskSheet.md               # Work allocations & PR tracking (Lakshya, Poojitha, Sahil, Supritha)
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── orchestrator.py    # ValidationOrchestrator & PipelineContext coordinator
│   │   │   ├── idea_agent.py      # IdeaAgent: LLM business parameter extraction
│   │   │   ├── search_agent.py    # SearchAgent: Parallel Tavily query generation
│   │   │   ├── market_agent.py    # MarketAgent: TAM/SAM/SOM sizing & trend synthesis
│   │   │   ├── competitor_agent.py# CompetitorAgent: Real competitor discovery & moats
│   │   │   ├── swot_agent.py      # SWOTAgent: Evidence-grounded SWOT & risk assessment
│   │   │   ├── mvp_agent.py       # MVPRecommendationAgent: Lean MoSCoW MVP roadmap
│   │   │   ├── gtm_agent.py       # GoToMarketStrategyAgent: 16-section launch playbook
│   │   │   ├── advisor_agent.py   # AdvisorAgent: Context-grounded Q&A advisor
│   │   │   ├── report_agent.py    # ReportAgent: Consulting dossier & score synthesis
│   │   │   └── __init__.py
│   │   │
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── health.py      # GET /api/v1/health/ reachability probe
│   │   │       ├── idea.py        # POST /api/v1/idea/validate & GET /api/v1/idea/{id}
│   │   │       ├── search.py      # POST /api/v1/search/market manual search
│   │   │       ├── advisor.py     # POST /api/v1/advisor/chat & session state routes
│   │   │       └── __init__.py
│   │   │
│   │   ├── core/
│   │   │   ├── config.py          # Centralized Pydantic BaseSettings & CORS logic
│   │   │   ├── logging.py         # Structured logging configuration
│   │   │   └── __init__.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── idea_schema.py     # Pydantic request, validation, MVP, GTM & Advisor models
│   │   │   ├── response_schema.py # Generic ApiResponse[T] envelope
│   │   │   └── __init__.py
│   │   │
│   │   ├── services/
│   │   │   ├── llm_service.py     # Multi-provider LLM client with auto-cascade & JSON repair
│   │   │   ├── tavily_service.py  # Live Tavily Search API client
│   │   │   ├── advisor_service.py # Session-scoped PipelineContext cache & history manager
│   │   │   └── __init__.py
│   │   │
│   │   ├── utils/
│   │   │   ├── helpers.py         # Shared ID, deduplication & context summarizers
│   │   │   └── __init__.py
│   │   │
│   │   ├── main.py                # FastAPI ASGI application factory & lifespan
│   │   └── prompt.py              # Master system prompts & grounding directives
│   │
│   ├── tests/
│   │   ├── test_health.py         # Health, route registration & validation controller tests
│   │   ├── test_idea_agent.py     # IdeaAgent unit tests
│   │   ├── test_market_agent.py   # MarketAgent unit tests & schema enforcement
│   │   ├── test_competitor_agent.py # CompetitorAgent unit tests & LLM context checks
│   │   ├── test_orchestrator.py   # Sequential 7-stage orchestration & fault isolation tests
│   │   ├── test_swot_agent.py     # SWOTAgent & ReportAgent integration tests
│   │   ├── test_mvp_agent.py      # MVPRecommendationAgent unit & failure tests
│   │   ├── test_gtm_agent.py      # GoToMarketStrategyAgent unit & fallback tests
│   │   ├── test_advisor.py        # AdvisorAgent, AdvisorService & /advisor/chat tests
│   │   └── manual/test_llm_manual.py # Standalone manual LLM smoke script
│   │
│   ├── requirements.txt           # Production Python dependencies
│   ├── pytest.ini                 # Pytest runner configuration
│   ├── .env.example               # Backend environment variables template
│   └── README.md                  # Backend guide
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.js          # Normalized Axios client with 120s timeout
│   │   │   └── ideaApi.js         # API integration client methods
│   │   ├── components/common/     # Button, Card, Header, Footer
│   │   ├── context/
│   │   │   └── AppContext.jsx     # Global UI state management
│   │   ├── layouts/
│   │   │   └── MainLayout.jsx     # Navigation shell & footer layout
│   │   ├── pages/
│   │   │   ├── HomePage.jsx       # Overview landing page
│   │   │   ├── ValidatorPage.jsx  # Single-input form, live progress steps & report view
│   │   │   ├── AboutPage.jsx      # System architecture & documentation view
│   │   │   └── NotFoundPage.jsx   # 404 page
│   │   ├── styles/
│   │   │   └── index.css          # Tailwind CSS directives
│   │   ├── App.jsx                # Declarative React Router tree
│   │   └── main.jsx               # React 19 entrypoint
│   │
│   ├── package.json
│   ├── vite.config.js             # Vite configuration with local proxy
│   ├── tailwind.config.js         # Tailwind styling rules
│   └── vercel.json                # Vercel SPA client rewrite rules
│
├── docs/
│   ├── research-note.md           # Business frameworks & search API analysis
│   ├── architecture.md            # Clean Architecture specification
│   ├── agent-design.md            # Multi-agent coordination blueprint
│   ├── data-models.md             # Pydantic domain models & schemas
│   ├── milestone-1.md             # Milestone 1 overview
│   └── staging-deployment.md      # Deployment setup and verification guide
│
├── render.yaml                    # Render Infrastructure as Code configuration
├── vercel.json                    # Root Vercel SPA routing configuration
├── .gitignore
├── LICENSE
└── README.md
```

---

## 11. Installation & Execution Guide

### Prerequisites
- **Python:** 3.12+ (tested through 3.13)
- **Node.js:** 20+
- **npm:** 10+
- **Git**

### A. Backend Setup & Launch

```powershell
# 1. Navigate to backend directory
cd backend

# 2. Create and activate virtual environment
python -m venv .venv

# On Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# On macOS/Linux:
source .venv/bin/activate

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Start the FastAPI server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* **API Documentation (Swagger UI):** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **Health Check Probe:** [http://127.0.0.1:8000/api/v1/health/](http://127.0.0.1:8000/api/v1/health/)

### B. Frontend Setup & Launch

```powershell
# In a separate terminal, navigate to frontend
cd frontend

# 1. Install dependencies
npm install

# 2. Start the Vite development server
npm run dev
```
* **Web Application:** [http://localhost:5173](http://localhost:5173)

---

## 12. Automated Testing & Quality Assurance

The codebase enforces strict testing and static analysis standards:

```powershell
# 1. Run backend unit & integration tests
python -m pytest backend -v

# 2. Run Ruff linter
python -m ruff check backend

# 3. Run Pyright static type checker
python -m pyright backend

# 4. Run Frontend production build
npm --prefix frontend run build
```

### Test Coverage Highlights (22 Scenarios Passed)
- **Competitor Agent (`test_competitor_agent.py`):** Asserts real competitor parsing, dictionary-wrapped search ingestion, type checking, and LLM context passing.
- **Market Agent (`test_market_agent.py`):** Asserts standardized quantitative TAM/SAM/SOM extraction, malformed snippet handling, missing required field validation, and error propagation.
- **Health & API Routes (`test_health.py`):** Asserts `/health/` probes, dual route registration (`/api/v1` and root alias), single-input idea validation, report retrieval by ID, and strict HTTP 400 error responses on missing API keys.
- **CI Automation:** Workflows in `.github/workflows/` execute the full test suite and Vite build on every pull request to `main` and `staging`.

---

## 13. Realistic API Response Example

### Request: `POST /api/v1/idea/validate`

```json
{
  "idea": "I want to build an AI platform that helps students prepare for interviews."
}
```

### Response: `HTTP 200 OK`

```json
{
  "success": true,
  "message": "Idea validated successfully via multi-agent pipeline",
  "data": {
    "id": "idea_e3f91a",
    "title": "InterviewAI",
    "status": "completed",
    "overall_validation_score": 82.8,
    "scores": {
      "overall": 82.8,
      "feasibility": 85.0,
      "market_demand": 82.0,
      "uniqueness": 81.0
    },
    "industry": "EdTech & Career Tech",
    "business_model": "Freemium Subscription (SaaS)",
    "target_customers": "College students, recent graduates, and career switchers",
    "executive_summary": "InterviewAI demonstrates solid commercial viability by addressing acute interview anxiety and lack of affordable, personalized preparation through simulated multimodal AI coaching.",
    "market_research": "Live web market intelligence indicates expanding demand for automated career readiness tools across higher education.",
    "market_analysis": {
      "tam": "Broader U.S. EdTech market exceeds $96B (2026) projected to reach $240B by 2034.",
      "sam": "$4.5B Career readiness and online skill assessment segment.",
      "som": "$220M Initial beachhead targeting university student cohorts.",
      "cagr": "14.2% CAGR",
      "trends": [
        "Rapid migration toward automated interview screening across employers.",
        "Rising student demand for on-demand speech analytics.",
        "University career centers partnering with specialized SaaS providers."
      ]
    },
    "competitor_analysis": {
      "direct_competitors": [
        {
          "name": "Interviewing.io",
          "vulnerability": "High per-session fees and primarily technical/coding focus.",
          "strengths": ["Realistic mock sessions", "Top tech interviewers"],
          "pricing": "Pay-per-interview or monthly subscription",
          "source": "beatable.co"
        },
        {
          "name": "Pramp",
          "vulnerability": "Peer-to-peer quality varies widely; lacks automated AI diagnostics.",
          "strengths": ["Free collaborative practice", "Built-in code editor"],
          "pricing": "Free",
          "source": "beatable.co"
        },
        {
          "name": "Yoodli",
          "vulnerability": "Specialized for speech analysis rather than end-to-end technical simulation.",
          "strengths": ["Real-time speech analytics", "Behavioral coaching"],
          "pricing": "Not available in sources",
          "source": "careerclutch.ai"
        }
      ],
      "defensive_moats": [
        "Proprietary multimodal feedback loops (voice, video, code execution).",
        "High switching costs created by longitudinal performance telemetry.",
        "Direct integration into university LMS and career service portals."
      ],
      "market_gap": "A unified platform offering unlimited on-demand simulations combining both technical coding and behavioral soft-skill coaching.",
      "recommendation": "Position InterviewAI as a unified career copilot, launch campus pilot programs, and maintain a freemium student tier."
    },
    "swot_analysis": {
      "strengths": ["Automated 24/7 availability", "Zero human scheduling overhead", "Scalable unit economics"],
      "weaknesses": ["Early brand obscurity", "Model calibration across diverse accents"],
      "opportunities": ["Institutional university B2B licensing", "Corporate recruitment pre-screening"],
      "threats": ["Incumbent job platforms releasing bundled free AI tools", "Rapidly shifting employer interview formats"]
    },
    "recommendations": [
      "Phase 1 (Days 1-30): Conduct 25 discovery interviews with university career advisors.",
      "Phase 2 (Days 31-60): Ship lean MVP supporting speech analytics and 50 core coding questions.",
      "Phase 3 (Days 61-90): Secure 3 campus pilot agreements with career placement offices."
    ],
    "final_conclusion": "Strategic Verdict: Highly Viable with defined execution roadmap. Prioritize university partnerships for efficient beachhead customer acquisition."
  },
  "errors": null
}
```

---

## 14. Team & Work Allocations

Developed as part of the **Infosys Springboard Virtual Internship 7.0**. Work allocations and PR tracking are maintained in [`agile/TaskSheet.md`](agile/TaskSheet.md):

| Team Member | Role | Core Technical Contributions |
| :--- | :--- | :--- |
| **Lakshya Singhal** | Project Lead & Full Stack Architect | Overall Clean Architecture layout, FastAPI server scaffolding, multi-provider LLM service architecture with Groq LPU inference, GitHub Actions CI/CD workflows, Vercel/Render deployment orchestration, and documentation synthesis. |
| **Poojitha B** | Senior AI & Backend Engineer | `IdeaAgent` design for structured startup venture attribute extraction, Pydantic v2 domain schemas (`IdeaCreateRequest`, `IdeaValidationResponse`), strict HTTP 400 error handling, and business framework research (Lean Canvas / BMC). |
| **Sahil** | Senior Backend & Search Engineer | `TavilySearchService` REST integration, `SearchAgent` multi-vector query generation, direct search route controllers, search engine benchmarking, and backend unit test suite (`test_health.py`). |
| **Supritha N** | Senior Frontend & UI/UX Engineer | Minimalist single-input UI design, progressive loading indicators, consulting dossier report presentation view, centralized Axios HTTP client with error interceptors, and responsive Tailwind styling. |

---

## 15. Current Limitations

- **In-Memory Storage (Milestone 2):** Current validation reports are processed in-memory and returned via API responses. Reports are not yet stored in a persistent database (PostgreSQL storage planned for Milestone 5).
- **Search Dependency:** Market and competitor intelligence depends directly on outbound internet connectivity to `https://api.tavily.com` and public search engine index freshness.
- **LLM Non-Determinism:** LLM synthesis is temperature-calibrated ($0.2$) for strict analytical consistency; however, natural language phrasing may vary slightly across runs.
- **Rate Limits:** Free-tier usage is bounded by Groq Cloud rate limits and Tavily search query quotas (1,000 requests/month).

---

## 16. Roadmap

```
[ Milestone 1: Core Foundation ] ✅
├── Decoupled FastAPI + React 19 architecture
├── IdeaAgent (LLM Extraction) & SearchAgent (Tavily)
└── GitHub Actions CI/CD pipelines
         │
         ▼
[ Milestone 2: Multi-Agent Intelligence ] ✅
├── MarketAgent (TAM/SAM/SOM sizing & trends)
├── CompetitorAgent (Real competitors, gaps, moats)
├── SWOTAgent (4-quadrant strategic matrix)
├── ReportAgent (16-section consulting dossier)
└── Production Deployment (Vercel + Render)
         │
         ▼
[ Milestone 3: Orchestrated Intelligence & Advisory ] ✅
├── ValidationOrchestrator & PipelineContext
├── LLM-backed SWOT & Risk Analysis Agent
├── Lean MVP Feature Recommendation Agent
├── 16-Section Go-To-Market Strategy Agent
└── Conversational Advisor (AdvisorService + AdvisorAgent + UI Chat)
         │
         ▼
[ Milestone 4: Reporting & Presentation ] 📅
├── One-click PDF & DOCX consulting brief export
├── Presentation deck generator (Slidev / Marp)
└── Interactive market sizing visualization charts
         │
         ▼
[ Milestone 5: Persistence & Platform Scale ] 📅
├── PostgreSQL database with SQLAlchemy ORM
├── User authentication (OAuth2 / JWT)
└── Saved idea history & founder collaborative workspaces
```

---

## 17. License

Distributed under the **MIT License**. See [`LICENSE`](LICENSE) for complete details.
