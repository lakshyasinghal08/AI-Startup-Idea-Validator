# Mentor Demonstration & Walkthrough Package (v1.2.0)

## 1. 5-Minute Live Demo Script

1. **Hook & Problem Framing (0:00 – 0:45)**
   - Explain why founders waste months building unvalidated products using generic chatbots that hallucinate competitors and market numbers.
   - Show the landing page (`/`), highlighting the clean guided input card, writing quality cues, and 14-section report preview.
2. **Guided Idea Submission & Honest Progress UI (0:45 – 1:45)**
   - Click a sample pill (e.g., **Automated Clinic Triage**) or paste a fresh startup concept.
   - Point out client-side character guidance, keyboard submit (`Ctrl/Cmd + Enter`), and the **Multi-Agent Execution Sequence** view (`Typically finishes in 60–130 seconds`).
3. **Executive Decision Dossier & AI Transparency (1:45 – 3:00)**
   - Show Section **1. Executive Summary** (`Verdict`, `Confidence`, `Biggest Opportunity`, `Biggest Risk`, `Recommended Next Action`).
   - Expand **Sources, Confidence & Missing Evidence** to demonstrate grounded `source_urls`, confidence explanation, and explicit `missing_evidence` callouts (zero fabricated data).
   - Walk across the 5 focused consulting workspace tabs (`Executive Overview`, `Market & Competitors`, `SWOT, Scorecard & Risks`, `Action Plan, MVP & GTM`, `Advisor & Verdict`), showing keyboard arrow navigation (`ArrowLeft`/`ArrowRight`).
4. **Conversational Advisor & Feedback Loop (3:00 – 4:15)**
   - Switch to **5. Advisor & Verdict** and click *"What are the risks & when might this fail?"*.
   - Highlight the **Cached Context Active** badge: instant decision-oriented answer citing Trade-Offs, Failure Modes, and Validation Questions **without re-running Tavily or upstream agents**.
   - Click **Helpful**, add an optional comment, and submit feedback (`POST /api/v1/feedback/`).
5. **Exports & Engineering Architecture Wrap-Up (4:15 – 5:00)**
   - Click **Markdown** / **PDF** export to show the formatted 14-section dossier (including full Advisor session notes).
   - Close on observability (`X-Request-ID`, `/api/v1/health/`, 122 automated tests, CI checks).

## 1B. 10-Minute Technical & Architecture Deep-Dive Demo

- **Minutes 0–2 (Problem & Architecture Overview):** Present [`architecture-overview.pdf`](assets/architecture-overview.pdf) comparing single-prompt wrappers vs. orchestrated `ValidationOrchestrator` + `PipelineContext`.
- **Minutes 2–5 (Live Concept Submission & Pipeline Inspection):** Submit a startup idea; explain how [`SearchAgent`](../backend/app/agents/search_agent.py) runs 4 parallel Tavily queries and [`validation.py`](../backend/app/utils/validation.py) deduplicates noisy domains before passing context to Market, Competitor, SWOT, MVP, GTM, and [`DecisionEngine`](../backend/app/services/decision_engine.py).
- **Minutes 5–7 (Decision Intelligence & Transparency):** Inspect the 11-dimension Business Scorecard, Cross-Stage Consistency Audit, Priority Action Matrix, and collapsible **Sources, Confidence & Missing Evidence** drawer.
- **Minutes 7–8.5 (Cached Conversational Advisor & Feedback Loop):** Ask follow-up trade-off questions in [`AdvisorPanel`](../frontend/src/components/validator/AdvisorPanel.jsx) (`POST /api/v1/advisor/chat`), demonstrating instant cache-grounded reasoning without extra Tavily calls, then record rating via [`ReportFeedbackBar`](../frontend/src/components/validator/ReportFeedbackBar.jsx).
- **Minutes 8.5–10 (Security, Observability & Tests):** Walk through HTTP security headers, sliding-window rate limiting (`429`), `X-Request-ID` trace correlation, and `pytest` (`122` tests) / `ruff` / `pyright`.

## 1C. Business Value & Technical Engineering Narrative
- **Business Value:** Compresses days of unstructured founder desk research into a repeatable 14-section strategic brief with realistic competitor pricing benchmarks, lean MoSCoW MVP scope control, and actionable 7-30-90 day launch execution steps.
- **Technical Differentiation:** Deterministic validation boundaries around stochastic LLMs — structured Pydantic contracts, automatic Groq model cascade with bounded `retry-after` backoff, JSON truncation repair (`_close_truncated_json`), fault-isolated non-critical stages, and correlation-traced FastAPI middleware.

