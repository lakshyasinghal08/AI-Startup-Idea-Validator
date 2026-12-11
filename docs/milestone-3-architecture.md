# Milestone 3 Architecture & Integration Blueprint

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Baseline:** Milestone 2 Stable Release (FastAPI + React 19 + Groq LPU + Tavily Search + `ValidationOrchestrator`)  
**Status:** Architecture Specification & Backward-Compatible Contract Preparation

---

## 1. Milestone 2 Baseline Analysis

In Milestone 2, `POST /api/v1/idea/validate` delegates sequential coordination to `pipeline_orchestrator` (`ValidationOrchestrator` in `backend/app/agents/orchestrator.py`):

1. **`IdeaAgent`** (`backend/app/agents/idea_agent.py`): Extracts structured attributes (`startup_name`, `industry`, `problem_statement`, `proposed_solution`, `target_customers`, `business_model`, `value_proposition`) from raw input.
2. **`SearchAgent`** (`backend/app/agents/search_agent.py`): Executes 3 concurrent Tavily search queries returning up to 15 deduplicated snippets.
3. **`MarketAgent`** (`backend/app/agents/market_agent.py`): Evaluates TAM, SAM, SOM, CAGR, customer segments, demand drivers, and trends.
4. **`CompetitorAgent`** (`backend/app/agents/competitor_agent.py`): Discovers real competitors, pricing, strengths, weaknesses, market gaps, and defensive moats grounded in Tavily + Market context.
5. **Post-Orchestration Enrichment (`idea.py`)**: Calls existing `swot_agent.execute(...)` and `report_agent.compile_report(...)` to construct `ApiResponse[IdeaValidationResponse]`.

---

## 2. Target System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client ["Frontend Layer (React 19 + Vite on Vercel)"]
        UI["Validator Dashboard & ReportView"]
        Chat["Future M3: Conversational Advisor Drawer"]
    end

    subgraph API ["FastAPI Gateway Layer (Render)"]
        ValidateEP["POST /api/v1/idea/validate"]
        ChatEP["Planned M3: POST /api/v1/idea/{id}/advise"]
    end

    subgraph M2 ["Milestone 2 Core Orchestration (Critical Path)"]
        Orch["ValidationOrchestrator (PipelineContext)"]
        IdeaA["1. Idea Agent (Groq)"]
        SearchA["2. Search Agent (Tavily)"]
        MarketA["3. Market Agent (Groq)"]
        CompA["4. Competitor Agent (Groq)"]
    end

    subgraph M3 ["Milestone 3 Registered Stages (Non-Blocking / Extensible)"]
        SWOTA["5. SWOT & Risk Analysis Agent"]
        MVPA["6. MVP Feature Recommendation Agent"]
        GTMA["7. Go-To-Market Strategy Agent"]
        ReportS["Report Compiler -> IdeaValidationResponse"]
        AdvisorA["8. Conversational Advisor (Follow-up Q&A)"]
    end

    UI --> ValidateEP --> Orch
    Orch --> IdeaA --> SearchA --> MarketA --> CompA
    CompA --> SWOTA --> MVPA --> GTMA --> ReportS --> UI
    UI --> Chat --> ChatEP --> AdvisorA
    ReportS -. "Full Dossier Context" .-> AdvisorA
```

---

## 3. Updated Sequential Pipeline & Data Flow

```text
User Startup Idea (raw_idea)
  │
  ▼  [Critical]
1. Idea Agent ───────────────────────► PipelineContext.consolidated_idea
  │
  ▼  [Critical]
2. Search Agent (Tavily) ────────────► PipelineContext.search_results (executed ONCE)
  │
  ▼  [Critical]
3. Market Agent ─────────────────────► PipelineContext.market_analysis
  │
  ▼  [Critical]
4. Competitor Agent ─────────────────► PipelineContext.competitor_analysis
  │
  ▼  [M3 Stage - Graceful Fallback]
5. SWOT & Risk Analysis Agent ───────► PipelineContext.swot_analysis
  │
  ▼  [M3 Stage - Graceful Fallback]
6. MVP Feature Recommendation Agent ─► PipelineContext.mvp_recommendations
  │
  ▼  [M3 Stage - Graceful Fallback]
7. Go-To-Market Strategy Agent ──────► PipelineContext.gtm_strategy
  │
  ▼
