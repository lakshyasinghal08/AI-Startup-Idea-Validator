# Agent & Decision Subsystem Reference (v1.2.0)

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Scope:** Complete contracts, failure isolation, and interactions across all pipeline stages  

---

## 1. Orchestration Flow Diagram (`ValidationOrchestrator` + `PipelineContext`)

```mermaid
flowchart TD
    In["Raw Idea Text + Optional Overrides"] --> Val["Pydantic Input Guard\n(>=5 alnum, <=5000 chars, sanitize)"]
    Val --> Ctx["Initialize PipelineContext"]
    Ctx --> Idea["IdeaAgent (Critical -> 500/400 on fail)"]
    Idea --> Search["SearchAgent (Critical -> 502/400 on fail)"]
    Search --> Market["MarketAgent (Critical -> 500 on fail)"]
    Market --> Comp["CompetitorAgent (Critical -> 500 on fail)"]
    Comp --> SWOT["SWOTAgent (Non-Critical -> warning + fallback)"]
    SWOT --> MVP["MVPRecommendationAgent (Non-Critical -> warning + None)"]
    MVP --> GTM["GoToMarketStrategyAgent (Non-Critical -> warning + None)"]
    GTM --> DE["StrategicDecisionEngine (Deterministic <5ms)"]
    DE --> RA["ReportAgent (Verdict-Aligned Dossier + Missing Evidence)"]
    RA --> Cache["AdvisorService + _REPORT_CACHE"]
    Cache --> Adv["AdvisorAgent (Cached Context Follow-Up Q&A)"]
```

---

## 2. Detailed Agent & Engine Specifications

### 2.1 Idea Analysis Agent (`backend/app/agents/idea_agent.py`)
- **Purpose:** Transform raw unstructured founder text into clean commercial primitives.
- **Responsibilities:** Extract `startup_name`, `industry`, `problem`, `solution`, `target_users`, `business_model`, `value_proposition`, and `search_keywords` without inventing traction.
- **Inputs:** `raw_idea: str` (and optional `user_overrides` merged inside `ValidationOrchestrator._build_consolidated_idea`).
- **Outputs:** Normalized dictionary cached onto `PipelineContext.consolidated_idea`.
- **Dependencies:** `LLMService` (`IDEA_ANALYSIS_PROMPT`).
- **Failure Handling:** Critical stage — raises `OrchestrationError` (`400` if LLM unconfigured, `500` on invalid structure/runtime failure).
- **Interactions:** Seeds `SearchAgent` queries and frames buyer/revenue context for all downstream agents.

### 2.2 Market Search Agent (`backend/app/agents/search_agent.py`)
- **Purpose:** Retrieve live, multi-angle external market and competitor evidence via Tavily.
- **Responsibilities:** Generate 4 distinct queries (competitors, pricing/business model, market size/CAGR industry reports, adoption barriers), run them concurrently, filter spam domains, cap to 2 results per domain, and sort by descending relevance `score`.
- **Inputs:** `consolidated_idea` (`startup_name`, `industry`, `proposed_solution`/`problem_statement`, `target_customers`, `search_keywords`).
- **Outputs:** `list[dict]` snippets cached in `PipelineContext.search_results`.
- **Dependencies:** `TavilySearchService`, `extract_search_keywords`, `extract_domain`.
- **Failure Handling:** Critical stage — raises `400` (`TavilyConfigurationError`) or `502` on upstream search failure; per-query thread exceptions degrade cleanly while preserving remaining query results.
- **Interactions:** Supplies raw evidence to `MarketAgent`, `CompetitorAgent`, `ReportAgent`, `StrategicDecisionEngine`, and `AdvisorService`.

