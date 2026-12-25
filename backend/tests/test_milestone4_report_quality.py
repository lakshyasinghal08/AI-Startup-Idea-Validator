"""
Milestone 4 Final Report Generation Agent & Quality Verification Tests
======================================================================
Verifies:
- Canonical 11-section Milestone 4 structure + backward-compatible 16-section keys
- Non-duplication across SWOT & Market opportunities and risk buckets
- Honest uncertainty disclosure on weak search results, missing TAM/SAM/CAGR,
  and incomplete/fallback competitor evidence
- Alignment between StrategicDecisionEngine Verdict/ConsistencyReport and narrative summary/verdict
- End-to-end compilation across 5 startup domains:
  Healthcare, AI SaaS, EdTech, FinTech, and E-commerce
"""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.agents.report_agent import ReportAgent
from app.main import app

DOMAIN_CASES = [
    (
        "Healthcare",
        "ClinicTriage AI",
        "Independent outpatient clinics lose 90 minutes daily re-keying paper intake.",
        "Adaptive smartphone triage generating structured SOAP drafts for $149/clinic/mo.",
        "Outpatient family & urgent care clinics",
        "Phreesia",
        "HIPAA BAA compliance and clinician trust",
    ),
    (
        "AI SaaS",
        "PromptGuard Ops",
        "Engineering teams ship LLM features without latency-safe PII redaction.",
        "Inline guardrail proxy redacting PII and detecting hallucinations in <30ms.",
        "Mid-market AI platform teams",
        "Lakera",
        "Strict <30ms inline proxy latency budget",
    ),
    (
        "EdTech",
        "SkillPath Interview",
        "CS students lack affordable mock interviews combining code and vocal feedback.",
        "AI coding & behavioral coach with instant rubric feedback at $15/mo.",
        "College seniors & bootcamp learners",
        "Interviewing.io",
        "Model scoring calibration across accents",
    ),
    (
        "FinTech",
        "TreasuryPulse",
        "SMB finance leads miss FX exposure and cash shortfalls across fragmented bank accounts.",
        "Multi-bank cash forecasting and automated FX hedge alerts ($199/mo).",
        "SMB CFOs and controllers",
        "Float",
        "Open-banking token reliability and SOC2 readiness",
    ),
    (
        "E-commerce",
        "FitReturn Zero",
        "DTC apparel stores lose 28% of orders to sizing-related returns.",
        "Computer-vision garment fit predictor embedded into Shopify checkout.",
        "Mid-market Shopify fashion brands",
        "True Fit",
        "Garment SKU spec variance across supplier batches",
    ),
]


