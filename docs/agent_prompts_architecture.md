# Multi-Agent Prompt Architecture & Specialization Specification

## 1. Architecture Shift: Minimal Global Guardrails + Specialized Agents

Previously, prompts shared a broad `MASTER_SYSTEM_ROLE` persona, and several helper prompts lived inline inside services (`IdeaAgent.evaluate()`, `LLMService.synthesize_consulting_report()`).

The refactored architecture in [`backend/app/prompt.py`](../backend/app/prompt.py) enforces two clean layers:

1. **`GLOBAL_CORE_RULES` (Minimal Shared Guardrail Layer):**
   Contains strictly five global invariants (retained under `MASTER_SYSTEM_ROLE` alias for backward compatibility):
   - Never hallucinate company names, competitors, traction, pricing, or market stats.
   - Never fabricate data; ground exclusively in inputs, upstream context, or retrieved evidence.
   - Explain uncertainty transparently (`"Insufficient evidence — requires validation"`).
   - Stay concise and forbid generic AI clichés.
   - Apply evidence-first reasoning (`Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence`).
2. **Independent Agent-Specific System Prompts (`AGENT_PROMPT_REGISTRY`):**
   Every agent runs with an independent persona, exclusive domain scope, non-overlapping responsibilities, and all 11 specification sections (`Purpose`, `Responsibilities`, `Inputs`, `Expected Outputs`, `Reasoning Framework`, `Evidence Rules`, `Business Rules`, `Failure Handling`, `Confidence Rules`, `Formatting Rules`, `Tone of Voice`).

---

## 2. Prompt Matrix & Non-Overlap Boundaries

| Agent Prompt | Persona | Exclusive Domain Scope | Excluded Overlap |
| :--- | :--- | :--- | :--- |
| `IDEA_ANALYSIS_PROMPT` | Idea Intake & Structural Framing Analyst | Extracts clean venture primitives (`startup_name`, `industry`, `problem`, `solution`, `target_users`, `business_model`, `search_keywords`) | No scoring, market sizing, or competitor naming |
| `IDEA_EVALUATION_PROMPT` | Critical Venture Diagnostic Grader | Scores internal problem-solution fit pre-search across 5 diagnostic axes (0–100) | No fabricated external CAGR or market claims |
| `SEARCH_AGENT_PROMPT` | Live Intelligence Acquisition Specialist | Generates 4 distinct Tavily queries, removes spam/aggregates, enforces domain diversity | No SWOT, MVP scoping, or GTM channel advice |
| `MARKET_ANALYSIS_PROMPT` | Principal Market Economist | Evaluates TAM/SAM/SOM/CAGR, demand strength, timing inflection, maturity, and entry barriers | No competitor feature scorecards, MVP backlogs, or GTM plans |
| `COMPETITOR_ANALYSIS_PROMPT` | Principal Competitive Intelligence Analyst | Maps real direct & indirect competitors, pricing contrast, strengths/weaknesses, and `market_gap` | No macro sizing or technical stack selection |
| `SWOT_RISK_ANALYSIS_PROMPT` | Principal Venture Risk Officer | Produces non-duplicative SWOT quadrants, categorized risks (`business`, `technical`, `market`, `regulatory`), and mitigations | No MVP specs or marketing channels |
| `MVP_RECOMMENDATION_PROMPT` | Startup CTO & Lean Product Architect | Scopes MoSCoW v1 priorities, build timeline, stack choices, and pass/fail validation gates | No GTM pricing tiers or macro market stats |
| `GTM_STRATEGY_PROMPT` | Capital-Efficient Pre-Seed GTM Strategist | Designs beachhead, ICP, positioning, pricing tiers, channels, first-100 playbook, and unit economics KPIs | No technical architecture or SWOT matrices |
| `DECISION_ENGINE_PROMPT` | Investment Committee Adjudicator | Runs cross-stage conflict checks, 11-dimension qualitative scorecard, verdict (`Proceed` / `Caution` / `Pivot`) | Never runs market research or calls external search |
| `REPORT_GENERATION_PROMPT` | Principal Editorial Partner | Compiles unified 16-section consulting dossier without raw snippets or contradictions | Never introduces unverified numbers or duplicate actions |
| `CONVERSATIONAL_ADVISOR_PROMPT` | Senior Venture Partner & Mentor | Cache-only post-report mentoring: challenges assumptions, proposes experiment, MVP cut, and interview script | Never reruns web search or upstream agents; never summarizes passively |

---

## 3. Tavily 6-Step Intelligence Transformation

Raw search results are processed by `transform_tavily_evidence()` in [`backend/app/utils/validation.py`](../backend/app/utils/validation.py) and `buildEvidenceCardsData()` in [`frontend/src/utils/intelligenceTransform.js`](../frontend/src/utils/intelligenceTransform.js) using:

`Finding -> Interpretation -> Business Meaning -> Recommendation -> Evidence -> Confidence`

- **`MarketAgent`** consumes `INTERPRETED MARKET SIGNALS` rather than unfiltered multi-sentence snippets.
- **`ReportAgent`** synthesizes `market_research` with explicit Interpretation, Business Meaning, Recommendation (*What should the founder do next?*), Evidence domain, and Confidence tier instead of quoting raw snippets verbatim.