### 2.3 Market Analysis Agent (`backend/app/agents/market_agent.py`)
- **Purpose:** Quantify addressable market size, growth rate, competition density, and demand drivers strictly from retrieved snippets.
- **Responsibilities:** Synthesize `tam`, `sam`, `som`, `cagr`, `market_demand_score` (0–100), `competition_level`, `market_maturity`, `entry_barriers`, `trends`, `customer_segments`, and `source_urls`.
- **Inputs:** `consolidated_idea` + `search_results` (`select_diverse_evidence`).
- **Outputs:** Dict stored in `PipelineContext.market_analysis`.
- **Dependencies:** `LLMService` (`MARKET_ANALYSIS_PROMPT`), `select_diverse_evidence`.
- **Failure Handling:** Critical stage (`500` on invalid/missing required schema). Coerces malformed scores/indicators cleanly instead of crashing on string formatting quirks.
- **Interactions:** Feeds demand benchmarks & barriers into `CompetitorAgent`, `SWOTAgent`, `MVPRecommendationAgent`, `GoToMarketStrategyAgent`, and `DecisionEngine`.

### 2.4 Competitor Analysis Agent (`backend/app/agents/competitor_agent.py`)
- **Purpose:** Discover verified real competitors, infer strategic strengths/weaknesses, and map defensible gaps.
- **Responsibilities:** Extract `direct_competitors`, `indirect_competitors`, `market_gap`, `defensive_moats`, `recommendation`, `comparison_summary`; alias `competitors` cleanly from `direct_competitors` in Python without asking the LLM to emit duplicates; strip self-references (`filter_competitor_entries`).
- **Inputs:** `consolidated_idea` + `search_results` + `market_analysis`.
- **Outputs:** Dict stored in `PipelineContext.competitor_analysis`.
- **Dependencies:** `LLMService` (`COMPETITOR_ANALYSIS_PROMPT`), `select_diverse_evidence`, `filter_competitor_entries`.
- **Failure Handling:** Critical stage (`500` on non-dict LLM output; handles dict-wrapped snippet fallbacks cleanly).
- **Interactions:** Contrasts incumbent pricing and moats against SWOT risks, MVP differentiation, GTM positioning, and DecisionEngine competition checks.

### 2.5 SWOT & Risk Analysis Agent (`backend/app/agents/swot_agent.py`)
- **Purpose:** Synthesize non-overlapping internal/external strategic matrices and categorized risk mitigations.
- **Responsibilities:** Produce validated `SWOTRiskOutput` (`strengths`, `weaknesses`, `opportunities`, `threats`, `business_risks`, `technical_risks`, `market_risks`, `regulatory_risks`, `risk_severity`, `risk_mitigation_recommendations`, `overall_strategic_summary`).
- **Inputs:** `consolidated_idea` + summarized `market_analysis` + `competitor_analysis`.
- **Outputs:** `dict` saved in `PipelineContext.swot_analysis`.
- **Dependencies:** `LLMService` (`SWOT_RISK_ANALYSIS_PROMPT`), `summarize_market_context`, `summarize_competitor_context`.
- **Failure Handling:** Non-critical — `ValidationOrchestrator` logs warning and falls back to `ReportAgent`'s clean domain-grounded SWOT matrix if SWOT fails.
- **Interactions:** Guides `MVPRecommendationAgent` risk neutralization, `GoToMarketStrategyAgent` launch defense, and `DecisionEngine` risk/feasibility checks.

### 2.6 MVP Feature Recommendation Agent (`backend/app/agents/mvp_agent.py`)
- **Purpose:** Scope the smallest Version 1 feature set proving demand fastest.
- **Responsibilities:** Output `MVPRecommendationOutput` with effort-sorted MoSCoW buckets, automatic capping of `Must Have` scope (`<= 5` items, demoting overflow into `Should Have` with tagged reasoning), build phases, pragmatic tech stack, timeline, and validation metrics.
- **Inputs:** `consolidated_idea` + summarized `market`, `competitor`, and `swot` contexts.
- **Outputs:** `MVPRecommendationOutput` stored in `PipelineContext.mvp_recommendations`.
- **Dependencies:** `LLMService` (`MVP_RECOMMENDATION_PROMPT`).
- **Failure Handling:** Non-critical — skipped gracefully with warning if LLM call fails.
- **Interactions:** Aligns build scope and timeline with `GoToMarketStrategyAgent` and `DecisionEngine` feasibility/buyer checks.