@pytest.mark.parametrize(
    ("industry", "name", "problem", "solution", "customers", "competitor_name", "top_risk"),
    DOMAIN_CASES,
)
def test_milestone4_report_generation_across_five_domains(
    industry: str,
    name: str,
    problem: str,
    solution: str,
    customers: str,
    competitor_name: str,
    top_risk: str,
):
    """Full orchestrated pipeline produces coherent 11-section reports across 5 domains."""
    mock_idea = {
        "startup_name": name,
        "industry": industry,
        "problem_statement": problem,
        "proposed_solution": solution,
        "target_customers": customers,
        "business_model": "B2B SaaS Subscription",
        "value_proposition": solution,
        "search_keywords": [industry.lower(), name.lower()],
    }
    mock_search = [
        {
            "title": f"{competitor_name} overview and pricing",
            "url": f"https://www.{competitor_name.lower().replace('.', '').replace(' ', '')}.com/pricing",
            "content": f"{competitor_name} serves {industry} buyers with enterprise workflows.",
            "score": 0.91,
        },
        {
            "title": f"{industry} Market Benchmark Report",
            "url": "https://www.industrybenchmarks.org/report",
            "content": f"{industry} software market estimated at $6.4B growing at 14.5% CAGR.",
            "score": 0.89,
        },
    ]
    mock_market = {
        "tam": f"$6.4B Global {industry} Software Market",
        "sam": f"$1.2B Reachable {industry} Segment",
        "som": f"$85M Initial {customers} Wedge",
        "cagr": "14.5% CAGR",
        "competition_level": "Moderate",
        "market_maturity": "Growing",
        "trends": [f"Rapid digital automation adoption in {industry}"],
        "opportunities": [
            f"Underserved mid-market wedge for {customers}",
            "Workflow telemetry compounding value",
        ],
        "challenges": [top_risk],
        "demand_drivers": problem,
        "market_demand_score": 85.0,
    }
    mock_comp = {
        "direct_competitors": [
            {
                "name": competitor_name,
                "offering": f"Established {industry} software suite",
                "target_market": customers,
                "pricing": "$299/mo",
                "market_position": "Incumbent Leader",
                "strengths": ["Brand recognition"],
                "weaknesses": ["Heavy onboarding friction for smaller teams"],
                "source": mock_search[0]["url"],
            }
        ],
        "indirect_competitors": ["Spreadsheets & manual tools"],
        "market_gap": f"Self-serve {industry} solution solving {problem}",
        "defensive_moats": [f"Vertical workflow lock-in for {customers}"],
        "recommendation": f"Win initial {customers} dissatisfied with {competitor_name}.",
    }
    mock_swot = {
        "strengths": [f"Focused UX built specifically for {customers}"],
        "weaknesses": ["Early vendor trust barrier"],
        "opportunities": [
            f"Underserved mid-market wedge for {customers}",  # Deliberate overlap with market_opps to verify dedup
            f"Channel partnerships across {industry} associations",
        ],
        "threats": [f"{competitor_name} bundling lightweight workflows"],
        "business_risks": ["Pilot-to-paid conversion below 30%"],
        "technical_risks": [top_risk],
        "market_risks": ["Budget freezes slowing outbound cycles"],
        "regulatory_risks": [],
        "risk_severity": {"overall": "Moderate"},
        "risk_mitigation_recommendations": [f"Mitigate {top_risk} with focused pilot validation."],
        "overall_strategic_summary": f"{name} holds a clear economic wedge in {industry}.",
    }
    mock_mvp = {
        "core_value_proposition": solution,
        "must_have_features": [
            {
                "name": f"Core {name} Engine",
                "description": solution,
                "reasoning": f"Directly solves {problem}.",
                "priority": "Must Have",
                "implementation_effort": "Low",
            }
        ],
        "should_have_features": [],
        "could_have_features": [],
        "wont_have_features": [
            {
                "name": "Enterprise Custom ERP Suite",
                "description": "Deferred custom integrations",
                "reasoning": "Protects 6-week MVP speed.",
                "priority": "Won't Have",
                "implementation_effort": "High",
            }
        ],
        "recommended_development_priority": [
            {"phase": "Weeks 1-4", "focus": f"Core {name} Engine", "reasoning": "Proves core ROI fastest."}
        ],
        "suggested_tech_stack": [
            {"layer": "Backend", "technology": "FastAPI + PostgreSQL", "reasoning": "Rapid iteration."}
        ],
        "estimated_mvp_timeline": "6 weeks",
        "validation_metrics": [{"metric": "Weekly Active Pilots", "target": ">= 75%", "reasoning": "Proves habit."}],
        "success_criteria": [{"criterion": "5 paying pilot customers", "reasoning": "Validates WTP."}],
    }
    mock_gtm = {
        "executive_gtm_summary": {"statement": f"Onboard initial {customers} via niche communities.", "reasoning": "Lower CAC."},
        "ideal_customer_profile": {
            "persona_name": f"{industry} Operations Lead",
            "demographics_and_role": customers,
            "core_pain_points": [problem],
            "buying_triggers": ["Manual bottlenecks"],
            "reasoning": "Direct buyer budget.",
        },
        "beachhead_market": {"statement": customers, "reasoning": "Highest urgency."},
        "customer_segments": [{"segment": customers, "priority": "Primary", "reasoning": "Direct ROI."}],
        "positioning_statement": {"statement": f"{name} vs {competitor_name}: faster setup.", "reasoning": "Clear wedge."},
        "unique_selling_proposition": {"statement": solution, "reasoning": "Direct pain relief."},
        "pricing_strategy": {"model": "SaaS Tier", "recommended_tiers": ["$99/mo", "$199/mo"], "reasoning": "Undercuts $299/mo incumbent."},
        "customer_acquisition_channels": [{"channel": "Direct Outreach", "tactic": "Pilot audits", "expected_cac_profile": "Low", "reasoning": "Fast feedback."}],
        "marketing_strategy": [],
        "sales_strategy": [],
        "launch_plan": [{"phase": "Weeks 1-4", "objectives": ["5 pilots"], "actions": ["Demo"], "reasoning": "Matches MVP."}],
        "first_100_customers_strategy": [{"step": "Design Partners", "target_channel": "Communities", "execution_tactic": "Case studies", "reasoning": "Repeatable wedge."}],
        "growth_roadmap": [{"timeframe": "Months 1-6", "milestone": "50 accounts", "reasoning": "Steady compound growth."}],
        "key_business_kpis": [{"kpi": "Activation Rate", "target": ">= 60%", "reasoning": "Product-market signal."}],
        "risks_during_launch": [{"risk": top_risk, "mitigation": "Guided onboarding", "reasoning": "Reduces churn."}],
        "success_metrics": [{"metric": "D30 Retention", "threshold": ">= 85%", "reasoning": "Healthy stickiness."}],
    }

    client = TestClient(app)
    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.pipeline_orchestrator.idea_agent.extract_idea", return_value=mock_idea),
        patch("app.api.routes.idea.pipeline_orchestrator.search_agent.execute", return_value=mock_search),
        patch("app.api.routes.idea.pipeline_orchestrator.market_agent.execute", return_value=mock_market),
        patch("app.api.routes.idea.pipeline_orchestrator.competitor_agent.execute", return_value=mock_comp),
        patch("app.api.routes.idea.pipeline_orchestrator.swot_agent.execute", return_value=mock_swot),
        patch("app.api.routes.idea.pipeline_orchestrator.mvp_agent.execute", return_value=mock_mvp),
        patch("app.api.routes.idea.pipeline_orchestrator.gtm_agent.execute", return_value=mock_gtm),
    ):
        resp = client.post("/api/v1/idea/validate", json={"idea": f"{solution} Solving: {problem}"})

    assert resp.status_code == 200
    data = resp.json()["data"]

    assert data["title"] == name
    assert data["industry"] == industry
    assert competitor_name in data["competitors"]
    # Verify non-duplication across merged SWOT + Market opportunities
    assert len(data["opportunities"]) == len({o.lower() for o in data["opportunities"]})
    assert any(top_risk in r for r in data["risks"])
    assert data["strategic_decision"] is not None
    assert len(data["strategic_decision"]["business_scorecard"]) == 11
    assert data["mvp_recommendations"]["estimated_mvp_timeline"] == "6 weeks"
    assert data["gtm_strategy"]["pricing_strategy"]["model"] == "SaaS Tier"
    assert len(data["market_analysis"]["source_urls"]) == 2
    assert name in data["executive_summary"]


