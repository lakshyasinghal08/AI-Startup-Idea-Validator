# Strategic Decision Engine Reference (`backend/app/services/decision_engine.py`)

**Purpose:** Provides a deterministic (`< 5 ms`, zero extra LLM/Tavily calls) strategic oversight layer that audits cross-agent alignment, builds a qualitative 11-factor Business Scorecard, ranks prioritized decisions, and calibrates the final startup verdict.

---

## 1. Decision Synthesis Pipeline Diagram

```mermaid
flowchart TD
    Ctx["PipelineContext\n(Idea, Search, Market, Competitor, SWOT, MVP, GTM)"] --> Ev["1. Assess Evidence Quality\n(unique_domain_count, quant metrics, competitors)"]
    Ev --> Cons["2. Run 7 Cross-Agent Contradiction Checks\n(ConsistencyReport)"]
    Cons --> Score["3. Build 11-Factor Qualitative Scorecard\n(tiers 1..5 -> Low .. High)"]
    Score --> Rank["4. Build 4 Ranked Prioritized Decisions\n(P0 Critical / P1 High + Evidence/Impact/Risk/Confidence)"]
    Rank --> Briefs["5. Build Investor Diligence & Founder Playbook"]
    Briefs --> Verdict{"6. 7-Factor Verdict Gate"}

    Verdict -->|"high_conflicts > 0 OR\n(opp <= 2 & diff <= 2) OR\nsevere_risk_squeeze"| Pivot["Pivot / Refine Scope\n(Modify idea / high execution risk)"]
    Verdict -->|"opp >= 4 & diff >= 4 & mvp >= 4\n& exec_complexity <= 3 & risk <= 3\n& evidence == High & is_consistent"| Go["Proceed\n(Pilot-ready)"]
    Verdict -->|"Otherwise"| Caution["Proceed with Caution\n(Proceed with validation)"]
```

---

## 2. Qualitative Business Scorecard (11 Dimensions)

Ratings map deterministically from `tier_level` `1..5` (`1 = Low`, `2 = Low-Moderate`, `3 = Moderate`, `4 = Moderate-High`, `5 = High`):
1. **Opportunity Score** — combines `market_demand_score` (`>=84`, `>=72`) with presence of an unaddressed `market_gap`.
2. **Market Attractiveness** — combines demand score and `"Growing"` category maturity with CAGR drivers.
3. **Competition Intensity** — evaluates `competition_level` and count of verified direct competitors.
4. **Execution Complexity** — weighs high-effort MVP features (`>=2`), technical risks, and regulatory obligations (`>=2`).
5. **Innovation** — assesses workflow automation depth relative to legacy alternatives.
6. **Differentiation** — evaluates concrete moat count (`>=2`) and competitor wedge clarity.
7. **Scalability** — checks SaaS / Subscription / API / Marketplace margin leverage alongside execution complexity.
8. **Investment Readiness** — checks Opportunity (`>=4`), Differentiation (`>=4`), Scalability (`>=4`), and non-Limited evidence depth.
9. **Go-To-Market Readiness** — checks presence of `first_100_customers_strategy` and concrete acquisition channels.
10. **Launch Readiness (MVP Feasibility)** — checks scoped `must_have_features`, timeline clarity, and `success_criteria`.
11. **Risk Level** — integrates Execution Complexity, Competition Intensity, entry barriers, and Limited evidence risk.

---

## 3. All 7 Cross-Agent Contradiction Rules (`_run_consistency_checks`)

| Rule | Trigger Condition | Severity | Guided Resolution |
| :--- | :--- | :---: | :--- |
| **1. Market vs SWOT Opportunities** | `demand_score >= 82` but `swot.opportunities` is empty | `Moderate` | Treat MarketAgent trends/opportunities as primary tailwinds until buyer validation. |
| **2. Competition Intensity vs Moats** | `competition_level` is High/Intense with `0` defined moats | `High` | Narrow MVP to a defensible vertical workflow wedge with compounding data. |
| **3. MVP Scope vs GTM Buyer** | `_classify_buyer_tier` classifies MVP (`enterprise`) differently from GTM ICP (`consumer`), or vice versa | `High` | Re-align v1 complexity and sales motion to match one buyer tier before coding. |
| **4. MVP Build vs GTM Timing** | GTM public launch finishes `> 2` weeks earlier than MVP build timeline | `Moderate` | Anchor GTM rollout after `mvp_weeks` and run waitlist/discovery in parallel. |
| **5. Business Model vs Pricing** | Core concept specifies `B2B` while GTM proposes perpetual `Freemium` without trials/pilots | `Low` | Time-box free usage to a 14-day B2B trial or paid pilot. |
| **6. Market Opportunity vs Execution Feasibility** | `demand_score >= 80` paired with `>= 2` high-effort features, `>= 2` technical risks, or `>= 2` regulatory risks | `Moderate` | De-risk feasibility first via a concierge/smoke-test pilot before complex integrations. |
| **7. Evidence Coverage Calibration** | Live web search returned `Limited` coverage (`< 2` domains) | `Moderate` | Treat market sizing/pricing as directional and run 10–15 buyer interviews first. |

---

## 4. Verdict Calibration Examples
- **`Proceed` Example (*ClinicTriage AI*):** High demand (`88`), clear SMB gap vs Phreesia (`$149/mo` vs `$350/mo`), Low-effort SMS MVP (`6 weeks`), `High` evidence across `4+` domains, `0` conflicts -> `Proceed`.
- **`Proceed with Caution` Example (*Early Concept with Sparse Search*):** Strong gap hypothesis, `Limited` live web sources (`1` domain) -> triggers Rule #7 (`conflicts=1`), routes verdict to `"Proceed with Caution"` (`"Proceed with validation"` rationale).
- **`Pivot / Refine Scope` Example (*MedDeviceOps / MisalignedApp*):** High Opportunity (`88`), yet `High` competition (`4` EHR incumbents), `2` high-effort HL7/FDA MVP features, dual HIPAA/FDA risks, or High-severity buyer mismatch -> routes verdict to `"Pivot / Refine Scope"` (`"Modify idea / high execution risk"`).