8. Report Assembly + Advisor Context ► PipelineContext.advisor_context
  │                                    ApiResponse[IdeaValidationResponse]
  ▼
Conversational Advisor (On-Demand Follow-up Turns Using Cached Full Context)
```

---

## 4. Agent Dependency Matrix

| Agent | Upstream Dependencies | External APIs Used | Re-runs Upstream Search/LLM? |
| :--- | :--- | :--- | :---: |
| **5. SWOT & Risk Analysis Agent** | `consolidated_idea`, `market_analysis`, `competitor_analysis` | Groq (`LLMService`) | ❌ No |
| **6. MVP Feature Recommendation Agent** | `consolidated_idea`, `market_analysis`, `competitor_analysis`, `swot_analysis` | Groq (`LLMService`) | ❌ No |
| **7. Go-To-Market Strategy Agent** | `consolidated_idea`, `market_analysis`, `competitor_analysis`, `swot_analysis`, `mvp_recommendations` | Groq (`LLMService`) | ❌ No |
| **8. Conversational Advisor** | Complete `PipelineContext` / serialized `IdeaValidationResponse` + user `question` & `history` | Groq (`LLMService`) | ❌ No (uses cached report context) |

---

## 5. Context Flow Rules

1. **Single-Pass Shared State (`PipelineContext`):** `ValidationOrchestrator` stores `consolidated_idea`, `search_results`, `market_analysis`, and `competitor_analysis` in `PipelineContext`.
2. **Zero Duplicate Search/LLM Calls:** Milestone 3 agents read directly from `PipelineContext` slots (`swot_analysis`, `mvp_recommendations`, `gtm_strategy`, `advisor_context`). `SearchAgent`, `MarketAgent`, and `CompetitorAgent` are never re-executed downstream.
3. **Stateful Grounding for Conversational Advisor:** Upon completion of validation, a summarized context payload (`advisor_context`) is built without extra API cost, enabling instant follow-up Q&A grounded exclusively in the venture's validated evidence.

---

## 6. Agent Input/Output Contracts (Defined in `backend/app/schemas/idea_schema.py`)

### 6.1 SWOT & Risk Analysis Agent
- **Purpose:** Upgrade heuristic SWOT generation into LLM-synthesized, evidence-backed 4-quadrant analysis paired with prioritized risk severity and mitigation controls.
- **Inputs:** `consolidated_idea`, `market_analysis`, `competitor_analysis`.
- **Output Schema (`SWOTRiskOutput`):**
  - `strengths: list[str]`
  - `weaknesses: list[str]`
  - `opportunities: list[str]`
  - `threats: list[str]`
  - `key_risks: list[dict[str, str]]` (`risk`, `severity`, `mitigation`)
  - `mitigation_strategies: list[str]`
- **Error Behavior:** Non-critical (`critical=False`). On LLM failure, falls back to rule-based SWOT summary and logs a warning to `context.warnings`.

### 6.2 MVP Feature Recommendation Agent
- **Purpose:** Prioritize initial product scope (`P0`–`P2`) against competitor gaps and target-user pain points so founders avoid over-building.
- **Inputs:** `consolidated_idea`, `market_analysis`, `competitor_analysis`, `swot_analysis`.
- **Output Schema (`MVPRecommendationOutput`):**
  - `core_value_loop: str`
  - `must_have_features: list[MVPFeatureItem]` (`name`, `priority`, `user_value`, `implementation_effort`)
  - `deferred_features: list[str]`
  - `recommended_tech_stack: list[str]`
  - `estimated_mvp_timeline_weeks: int | None`
  - `validation_metrics: list[str]`
- **Error Behavior:** Non-critical (`critical=False`). Returns `None` into `IdeaValidationResponse.mvp_recommendations` on failure while preserving rest of report.

### 6.3 Go-To-Market Strategy Agent
- **Purpose:** Formulate actionable beachhead targeting, acquisition channels, pricing tiers, and phased launch KPIs tailored to market dynamics.
- **Inputs:** `consolidated_idea`, `market_analysis`, `competitor_analysis`, `swot_analysis`, `mvp_recommendations`.
- **Output Schema (`GoToMarketStrategyOutput`):**
  - `beachhead_segment: str`
  - `positioning_statement: str`
  - `acquisition_channels: list[dict[str, str]]`
  - `pricing_strategy: str`
  - `launch_phases: list[dict[str, Any]]`
  - `key_kpis: list[str]`
- **Error Behavior:** Non-critical (`critical=False`). Returns `None` into `IdeaValidationResponse.gtm_strategy` on failure without failing the validation request.

### 6.4 Conversational Advisor
- **Purpose:** Answer founder follow-up questions (e.g., *"How should I price my campus pilot?"*) grounded strictly in the generated validation dossier.
- **Inputs:** Serialized report / `PipelineContext` + `user_message: str` + optional `conversation_history: list[dict[str, str]]`.
- **Output Schema (`ConversationalAdvisorOutput`):**
  - `answer: str`
  - `referenced_sections: list[str]`
  - `actionable_next_steps: list[str]`
  - `follow_up_prompts: list[str]`
- **Error Behavior:** Returns HTTP `503`/`502` or clean JSON error envelope (`ApiResponse(success=False, ...)`) if upstream LLM fails on the interactive chat endpoint; never affects initial validation.

---

## 7. Backward-Compatible Response Structure (`IdeaValidationResponse`)

All Milestone 1 & Milestone 2 fields remain unchanged. Milestone 3 adds strictly optional (`default=None`) extension fields:

```json
{
  "success": true,
  "data": {
    "id": "idea_abc123",
    "title": "InterviewPrepAI",
    "status": "completed",
    "...existing Milestone 1/2 fields unchanged...": "...",
    "mvp_recommendations": null,
    "gtm_strategy": null,
    "advisor_context": null
  }
}
```

---

## 8. Orchestration Integration Plan (`ValidationOrchestrator`)

No rewrite of `ValidationOrchestrator` is required. Milestone 3 agents plug directly into the existing stage registry added in Milestone 2:

```python
orchestrator.register_stage("SWOT & Risk Agent", run_swot_stage, critical=False)
orchestrator.register_stage("MVP Recommendation Agent", run_mvp_stage, critical=False)
orchestrator.register_stage("Go-To-Market Agent", run_gtm_stage, critical=False)
```

1. Stages 1–4 (`Idea Agent`, `Search Agent`, `Market Agent`, `Competitor Agent`) remain `critical=True`.
2. Stages 5–7 run sequentially via `_extra_stages` with `critical=False` so any transient failure logs a warning, appends to `PipelineContext.warnings`, records stage latency, and degrades gracefully without returning HTTP 500.
3. `Conversational Advisor` runs on demand via a future chat endpoint reading cached validation context, not blocking initial validation latency.

---

## 9. Structured Logging Specification

Every Milestone 3 agent follows the existing `[Orchestrator]` and `[<AgentName>]` log conventions (`app/core/logging.py`):

- `[Orchestrator] <Agent Name> Started`
- `[<AgentName>] Executing reasoning for '<startup_name>'`
- `[Orchestrator] <Agent Name> Completed (duration=<X.XX>s)`
- `[Orchestrator] Non-critical stage '<Agent Name>' failed after <X.XX>s (<reason>); continuing pipeline.`
- `[Orchestrator] Pipeline Completed (total_duration=<X.XX>s)`

---

## 10. Testing Strategy for Milestone 3

1. **Unit Tests (Per Agent):** Dedicated suites (`test_swot_risk_agent.py`, `test_mvp_agent.py`, `test_gtm_agent.py`, `test_advisor_agent.py`) mocking `LLMService.generate_structured_json_sync` to validate Pydantic contract adherence and context injection without live API calls.
2. **Orchestration Integration Tests:** Extend `backend/tests/test_orchestrator.py` verifying sequential execution of all 7 validation stages, zero duplicate calls to `SearchAgent`/`MarketAgent`/`CompetitorAgent`, and graceful continuation when any non-critical Milestone 3 agent raises an exception.
3. **API & Schema Regression Tests:** Verify `POST /api/v1/idea/validate` returns valid `IdeaValidationResponse` both when Milestone 3 fields are `None` (Milestone 2 compatibility) and when populated.
4. **Live End-to-End Staging Smoke Tests:** Run diverse cross-industry prompts against Render staging after Milestone 3 implementation and verify latency stays within client timeout tolerances.