### 2.7 Go-To-Market Strategy Agent (`backend/app/agents/gtm_agent.py`)
- **Purpose:** Build an early-stage, capital-efficient customer acquisition and launch playbook.
- **Responsibilities:** Output `GoToMarketStrategyOutput` covering 16 structured sections (Executive GTM summary, ICP, beachhead, segments, positioning without bracket placeholders, USP, pricing tiers anchored to incumbents, channels, marketing/sales motions, launch roadmap, First 100 plan, growth milestones, KPIs, launch risks, success metrics).
- **Inputs:** `consolidated_idea` + summarized `market`, `competitor`, `swot`, and `mvp` contexts.
- **Outputs:** `GoToMarketStrategyOutput` stored in `PipelineContext.gtm_strategy`.
- **Dependencies:** `LLMService` (`GTM_STRATEGY_PROMPT`), placeholder guardrails.
- **Failure Handling:** Non-critical — skipped gracefully with warning on error.
- **Interactions:** Validated against `MVPRecommendationOutput` timeline and ICP inside `DecisionEngine`.

### 2.8 Strategic Decision Engine (`backend/app/services/decision_engine.py`)
- **Purpose:** Deterministically audit cross-agent alignment and produce executive verdict & prioritization without extra LLM calls.
- **Responsibilities:** Execute 7 consistency checks, score 11 qualitative dimensions (`tier_level` 1–5), generate 4 ranked `PrioritizedDecisionItem` chains, build `InvestorIntelligence` and `FounderPlaybookBrief`, and calibrate the 7-factor Verdict (`Proceed` / `Proceed with Caution` / `Pivot / Refine Scope`).
- **Inputs:** All `PipelineContext` outputs (`idea`, `search_results`, `market`, `competitor`, `swot`, `mvp`, `gtm`).
- **Outputs:** `StrategicDecisionBrief` stored in `PipelineContext.strategic_decision`.
- **Failure Handling:** Wrapped in orchestrator try/except; logs warning and continues cleanly if unexpected error occurs.

### 2.9 Report Synthesis Agent (`backend/app/agents/report_agent.py`)
- **Purpose:** Compile the final consulting dossier reconciling upstream agents, decision verdict, sources, and missing evidence.
- **Responsibilities:** Merge & deduplicate SWOT + Market `opportunities` and `risks`, compute evidence-grounded scores, attach `source_urls`, `evidence_note`, `missing_evidence`, `uncertainty_note`, `risk_analysis`, `action_roadmap`, `report_outline`, and ensure `executive_summary` & `final_conclusion` align strictly with `StrategicDecisionEngine` verdicts and sparse-evidence confidence (`"Limited"` / `"Low"`).
- **Inputs:** `extracted_idea`, `search_snippets`, `market_data`, `competitor_data`, `swot_data`, `mvp_data`, `gtm_data`, `strategic_decision`.
- **Outputs:** Unified dictionary mapped to `IdeaValidationResponse`.

### 2.10 Conversational Advisor (`backend/app/agents/advisor_agent.py` + `advisor_service.py`)
- **Purpose:** Provide interactive founder Q&A grounded strictly in cached `PipelineContext` without re-running Tavily or upstream pipeline stages.
- **Responsibilities:** Challenge optimistic assumptions via `Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence`, structure responses around trade-offs, alternatives, failure modes, and validation experiments, and maintain LRU conversation history (`200` sessions max, `24` messages per session) with automatic `report_context` re-hydration after server restarts.
- **Failure Handling:** Raises `AdvisorSessionNotFoundError` (`404`) only if neither session cache nor fallback `report_context` exists; enforces clean `400`/`422`/`500` envelopes.
