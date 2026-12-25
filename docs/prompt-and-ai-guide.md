# AI Systems & Prompt Engineering Guide (`backend/app/prompt.py`)

**Scope:** System prompts, reasoning flows, M4.4 token/query optimizations, evidence grounding, and anti-hallucination controls.

---

## 1. Master System Role & Reasoning Architecture

Every analytical prompt in [`prompt.py`](../backend/app/prompt.py) inherits the operating discipline of `MASTER_SYSTEM_ROLE`:
1. **Mandatory 6-Step Reasoning Chain:** `Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence` — recommendations must explain what data supports them, why the logic holds, what assumption must hold true, what could go wrong, and confidence strength.
2. **Zero Fabrication:** Strict prohibition against inventing competitors, CAGR statistics, funding rounds, customer counts, pricing tiers, or product bugs/outages.
3. **Explicit Uncertainty Phrases:** Missing metrics must be declared explicitly as `"Insufficient evidence — requires validation"`, `"Insufficient public data — requires primary validation"`, or `"Not available from current search results — requires validation."`.
4. **Executive Density:** Zero hype adjectives or restating the user's raw prompt.
5. **Strict JSON Output + Recovery:** `LLMService` repairs truncated JSON safely via stack-aware `_close_truncated_json` and cascades backup Groq models on `429` rate limits.

---

## 2. Prompt Directory & Responsibilities

| Prompt Constant | Consumer Agent | Core Responsibility & Safeguards |
| :--- | :--- | :--- |
| `IDEA_ANALYSIS_PROMPT` | `IdeaAgent` | Extracts `startup_name`, `industry`, `problem`, `solution`, `target_users`, `business_model`, `value_proposition`, and 3–5 domain-specific `search_keywords` without inventing traction. |
| `MARKET_ANALYSIS_PROMPT` | `MarketAgent` | Calibrates `market_demand_score` (`0–100`), quantifies TAM/SAM/SOM/CAGR *only* when cited in Tavily snippets, maps `competition_level`, `market_maturity`, and `entry_barriers`, and lists verified `source_urls`. |
| `COMPETITOR_ANALYSIS_PROMPT` | `CompetitorAgent` | Cross-references live evidence, bans listing the user's own startup as a rival, infers *strategic* strengths/weaknesses from observed pricing/scope (never fake scandals/bugs), and maps `market_gap` + `defensive_moats`. |
| `SWOT_RISK_ANALYSIS_PROMPT` | `SWOTAgent` | Challenges upstream claims across non-overlapping Strengths, Weaknesses, Opportunities, Threats, plus separated `business_risks`, `technical_risks`, `market_risks`, `regulatory_risks`, and mitigations. |
| `MVP_RECOMMENDATION_PROMPT` | `MVPRecommendationAgent` | Scopes minimal Version 1 proving riskiest assumptions first (`Must Have` <= 5 items sorted by lowest effort), quarantines enterprise bloat into `wont_have_features`, and matches ICP buyer scope. |
| `GTM_STRATEGY_PROMPT` | `GoToMarketStrategyAgent` | Generates 16 concise launch blocks aligned with MVP timeline and competitor price anchors; strictly forbids template placeholders like `[Startup]` or `[Competitor]`. |
| `CONVERSATIONAL_ADVISOR_PROMPT` | `AdvisorAgent` | Acts as a **Strategic Challenger** answering strictly from `CACHED VALIDATION CONTEXT`; structures advice around **Decision Trade-Offs**, **Alternative Strategies**, **Risks & Failure Modes**, and **Validation Questions/Experiments**. |

---

## 3. M4.4 Search, Token & Anti-Hallucination Optimizations

1. **Duplicate Schema Removal (`COMPETITOR_ANALYSIS_PROMPT`):** Eliminated redundant `"competitors"` and item-level `"source_urls"` arrays from the LLM completion schema (~35% completion-token reduction; `CompetitorAgent` derives `competitors` deterministically in Python).
2. **Domain-Adaptive 4-Query Search (`search_agent.py`):**
   - Competitors & alternatives comparison
   - Pricing tiers, plans & business model cost (works across SaaS, Marketplaces, FinTech, and Hardware)
   - Market size, CAGR & industry report trends
   - Buyer adoption challenges & entry barriers
3. **Spam Domain Filtering & Relevance Ranking (`validation.py`, `search_agent.py`):** Blocks social & job-board SEO noise (`pinterest`, `quora`, `facebook`, `instagram`, `tiktok`, `youtube`, `indeed`, `glassdoor`, `ziprecruiter`, `linkedin`), enforces `max_per_domain=2`, and sorts deduplicated results by descending relevance `score`.
4. **Upstream Digest Summarization (`utils/helpers.py`):** Bounds summarized Market, Competitor, SWOT, MVP, and GTM digests to preserve reasoning context cleanly under Groq's rolling `8,000 TPM` free-tier cap.
5. **Deterministic Evidence Verification (`ReportAgent` & `validation.py`):** Computes `evidence_confidence` (`High` / `Moderate` / `Limited`), emits `source_urls`, `evidence_note`, `missing_evidence`, and `uncertainty_note`, and aligns `executive_summary` & `final_conclusion` so sparse-evidence reports never overclaim.