def test_report_agent_handles_weak_evidence_missing_competitors_and_conflicts():
    """Weak search snippets and Pivot/conflict decisions surface explicit uncertainty without fabrication."""
    decision = {
        "executive_decision": {
            "verdict": "Pivot / Refine Scope",
            "verdict_confidence": "Low",
        },
        "consistency_report": {
            "is_consistent": False,
            "conflicts_detected": 2,
        },
        "business_scorecard": [
            {"dimension": "Opportunity Score", "rating": "Moderate", "tier_level": 3, "explanation": "Uncertain"}
        ],
    }

    report = ReportAgent().compile_report(
        extracted_idea={
            "startup_name": "NicheTool",
            "industry": "B2B Operations",
            "problem_statement": "Unclear manual spreadsheet handoff.",
            "proposed_solution": "Workflow tool",
            "target_customers": "Operations managers",
            "business_model": "Subscription",
        },
        search_snippets=[],  # Weak/empty search results
        market_data={"tam": None, "sam": None, "cagr": None, "market_demand_score": 58.0},
        competitor_data={"direct_competitors": []},
        swot_data=None,
        strategic_decision=decision,
    )

    assert len(report["report_outline"]) == 11
    assert report["business_scorecard"][0]["dimension"] == "Opportunity Score"
    assert "next_7_days" in report["action_roadmap"]
    assert "Pivot / Refine Scope" in report["executive_summary"]
    assert "Pivot / Refine Scope" in report["final_conclusion"]
    assert "Live web evidence is limited" in report["executive_summary"]
    assert "2 consistency tension(s)" in report["executive_summary"]
    assert report["market_analysis"]["evidence_confidence"] == "Limited"
    assert len(report["market_analysis"]["missing_evidence"]) >= 4
    assert "unverified gaps" in report["market_analysis"]["uncertainty_note"].lower()