## 2. Four Cross-Domain Sample Startup Ideas & Expected Outputs

| Domain | Sample Prompt | Expected Competitor Signals | Expected Key Risks / Regulatory Wedge |
| :--- | :--- | :--- | :--- |
| **Healthcare SaaS** | *AI pre-visit symptom intake and EHR routing for independent outpatient clinics ($149/clinic/mo).* | Phreesia, IntakeQ, Clearwave | HIPAA BAA readiness, clinician trust, zero-IT CSV onboarding wedge |
| **EdTech / Career Tech** | *AI technical and behavioral interview coach with real-time speech & code rubric scoring ($15/mo).* | Interviewing.io, Pramp, Yoodli | Model latency/accent calibration, campus club distribution beachhead |
| **CleanTech / Fleet** | *AI route & cold-chain telemetry optimization cutting diesel consumption for mid-market freight fleets.* | Samsara, Verizon Connect, Project44 | Legacy telematics lock-in, hardware sensor onboarding friction |
| **FinTech / SMB Ops** | *Automated multi-bank cash flow forecasting and FX hedging alerts for SMB CFOs.* | Float, Jirav, Trovata | Open-banking API reliability, SOC2/financial data security posture |

## 3. Architecture & 10-Stage Agent Walkthrough

1. `IdeaAgent` — Deconstructs natural language into problem, solution, ICP, business model, and search keywords.
2. `SearchAgent` — Runs 4 parallel Tavily queries (competitors, pricing, sizing/CAGR, adoption barriers) with low-value domain filtering.
3. `MarketAgent` — Estimates TAM/SAM/SOM/CAGR, demand drivers, and evidence confidence strictly from retrieved snippets.
4. `CompetitorAgent` — Extracts factual vendor attributes and infers evidence-grounded competitive strengths and weaknesses.
5. `SWOTAgent` — Synthesizes non-overlapping Strengths, Weaknesses, Opportunities, Threats, and categorized business/technical/market/regulatory risks.
6. `MVPRecommendationAgent` — Effort-sorted MoSCoW scope (`Must Have` capped & focused), pragmatic tech stack, timeline, and validation metrics.
7. `GoToMarketStrategyAgent` — Actionable launch strategy covering ICP, beachhead market, pricing tiers, acquisition channels, and First 100 Customers playbook.
8. `DecisionEngine` + `ReportAgent` — Builds the 11-dimension qualitative Business Scorecard, Consistency Audit, Priority Matrix, and transparent 14-section report.
9. `AdvisorService` + `AdvisorAgent` — Multi-turn follow-up advisor answering solely from cached `PipelineContext`.
10. `FeedbackService` — Records optional quality ratings and section-level accuracy flags via `/api/v1/feedback/`.

## 4. Technical & Mentor Q&A

- **Q: How do you prevent LLM hallucinations in market sizing and competitors?**
  - Prompt rules forbid inventing numbers, `validation.py` strips bracket placeholders and filters noisy domains (`pinterest`, `quora`, etc.), and `ReportAgent` flags unverified TAM/SAM/CAGR or competitor pricing inside `missing_evidence` instead of guessing.
- **Q: What happens when Groq hits token/rate limits or a downstream stage fails?**
  - `LLMService` cascades automatically across backup models with `retry-after` backoff, and `ValidationOrchestrator` treats SWOT, MVP, and GTM as non-critical stages with graceful degradation so founders never lose Market & Competitor intelligence.
- **Q: Why does the Conversational Advisor avoid calling Tavily again?**
  - Speed, cost, determinism, and consistency: `AdvisorService` caches the serialized `PipelineContext` in memory per `session_id` (plus client `report_context` fallback if a container restarts), keeping follow-up responses fast and consistent with the report on screen.
- **Q: How is the backend protected in production?**
  - Strict Pydantic `max_length` bounds, prompt control-delimiter sanitization, per-IP sliding-window rate limiting (`429 + Retry-After`), defensive HTTP security headers (`nosniff`, `DENY`, `Permissions-Policy`), and `X-Request-ID` trace correlation across logs.

## 5. Known Limitations & Future Roadmap
- **Known Limitations:** Bounded in-memory storage (up to `200` report/advisor sessions & `500` feedback records); dependence on external Tavily & Groq connectivity and free-tier token quotas; single-worker in-memory rate limiting.
- **Future Roadmap:** Milestone 4 adds standalone DOCX/pitch-deck exports & interactive sizing telemetry charts; Milestone 5 introduces PostgreSQL/SQLAlchemy persistence, OAuth2/JWT user workspaces, and saved startup portfolios.
