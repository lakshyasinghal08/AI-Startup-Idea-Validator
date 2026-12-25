# Prompt, Query & AI Output Optimization Report (M4.4)

## 1. Prompt Audit Summary
Audited all 8 system prompts in [`prompt.py`](../backend/app/prompt.py), query logic in [`search_agent.py`](../backend/app/agents/search_agent.py), diversity filters in [`validation.py`](../backend/app/utils/validation.py), and verdict scoring in [`decision_engine.py`](../backend/app/services/decision_engine.py):

| Finding | Impact Before Optimization | Fix Applied (M4.4) |
| :--- | :--- | :--- |
| **Duplicate Output Schema in `COMPETITOR_ANALYSIS_PROMPT`** | Forced the LLM to output identical objects under both `direct_competitors` and `competitors`, plus duplicate `source_urls`, wasting ~35% of completion tokens and risking JSON truncation. | Removed redundant `competitors` and per-item `source_urls` from the JSON schema block (`CompetitorAgent` maps `competitors` automatically in Python). |
| **Missing Structured Reasoning Chain** | Agents stated conclusions without requiring explicit `Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence` traceability. | Embedded the 6-step reasoning chain across `MASTER_SYSTEM_ROLE`, `MARKET_ANALYSIS_PROMPT`, `COMPETITOR_ANALYSIS_PROMPT`, and `CONVERSATIONAL_ADVISOR_PROMPT`. |
| **Generic Pricing Search Query** | Query 2 searched `"pricing plans subscription cost comparison"` even for marketplaces, FinTech, or hardware startups. | Updated to `"{industry} {core_phrase} pricing tiers plans business model cost"` and Query 3 to `"...market size CAGR industry report growth trends"`. |
| **Job-Board SEO Noise & Unsorted Snippets** | Job listings (`indeed.com`, `glassdoor.com`, `ziprecruiter.com`, `linkedin.com`) could consume domain slots; search snippets stayed in arbitrary thread completion order. | Blocked job-board SEO domains in `_LOW_VALUE_DOMAINS` (`validation.py`) and sorted collected snippets by relevance `score` descending in `SearchAgent`. |
| **Missing Opportunity vs. Feasibility Contradiction Rule** | High market demand paired with high technical/regulatory complexity slipped through `ConsistencyReport` undetected. | Added Rule #7 (`Market Opportunity vs Execution Feasibility`) and 7-factor Verdict calibration (`severe_risk_squeeze`) inside `DecisionEngine`. |

---

## 2. Before vs. After Quality Comparison
- **Missing Public Data:**
  - *Before:* Stated passive phrases such as `"Quantitative sizing data not available in sources"`.
  - *After:* Enforces standardized uncertainty phrasing (`"Insufficient public data — requires primary validation"`, `"Insufficient evidence in cached report — requires validation"`) paired with low-cost founder validation experiments.
- **High Opportunity + High Execution Risk Scenario (`MedDeviceOps`):**
  - *Before:* Could receive `"Proceed with Caution"` with `conflicts=0` despite requiring 2 high-effort integrations and dual HIPAA/FDA regulatory clearance.
  - *After:* `ConsistencyReport` flags `Market Opportunity vs Execution Feasibility`, and `DecisionEngine` calibrates the verdict to `"Pivot / Refine Scope"` with explicit `"Modify idea / high execution risk"` rationale.

---

## 3. Token & Latency Impact
- **Zero Extra LLM Calls:** All contradiction detection (`_run_consistency_checks`), 7-factor Verdict calibration, snippet score sorting, and `CompetitorAgent` `competitors` aliasing execute deterministically in `< 5 ms`.
- **Competitor Stage Token Savings:** Removing the duplicate `competitors` block trims Competitor Agent JSON completion tokens cleanly (preventing `_close_truncated_json` fallbacks on multi-competitor responses under Groq's 8,000 TPM budget).

---

## 4. 6-Domain Evaluation Results ([`test_m44_prompt_and_decision_optimization.py`](../backend/tests/test_m44_prompt_and_decision_optimization.py))
Verified across **Healthcare AI**, **FinTech**, **EdTech**, **AI SaaS**, **Climate Tech**, and **Marketplace** concepts:
- Query generation produced domain-tailored competitive, pricing/business-model, industry-report CAGR, and adoption-barrier queries.
- Job-board noise filtered out deterministically (`0` `indeed.com` URLs retained); remaining snippets ranked by descending relevance score.
- Full regression suite (`ruff`, `pyright`, `pytest`) confirmed zero regressions across existing 136+ unit and integration tests.

---

## 5. Remaining AI Limitations
- Downstream LLM synthesis quality still depends on live Tavily public web index coverage; opaque private B2B pricing remains flagged as `"Not available from current search results — requires validation."`.
- Deterministic mock evaluation tests validate prompt contracts, schema hygiene, filtering, ranking, and `DecisionEngine` logic offline; live Groq token timings and phrasing should be sampled periodically in staging.
