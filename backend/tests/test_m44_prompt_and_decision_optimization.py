"""
M4.4 Prompt, Query, Anti-Hallucination & Verdict Optimization Tests
==================================================================
Verifies:
- Explicit 6-step reasoning chain & uncertainty labels across system prompts
- Token optimization (redundant 'competitors' schema omitted from COMPETITOR_ANALYSIS_PROMPT while CompetitorAgent preserves output parity)
- Domain-adapted SearchAgent query generation across 6 verticals, job-board SEO filtering, and score-sorted relevance
- DecisionEngine Rule #7 ('Market Opportunity vs Execution Feasibility') & 7-factor Verdict calibration
"""

from unittest.mock import MagicMock

import pytest

from app.agents.search_agent import SearchAgent
from app.prompt import (
    COMPETITOR_ANALYSIS_PROMPT,
    CONVERSATIONAL_ADVISOR_PROMPT,
    MARKET_ANALYSIS_PROMPT,
    MASTER_SYSTEM_ROLE,
)
from app.services.decision_engine import StrategicDecisionEngine
from app.utils.validation import select_diverse_evidence

SIX_EVAL_DOMAINS = [
    ("Healthcare AI", "ClinicTriage AI", "Outpatient clinics lose 90 min daily on manual symptom intake", "Independent medical clinics"),
    ("FinTech", "TreasuryPulse", "Multi-bank FX hedging and cash flow forecasting", "Mid-market SMB CFOs"),
    ("EdTech", "SkillPath Interview", "AI technical and vocal interview coaching with rubric scoring", "Computer science seniors"),
    ("AI SaaS", "PromptGuard Ops", "Low-latency LLM hallucination telemetry and PII redaction proxy", "AI engineering teams"),
    ("Climate Tech", "GridFlex AI", "Commercial HVAC battery peak-shaving utility demand reduction", "Commercial building managers"),
    ("Marketplace", "ChargeMesh Exchange", "Peer-to-peer commercial EV depot charger booking marketplace", "Fleet operators and site hosts"),
]


def test_prompts_enforce_reasoning_chain_uncertainty_and_token_trimming():
    """Prompts enforce Evidence->Analysis->Reasoning->Recommendation->Risk->Confidence without duplicate schema blocks."""
    assert "Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence" in MASTER_SYSTEM_ROLE
    assert "Insufficient evidence" in MASTER_SYSTEM_ROLE
    assert "Insufficient public data" in MARKET_ANALYSIS_PROMPT
    assert "Insufficient evidence in cached report" in CONVERSATIONAL_ADVISOR_PROMPT

    # Redundant duplicate array removed from Competitor prompt output schema to trim output tokens
    schema_tail = COMPETITOR_ANALYSIS_PROMPT.split("JSON OUTPUT STRUCTURE", maxsplit=1)[1]
    assert '"direct_competitors"' in schema_tail
    assert '\n  "competitors":' not in schema_tail


@pytest.mark.parametrize(("industry", "name", "pitch", "customers"), SIX_EVAL_DOMAINS)
def test_search_agent_domain_queries_filtering_and_relevance_ranking(industry: str, name: str, pitch: str, customers: str):
    """SearchAgent builds crisp domain queries, filters job-board spam, and sorts by score."""
    mock_tavily = MagicMock()
    mock_tavily.is_configured.return_value = True
    mock_tavily.search.side_effect = [
        [
            {"title": "Job listing", "url": "https://www.indeed.com/viewjob?jk=1", "content": "Hiring", "score": 0.99},
            {"title": f"{name} Rival", "url": "https://rival-vendor.com/features", "content": "Alternative features", "score": 0.78},
        ],
        [{"title": "Pricing Guide", "url": "https://rival-vendor.com/pricing", "content": "$199/mo plan", "score": 0.91}],
        [{"title": f"{industry} Report", "url": "https://marketresearch.org/2026", "content": "$8B TAM growing 14% CAGR", "score": 0.95}],
        [{"title": "Adoption Survey", "url": "https://analysthub.io/barriers", "content": f"{customers} integration hurdles", "score": 0.84}],
    ]

    agent = SearchAgent(service=mock_tavily)
    queries = agent._generate_queries(name, industry, pitch, target_customers=customers)
    assert len(queries) == 4
    assert "business model" in queries[1]
    assert "industry report" in queries[2]

    results = agent.execute({"startup_name": name, "industry": industry, "problem_statement": pitch, "target_customers": customers})
    filtered, _ = select_diverse_evidence(results, max_items=8)
    assert all("indeed.com" not in r["url"] for r in filtered)
    # Scores arrive descending from SearchAgent
    scores = [float(r.get("score") or 0) for r in results]
    assert scores == sorted(scores, reverse=True)


def test_decision_engine_high_opportunity_vs_low_feasibility_and_risk_squeeze():
    """DecisionEngine catches High Opportunity vs High Execution Complexity and calibrates severe-risk verdict."""
    engine = StrategicDecisionEngine()
    brief = engine.synthesize(
        consolidated_idea={
            "startup_name": "MedDeviceOps",
            "industry": "Healthcare AI",
            "business_model": "Enterprise B2B SaaS",
            "target_customers": "Hospital surgical departments",
        },
        search_results=[
            {"title": "Mkt", "url": "https://a.com", "content": "$12B TAM"},
            {"title": "Comp", "url": "https://b.org", "content": "Incumbent"},
            {"title": "Guide", "url": "https://c.io", "content": "FDA rules"},
            {"title": "Pricing", "url": "https://d.net", "content": "$900/mo"},
        ],
        market_data={
            "market_demand_score": 88.0,
            "competition_level": "High",
            "market_maturity": "Growing",
        },
        competitor_data={
            "direct_competitors": [{"name": "Epic"}, {"name": "Cerner"}, {"name": "Phreesia"}, {"name": "Athena"}],
            "market_gap": "Specialty surgical automation",
            "defensive_moats": ["Hospital workflow telemetry"],
        },
        swot_data={
            "opportunities": ["Hospital surgical backlog digitization"],
            "technical_risks": ["Zero-downtime HL7 integration latency", "Model clinical drift"],
            "regulatory_risks": ["HIPAA BAA enforcement", "FDA SaMD clearance pathway"],
            "threats": ["Incumbent EHR module bundling"],
        },
        mvp_data={
            "estimated_mvp_timeline": "14 weeks",
            "must_have_features": [
                {"name": "Bi-directional HL7 surgical sync", "implementation_effort": "High"},
                {"name": "FDA clinical decision audit log", "implementation_effort": "High"},
            ],
        },
        gtm_data={
            "ideal_customer_profile": {"persona_name": "Hospital CISO", "demographics_and_role": "Hospital procurement"},
            "pricing_strategy": {"model": "Enterprise SaaS"},
            "launch_plan": [{"phase": "Public Launch (Weeks 1-16)"}],
        },
    )

    areas = {issue.area for issue in brief.consistency_report.issues}
    assert "Market Opportunity vs Execution Feasibility" in areas
    assert brief.executive_decision.verdict == "Pivot / Refine Scope"
    assert "Modify idea / high execution risk" in brief.executive_decision.should_proceed_rationale
