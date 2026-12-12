# Multi-Agent System Design Specification

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Program:** Infosys Springboard Virtual Internship 7.0 — Milestones 1–3  
**Scope:** Complete 8-Stage Multi-Agent Orchestrator & Conversational Advisor Architecture  

---

## 1. Overview

The **AI Startup Idea Validator** uses specialized AI agents coordinated by `ValidationOrchestrator` over a shared `PipelineContext`. Each downstream stage consumes verified outputs from earlier stages without duplicate search or LLM passes.

---

## 2. Active 8-Stage Multi-Agent Pipeline

```mermaid
graph TD
    RawInput["Founder Input (Raw Startup Idea)"] --> Orchestrator["ValidationOrchestrator (PipelineContext)"]
    Orchestrator --> IdeaAgent["1. IdeaAgent (Critical)"]
    IdeaAgent --> SearchAgent["2. SearchAgent / Tavily (Critical)"]
    SearchAgent --> MarketAgent["3. MarketAgent (Critical)"]
    MarketAgent --> CompetitorAgent["4. CompetitorAgent (Critical)"]
    CompetitorAgent --> SWOTAgent["5. SWOTAgent (Non-Critical Fallback)"]
    SWOTAgent --> MVPAgent["6. MVPRecommendationAgent (Non-Critical Fallback)"]
    MVPAgent --> GTMAgent["7. GoToMarketStrategyAgent (Non-Critical Fallback)"]
    GTMAgent --> ReportAgent["ReportAgent + AdvisorService Cache"]
    ReportAgent --> AdvisorAgent["8. AdvisorAgent (Cached Follow-Up Q&A)"]
```

---

## 3. Agent Directory

1. **Idea Agent (`app/agents/idea_agent.py`):** Extracts structured business dimensions via Groq LPU (`LLMService`).
2. **Search Agent (`app/agents/search_agent.py`):** Executes parallel live web searches via `TavilySearchService`.
3. **Market Agent (`app/agents/market_agent.py`):** Synthesizes TAM/SAM/SOM sizing, CAGR, trends, and segments grounded in search evidence.
4. **Competitor Agent (`app/agents/competitor_agent.py`):** Extracts verified companies, offerings, pricing, market positions, strengths/weaknesses, gaps, and defensive moats.
5. **SWOT & Risk Agent (`app/agents/swot_agent.py`):** Generates evidence-backed SWOT quadrants, categorized risks, severities, and mitigations (`SWOTRiskOutput`).
6. **MVP Feature Recommendation Agent (`app/agents/mvp_agent.py`):** Produces prioritized MoSCoW scope, build order, pragmatic tech stack, timeline, metrics, and success criteria (`MVPRecommendationOutput`).
7. **Go-To-Market Strategy Agent (`app/agents/gtm_agent.py`):** Formulates an early-stage 16-section launch playbook including ICP, beachhead wedge, pricing, channels, and First 100 Customers roadmap (`GoToMarketStrategyOutput`).
8. **Conversational Advisor (`app/agents/advisor_agent.py` + `app/services/advisor_service.py`):** Answers multi-turn follow-up questions strictly from cached `PipelineContext` without re-running Tavily or upstream stages (`ConversationalAdvisorOutput`).
