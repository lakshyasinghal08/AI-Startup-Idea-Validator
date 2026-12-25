# System Architecture Specification (Release v1.2.0 / Milestone 4)

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Status:** Milestone 4 Complete (Multi-Agent Pipeline, Decision Engine, Report Delivery, QA & Documentation)  

---

## 1. System Overview

The **AI-Based Startup Idea Validator** is a decoupled client-server platform engineered for evidence-grounded startup diligence. A founder submits a startup concept in plain English; the React 19 SPA dispatches it to the FastAPI ASGI gateway, which enforces security headers, input sanitization, request correlation IDs, and per-IP sliding-window rate limits before invoking `ValidationOrchestrator`. Seven sequential stages pass shared structured state through `PipelineContext`, after which `StrategicDecisionEngine` audits cross-stage consistency, `ReportAgent` synthesizes an executive dossier with explicit uncertainty and source citations, `AdvisorService` caches session context for follow-up Q&A without re-running web searches, and `FeedbackService` records optional quality feedback.

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TB
    subgraph ClientTier ["Presentation Layer (React 19 + Vite + Tailwind on Vercel)"]
        User["Founder / Investor / Mentor"] --> SPA["React 19 Lazy-Loaded Routes (App.jsx)"]
        SPA --> InputUI["IdeaInputCard & WritingTipsCard (Alnum + Length Guards)"]
        SPA --> LoadingUI["ValidationLoadingState (Estimated Stage Progress)"]
        SPA --> ReportUI["ReportView (14-Section Consulting Workspace + Transparency Drawer)"]
        ReportUI --> Exporters["Markdown Tables, Print & Save-as-PDF (exportReport.js)"]
        ReportUI --> AdvisorUI["AdvisorPanel (Trade-Offs & Failure-Mode Q&A)"]
        ReportUI --> FeedbackUI["ReportFeedbackBar (Ratings & Section Flags)"]
        SPA --> AxiosClient["Axios HTTP Client (240s Timeout, Error Normalization)"]
    end

    subgraph GatewayTier ["API & Observability Gateway (FastAPI ASGI on Render)"]
        AxiosClient -->|HTTPS JSON| FastAPI["FastAPI Application (main.py v1.2.0)"]
        FastAPI --> Middleware["Observability & Security Middleware\n(X-Request-ID, X-Response-Time-Ms, RateLimit 429, Security Headers)"]
        Middleware --> Routers["Versioned Routers (/api/v1/* + Root Aliases)"]
    end

    subgraph OrchestrationTier ["Multi-Agent Orchestration & Decision Core"]
        Routers --> Health["/health/ (Readiness Booleans)"]
        Routers --> IdeaEp["/idea/validate & /idea/{id}"]
        Routers --> SearchEp["/search/market"]
        Routers --> AdvisorEp["/advisor/chat & /advisor/session/{id}"]
        Routers --> FeedbackEp["/feedback/ & /feedback/{report_id}"]

        IdeaEp --> Orch["ValidationOrchestrator (PipelineContext)"]
        Orch --> A1["1. IdeaAgent (Critical)"]
        A1 --> A2["2. SearchAgent (4 Parallel Queries, Critical)"]
        A2 --> A3["3. MarketAgent (Critical)"]
        A3 --> A4["4. CompetitorAgent (Critical)"]
        A4 --> A5["5. SWOTAgent (Non-Critical Fallback)"]
        A5 --> A6["6. MVPRecommendationAgent (Non-Critical Fallback)"]
        A6 --> A7["7. GoToMarketStrategyAgent (Non-Critical Fallback)"]
        A7 --> DE["8. StrategicDecisionEngine (Deterministic Consistency + 11-Factor Scorecard)"]
        DE --> RA["9. ReportAgent (Dossier Synthesis + Source/Gap Transparency)"]
        RA --> AC["AdvisorService Cache (200 LRU Sessions)"]
        AdvisorEp --> AC
        AC --> AA["10. AdvisorAgent (Cached Follow-Up Q&A)"]
        FeedbackEp --> FS["FeedbackService (500 Bounded Records)"]
    end

    subgraph ExternalServices ["External AI & Web Search Services"]
        LLM["LLMService (Groq Primary + Backup Cascade + JSON Repair)"] --> Groq["Groq Cloud LPU API"]
        Tavily["TavilySearchService"] --> TavilyAPI["Tavily Live Search API"]
    end

    A1 -.-> LLM
    A3 -.-> LLM
    A4 -.-> LLM
    A5 -.-> LLM
    A6 -.-> LLM
    A7 -.-> LLM
    AA -.-> LLM
    A2 -.-> Tavily
```

---

## 3. Pipeline Architecture Summary

### 3.1 Frontend Architecture (`frontend/src/`)
- **Code Splitting (`vite.config.js`, `App.jsx`):** `React.lazy` splits `HomePage`, `ValidatorPage`, `AboutPage`, and `NotFoundPage`, while Rollup `manualChunks` separates `react-vendor` and `ui-icons`.
- **Consulting Workspace (`ReportView.jsx`, `StrategicVisuals.jsx`):** Organizes all 14 rendered sections (`11` Milestone 4 canonical deliverables + Investor/Founder Lens & Advisor context) across 5 WCAG keyboard-accessible tabs (`ArrowLeft`/`ArrowRight`/`Home`/`End`), plus a collapsible **Sources, Confidence & Missing Evidence** transparency drawer that auto-expands in Print/PDF.
- **Resilient Export Pipeline (`exportReport.js`, `index.css`):** Escapes Markdown pipes/newlines, formats Competitor Matrix & Business Scorecard tables, converts nested objects safely via `humanizeItem()`, configures `@media print` A4 page/table rules, and surfaces timed export status/Retry banners.

### 3.2 Backend Architecture (`backend/app/`)
- **Middleware (`main.py`, `core/security.py`, `core/logging.py`):**
  - Correlation `X-Request-ID` propagated via `contextvars.ContextVar` into every log line (`[req_...]`).
  - Thread-safe sliding-window `InMemoryRateLimiter` (`20 req/min` pipeline endpoints, `120 req/min` general outside `ENVIRONMENT=test`).
  - Defensive HTTP headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`) + strict CORS method allowlist (`GET`, `POST`, `DELETE`, `OPTIONS`).
- **Search Pipeline (`search_agent.py`, `utils/validation.py`):** Executes 4 targeted Tavily queries concurrently (`ThreadPoolExecutor`), drops job-board/social spam domains (`_LOW_VALUE_DOMAINS`), enforces `max_per_domain=2` diversity caps, and sorts results by descending relevance `score`.
- **Decision, Report, Advisor & Feedback Pipelines:** Run deterministically inside `ValidationOrchestrator` (`PipelineContext`), `ReportAgent`, `AdvisorService`, and `FeedbackService` with thread-safe bounded `OrderedDict` stores.
