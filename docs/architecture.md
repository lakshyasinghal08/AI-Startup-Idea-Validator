# Architecture Design Specification

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Program:** Infosys Springboard Virtual Internship 7.0 — Milestones 1–3  
**Status:** Milestone 3 Complete (8-Stage Multi-Agent Pipeline & Conversational Advisor)  

---

## 1. System Overview

The **AI-Based Startup Idea Validator with Market Analysis Assistance** is a decoupled client-server platform built on Clean Architecture principles. Founders submit a startup concept in plain language; `ValidationOrchestrator` executes a sequential 7-stage analysis pipeline (`Idea` → `Search` → `Market` → `Competitor` → `SWOT` → `MVP` → `Go-To-Market`) through shared `PipelineContext`, compiles a structured dashboard dossier, and caches session state in `AdvisorService` for interactive Stage 8 **Conversational Advisor** follow-up Q&A.

---

## 2. System Architecture Diagram

```mermaid
graph TB
    subgraph ClientTier ["Presentation Layer (React 19 + Vite + Tailwind)"]
        User["Founder / User"] --> SPA["React 19 Single Page App"]
        SPA --> ValidatorView["Validator & Dashboard View (Pipeline Banner + Report + Exports + Advisor Chat)"]
        ValidatorView --> AxiosClient["Axios API Client Layer (/api/v1)"]
    end

    subgraph GatewayTier ["API Gateway Layer (FastAPI ASGI :8000)"]
        AxiosClient -->|HTTP REST / JSON| FastAPIGateway["FastAPI Gateway"]
        FastAPIGateway --> RouteControllers["Route Controllers (/api/v1 & root aliases)"]
    end

    subgraph OrchestratedPipeline ["Sequential Multi-Agent Pipeline (ValidationOrchestrator + PipelineContext)"]
        RouteControllers --> HealthRoute["Health API (/health)"]
        RouteControllers --> IdeaRoute["Validation API (/idea/validate)"]
        RouteControllers --> SearchRoute["Search API (/search/market)"]
        RouteControllers --> AdvisorRoute["Advisor API (/advisor/chat)"]

        IdeaRoute --> Orchestrator["ValidationOrchestrator (PipelineContext)"]
        Orchestrator --> IdeaAgent["1. IdeaAgent"]
        IdeaAgent --> SearchAgent["2. SearchAgent (Tavily)"]
        SearchAgent --> MarketAgent["3. MarketAgent"]
        MarketAgent --> CompetitorAgent["4. CompetitorAgent"]
        CompetitorAgent --> SWOTAgent["5. SWOTAgent"]
        SWOTAgent --> MVPAgent["6. MVPRecommendationAgent"]
        MVPAgent --> GTMAgent["7. GoToMarketStrategyAgent"]
        GTMAgent --> ReportAgent["ReportAgent (Dossier Synthesis)"]
        ReportAgent --> AdvisorService["AdvisorService (Cached PipelineContext)"]
        AdvisorRoute --> AdvisorService
        AdvisorService --> AdvisorAgent["8. AdvisorAgent (Cached Q&A)"]
    end

    subgraph ExternalServices ["External Intelligence Services"]
        LLMService["LLMService (Groq LPU + Fallbacks)"] --> GroqAPI["Groq Cloud API"]
        TavilyService["TavilySearchService"] --> TavilyAPI["Tavily AI Search API"]
    end
```

---

## 3. Core Layers & Responsibilities

### 3.1 Presentation Layer (`frontend/src/`)
* **Dashboard & Pipeline UX:** Displays the 8-stage `PipelineProgressBanner`, `QuickSummaryGrid`, structured Market/Competitor/SWOT/MVP/Go-To-Market cards, sticky desktop/mobile navigation (`ReportNavigation.jsx`), Markdown/Copy/Print/PDF export (`exportReport.js`), and interactive **Ask Your AI Startup Advisor** chat (`AdvisorPanel.jsx`).
* **Resilient API Client (`src/api/client.js` & `ideaApi.js`):** Standardizes `/api/v1` base URL resolution and error formatting.

### 3.2 API Gateway Layer (`backend/app/api/routes/`)
* `GET /api/v1/health/`: Liveness and readiness check.
* `POST /api/v1/idea/validate` (alias `/idea/validate`): Triggers `ValidationOrchestrator`, stores cached `PipelineContext` in `AdvisorService`, and returns `ApiResponse[IdeaValidationResponse]`.
* `GET /api/v1/idea/{idea_id}`: Retrieves validation dossier.
* `POST /api/v1/search/market`: Direct web search queries via `SearchAgent` / Tavily.
* `POST /api/v1/advisor/chat` (plus `GET`/`DELETE /advisor/session/{session_id}`): Multi-turn advisory Q&A over cached session state without external search re-runs.

### 3.3 Orchestrator, Services & Agent Layer (`backend/app/`)
* **Sequential Orchestration (`orchestrator.py`):** Stages 1–4 (`Idea`, `Search`, `Market`, `Competitor`) are critical; Stages 5–7 (`SWOT`, `MVP`, `Go-To-Market`) isolate non-critical failures gracefully with structured warning logs while preserving all upstream sections.
* **Shared Context Helpers (`utils/helpers.py`):** Centralizes deduplication and compact context summarization across `SWOTAgent`, `MVPRecommendationAgent`, `GoToMarketStrategyAgent`, and `AdvisorService`.
* **Session Caching (`services/advisor_service.py`):** Thread-safe LRU cache holding `PipelineContext.advisor_context` and sliding conversation history per `session_id`.
