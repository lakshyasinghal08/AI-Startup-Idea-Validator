"""
Strategic Decision Support Evaluation Suite (20 Diverse Startup Ideas)
======================================================================
Verifies Phase 2 capabilities across 20 industries:
  - Cross-agent reasoning & zero duplicate LLM/search calls
  - Decision Engine 7-part structured chains & priority ranking
  - 11-dimension qualitative Business Scorecard with explanations
  - Investor & Founder Intelligence modules
  - Consistency Engine contradiction detection & automatic calibration
  - Executive Decision Summary memo completeness
  - Upgraded Advisor awareness of consistency flags, assumptions, & scorecard
"""

from unittest.mock import MagicMock

import pytest

from app.agents.advisor_agent import AdvisorAgent
from app.agents.competitor_agent import CompetitorAgent
from app.agents.gtm_agent import GoToMarketStrategyAgent
from app.agents.idea_agent import IdeaAgent
from app.agents.market_agent import MarketAgent
from app.agents.mvp_agent import MVPRecommendationAgent
from app.agents.orchestrator import ValidationOrchestrator
from app.agents.search_agent import SearchAgent
from app.agents.swot_agent import SWOTAgent
from app.prompt import (
    COMPETITOR_ANALYSIS_PROMPT,
    CONVERSATIONAL_ADVISOR_PROMPT,
    GTM_STRATEGY_PROMPT,
    MVP_RECOMMENDATION_PROMPT,
    SWOT_RISK_ANALYSIS_PROMPT,
)
from app.schemas.idea_schema import StrategicDecisionBrief
from app.services.advisor_service import AdvisorService
from app.services.decision_engine import StrategicDecisionEngine

EXPECTED_SCORECARD_DIMENSIONS = {
    "Opportunity Score",
    "Market Attractiveness",
    "Competition Intensity",
    "Execution Complexity",
    "Innovation",
    "Differentiation",
    "Scalability",
    "Investment Readiness",
    "Go-To-Market Readiness",
    "Launch Readiness",
    "Risk Level",
}

TWENTY_INDUSTRY_IDEAS = [
    ("Healthcare", "ClinicTriage AI", "AI patient pre-visit intake for outpatient clinics", "Clinic directors", "Tiered B2B SaaS"),
    ("EdTech", "SkillPath AI", "Adaptive mock interviews with STAR & coding rubrics", "University STEM seniors", "Freemium + Campus License"),
    ("FinTech", "TreasuryPulse", "Multi-bank cash flow & FX alerts for SMB CFOs", "Mid-market CFOs", "B2B SaaS Subscription"),
    ("AI SaaS", "PromptGuard Ops", "LLM hallucination telemetry & PII redaction proxy", "AI platform teams", "Usage-based B2B SaaS"),
    ("E-commerce", "FitReturn Zero", "Garment fit computer vision reducing online apparel returns", "DTC clothing brands", "Per-order SaaS + Revenue Share"),
    ("Agriculture", "SoilSense IoT", "Solar soil moisture nodes & irrigation scheduling", "Specialty crop farms", "Hardware + Annual SaaS"),
    ("Cybersecurity", "VendorShield", "Continuous shadow-IT & third-party vendor risk scans", "Mid-market CISOs", "Annual B2B Subscription"),
    ("Climate Tech", "GridFlex AI", "Commercial HVAC battery peak-shaving optimization", "Commercial building operators", "SaaS + Shared Utility Savings"),
    ("Creator Economy", "SponsorLedger", "Creator brand deal pricing benchmarks & invoicing", "YouTube creators", "Freemium + Transaction Fee"),
    ("B2B SaaS", "RenewalRadar", "Product telemetry churn prevention & renewal workflows", "VP Customer Success", "Tiered B2B SaaS"),
    ("LegalTech", "ClauseAudit", "Automated MSA redline playbooks for corporate counsel", "In-house legal teams", "Per-seat B2B SaaS"),
    ("PropTech", "LeasePulse", "Commercial property CAM audit & lease abstraction AI", "Property asset managers", "Per-building SaaS"),
    ("Logistics", "DockFlow AI", "Yard appointment scheduling & detention fee reduction", "3PL warehouse managers", "Per-facility SaaS"),
    ("HRTech", "ShiftSync", "Retail & hospitality demand-based shift swapping engine", "Multi-unit restaurant owners", "Per-location SaaS"),
    ("Biotech", "AssayTrack", "Wet-lab sample lineage & ELN reagent inventory tracker", "Biopharma R&D labs", "Lab License SaaS"),
    ("Gaming Tech", "QuestCraft Studio", "Procedural NPC dialogue & QA playtest telemetry SDK", "Indie game studios", "Seat + API Usage"),
    ("FoodTech", "PrepWaste AI", "Smart kitchen scale tracking & daily prep forecasting", "Hospital dining directors", "Hardware Lease + SaaS"),
    ("Mobility", "FleetDepot EV", "Depot EV charger load balancing for delivery vans", "Last-mile fleet operators", "Per-charger SaaS"),
    ("InsurTech", "ClaimSight", "Automated property FNOL photo damage triage", "Regional P&C carriers", "Per-claim SaaS"),
    ("ConstructionTech", "BidScope AI", "Subcontractor takeoff & spec discrepancy checker", "Commercial general contractors", "Annual Project SaaS"),
]


def test_cross_agent_validation_and_challenger_prompts():
    """Verify downstream prompts enforce cross-agent validation and challenger behavior."""
    assert "Cross-Validate Market" in COMPETITOR_ANALYSIS_PROMPT
    assert "CHALLENGE & CONNECT UPSTREAM CONCLUSIONS" in SWOT_RISK_ANALYSIS_PROMPT
    assert "CROSS-AGENT VALIDATION" in MVP_RECOMMENDATION_PROMPT
    assert "CROSS-STAGE VALIDATION" in GTM_STRATEGY_PROMPT
    assert "STRATEGIC CHALLENGER" in CONVERSATIONAL_ADVISOR_PROMPT


def test_consistency_engine_detects_conflicts_and_calibrates_verdict():
    """Verify Consistency Engine catches MVP/GTM buyer mismatch, timeline lag, competition without moats, and limited search."""
    engine = StrategicDecisionEngine()
    brief = engine.synthesize(
        consolidated_idea={
            "startup_name": "MisalignedApp",
            "industry": "Cybersecurity",
            "business_model": "Enterprise B2B SaaS",
            "target_customers": "College students",
        },
        search_results=[],  # Triggers Limited evidence flag
        market_data={
            "market_demand_score": 88.0,
            "competition_level": "Intense",
            "market_maturity": "Mature",
            "entry_barriers": ["SOC2", "Incumbent bundling"],
        },
        competitor_data={
            "direct_competitors": [{"name": "CrowdStrike"}, {"name": "Palo Alto"}],
            "defensive_moats": [],  # Triggers Intense competition vs zero moats flag
        },
        swot_data={
            "opportunities": [],  # Triggers High demand vs empty SWOT opportunities
            "threats": ["Incumbent free tier"],
        },
        mvp_data={
            "estimated_mvp_timeline": "12 weeks",
            "must_have_features": [
                {"name": "Enterprise SOC2 SAML SSO Audit Portal", "description": "Hospital and CISO compliance ERP connector", "reasoning": "Core compliance"}
            ],
        },
        gtm_data={
            "ideal_customer_profile": {"persona_name": "College Student", "demographics_and_role": "Individual consumer student on $5/mo budget"},
            "pricing_strategy": {"model": "Freemium"},
            "launch_plan": [{"phase": "Public Launch (Weeks 1-4)"}],  # Finishes before 12-week MVP
        },
    )

    assert brief.consistency_report.is_consistent is False
    assert brief.consistency_report.conflicts_detected >= 4
    areas = {iss.area for iss in brief.consistency_report.issues}
    assert "Market vs SWOT Opportunities" in areas
    assert "Competition Intensity vs Moats" in areas
    assert "MVP Scope vs GTM Buyer Alignment" in areas
    assert "MVP Build vs GTM Launch Timing" in areas
    assert "Evidence Coverage Calibration" in areas
    assert brief.executive_decision.verdict == "Pivot / Refine Scope"


@pytest.mark.parametrize("industry,name,pitch,audience,biz_model", TWENTY_INDUSTRY_IDEAS)
def test_twenty_domain_strategic_decision_support_evaluation(industry, name, pitch, audience, biz_model):
    """Evaluate all 20 industries end-to-end for strategic reasoning, scorecard, investor/founder intelligence, and Advisor."""
    mock_llm = MagicMock()
    mock_llm.extract_startup_details.return_value = {
        "startup_name": name,
        "industry": industry,
        "problem": f"{audience} lose time and budget due to manual legacy workflows around {pitch}.",
        "solution": pitch,
        "target_users": audience,
        "business_model": biz_model,
        "value_proposition": f"Cut manual cycle time cleanly with {name}.",
        "search_keywords": [industry.lower(), "automation software", name.lower()],
    }

    mock_tavily = MagicMock()
    mock_tavily.is_configured.return_value = True
    mock_tavily.search.side_effect = [
        [{"title": f"{industry} Incumbent", "url": f"https://comp-{industry.lower().replace(' ', '')}.com", "content": "Legacy suite priced at $350/mo.", "score": 0.93}],
        [{"title": "Pricing Benchmark", "url": "https://pricingindex.io/b2b", "content": "Typical SaaS tiers range $49-$199/mo.", "score": 0.89}],
        [{"title": "Market Forecast", "url": "https://analystreports.org/mkt", "content": f"{industry} digital adoption growing at 15.2% CAGR across $7.8B TAM.", "score": 0.90}],
        [{"title": "Buyer Challenges", "url": "https://buyerresearch.net/hurdles", "content": f"Buyers struggle with onboarding time and integration gaps in {industry}.", "score": 0.86}],
    ]

    mock_llm.generate_structured_json_sync.side_effect = [
        {
            "industry": industry,
            "market_size": f"$7.8B {industry} Software Market",
            "growth_rate": "15.2% CAGR",
            "competition_level": "Moderate",
            "market_maturity": "Growing",
            "market_demand_score": 86,
            "customer_segments": [audience],
            "trends": [f"Workflow automation adoption accelerating in {industry}"],
            "opportunities": [f"Mid-market {audience} underserved by $350/mo legacy incumbents"],
            "challenges": ["Legacy spreadsheet migration friction"],
            "entry_barriers": ["Workflow trust and audit reliability"],
            "demand_indicators": ["Rising buyer spend on automated tooling"],
            "tam": "$7.8B",
            "sam": "$1.6B",
            "som": "$95M",
            "cagr": "15.2%",
        },
        {
            "direct_competitors": [
                {
                    "name": f"{industry} Incumbent",
                    "offering": f"Legacy {industry} suite",
                    "target_market": audience,
                    "pricing": "$350/mo",
                    "strengths": ["Broad legacy feature footprint"],
                    "weaknesses": ["High $350/mo cost and heavy onboarding lock out mid-market teams"],
                    "market_position": "Established Incumbent",
                    "source": f"https://comp-{industry.lower().replace(' ', '')}.com",
                }
            ],
            "indirect_competitors": [{"name": "Manual Spreadsheets", "offering": "Ad-hoc manual tracking"}],
            "market_gaps": [f"Sub-$120/mo automated workflow tailored for {audience}"],
            "market_gap": f"Fast self-serve {industry} automation replacing $350/mo suites",
            "recommendation": f"Win underserved {audience} via fast onboarding and transparent tiered pricing.",
            "defensive_moats": [f"Proprietary {industry} workflow telemetry", "Automated historical benchmark templates"],
            "comparison_summary": f"{name} undercuts $350/mo incumbents with rapid self-serve deployment.",
        },
        {
            "strengths": [f"Substantially lower cost & faster time-to-value vs {industry} Incumbent ($350/mo)"],
            "weaknesses": ["Unproven early brand credibility compared to incumbent suites"],
            "opportunities": [f"Growing $1.6B {industry} mid-market segment seeking automation"],
            "threats": [f"{industry} Incumbent discounting multi-year contracts for retention"],
            "business_risks": ["Pilot-to-annual contract conversion delays"],
            "technical_risks": ["Data normalization errors on messy legacy CSV exports"],
            "market_risks": ["Switching inertia away from familiar manual processes"],
            "regulatory_risks": ["HIPAA / SOC2 data handling rules"] if industry in ("Healthcare", "Cybersecurity", "FinTech") else [],
            "risk_severity": {"overall": "Moderate"},
            "risk_mitigation_recommendations": [f"Offer white-glove 48-hour data migration for first 15 {audience} pilots"],
            "overall_strategic_summary": f"{name} holds a clear commercial wedge in {industry} once early pilot accuracy is proven.",
        },
        {
            "core_value_proposition": f"Automate {pitch} for {audience} in under 10 minutes.",
            "must_have_features": [
                {"name": "Guided CSV Importer", "description": "Imports messy legacy sheets cleanly.", "reasoning": "Neutralizes switching friction.", "implementation_effort": "Low"},
                {"name": "Core Workflow Engine", "description": pitch, "reasoning": "Delivers primary ROI.", "implementation_effort": "Medium"},
            ],
            "wont_have_features": [{"name": "Full Multi-Entity ERP Sync", "description": "Deferred post-PMF", "reasoning": "Protects 6-week launch speed.", "implementation_effort": "High"}],
            "recommended_development_priority": [{"phase": "Weeks 1-3", "focus": "Guided Importer + Core Engine", "reasoning": "Validates value loop early."}],
            "suggested_tech_stack": [{"layer": "Backend", "technology": "FastAPI + PostgreSQL", "reasoning": "Lean rapid delivery."}],
            "estimated_mvp_timeline": "6 weeks",
            "validation_metrics": [{"metric": "Weekly Active Pilot Teams", "target": ">= 15 teams", "reasoning": "Confirms recurring utility."}],
            "success_criteria": [{"criterion": ">= 35% pilot-to-paid conversion by Week 8", "reasoning": "Proves willingness to pay."}],
        },
        {
            "executive_gtm_summary": {"statement": f"Win initial {audience} wedge via direct founder workflow audits.", "reasoning": "Preserves capital while proving ROI."},
            "ideal_customer_profile": {"persona_name": f"{industry} Lead", "demographics_and_role": audience, "core_pain_points": ["Costly manual errors"], "buying_triggers": ["Quarter audit / backlog spike"], "reasoning": "Matches v1 importer & core loop."},
            "beachhead_market": {"statement": f"Cost-sensitive {audience} upgrading from manual spreadsheets.", "reasoning": "Shortest sales cycle."},
            "customer_segments": [{"segment": audience, "priority": "Primary", "reasoning": "Highest urgency."}],
            "positioning_statement": {"statement": f"For {audience}, {name} automates {pitch} unlike costly $350/mo incumbents.", "reasoning": "Exploits incumbent pricing weakness."},
            "unique_selling_proposition": {"statement": f"10-minute setup for automated {industry} workflows without enterprise lock-in.", "reasoning": "Turns legacy bloat into advantage."},
            "pricing_strategy": {"model": biz_model, "recommended_tiers": ["Starter $59/mo", "Team $149/mo"], "reasoning": "Under $350/mo incumbent ceiling."},
            "customer_acquisition_channels": [{"channel": f"{industry} Operator Communities", "tactic": "Founder teardowns & ROI calculators.", "expected_cac_profile": "Low", "reasoning": "Direct buyer density."}],
            "marketing_strategy": [{"pillar": "ROI Benchmark Reports", "description": "Share anonymized time savings.", "reasoning": "Counters low initial brand trust."}],
            "sales_strategy": [{"pillar": "Concierge Design Partner Pilots", "description": "48-hour white-glove setup converting to paid at Day 30.", "reasoning": "Mitigates conversion risk."}],
            "launch_plan": [
                {"phase": "Weeks 1-4: Design Partner Waitlist", "objectives": ["Recruit 15 pilot accounts"], "actions": ["Founder outbound"], "reasoning": "Pre-sells while building MVP."},
                {"phase": "Weeks 6-10: Public Beta Rollout", "objectives": ["Convert initial cohort"], "actions": ["Publish pilot metrics"], "reasoning": "Aligned cleanly after 6-week MVP."},
            ],
            "first_100_customers_strategy": [{"step": "Direct Industry Outreach", "target_channel": f"{industry} Guilds & Slack", "execution_tactic": "Offer free migration audit.", "reasoning": "Zero ad burn."}],
            "growth_roadmap": [{"timeframe": "Months 1-6", "milestone": "Retain 50 paid accounts with <5% monthly churn.", "reasoning": "Retention before paid scaling."}],
            "key_business_kpis": [{"kpi": "Pilot-to-Paid Rate", "target": ">= 35%", "reasoning": "Validates pricing fit."}],
            "risks_during_launch": [{"risk": "CSV onboarding drop-off", "mitigation": "White-glove 48h setup.", "reasoning": "Matches SWOT risk mitigation."}],
            "success_metrics": [{"metric": "Net Retention", "threshold": ">= 105%", "reasoning": "Confirms sustainable growth."}],
        },
        {
            "answer": f"Top trade-off for **{name}**: keep v1 focused on Guided CSV Importer & Core Engine ($59-$149/mo vs $350/mo incumbent) and run the 15-account design-partner pricing experiment before building ERP sync.",
            "referenced_sections": ["Competitor Analysis", "MVP Recommendations", "Go-To-Market Strategy"],
            "actionable_next_steps": ["Test $59 vs $149 tier anchors with 10 target buyers this week."],
            "follow_up_questions": ["Should we delay SOC2 until reaching $10k MRR?"],
        },
    ]

    orch = ValidationOrchestrator(
        idea_agent_instance=IdeaAgent(service=mock_llm),
        search_agent_instance=SearchAgent(service=mock_tavily),
        market_agent_instance=MarketAgent(service=mock_llm),
        competitor_agent_instance=CompetitorAgent(service=mock_llm),
        swot_agent_instance=SWOTAgent(service=mock_llm),
        mvp_agent_instance=MVPRecommendationAgent(service=mock_llm),
        gtm_agent_instance=GoToMarketStrategyAgent(service=mock_llm),
    )

    out = orch.run(pitch)
    decision: StrategicDecisionBrief | None = out.get("strategic_decision")
    assert isinstance(decision, StrategicDecisionBrief)

    # 1. Executive Decision Summary completeness
    exec_dec = decision.executive_decision
    assert exec_dec.verdict == "Proceed"
    assert name in exec_dec.should_proceed_rationale
    assert len(exec_dec.top_three_priorities) == 3
    assert len(exec_dec.immediate_next_actions) >= 2
    assert len(exec_dec.critical_assumptions_to_validate) >= 2
    assert exec_dec.recommended_first_milestone

    # 2. All 11 Scorecard Dimensions present with explanations
    scorecard_dims = {s.dimension: s for s in decision.business_scorecard}
    assert set(scorecard_dims.keys()) == EXPECTED_SCORECARD_DIMENSIONS
    assert all(1 <= s.tier_level <= 5 and s.explanation.strip() for s in decision.business_scorecard)

    # 3. Prioritized Decision Engine chains ranked 1..N with Evidence/Reasoning/Impact/Risk/Confidence/Priority
    assert len(decision.prioritized_decisions) == 4
    assert [d.rank for d in decision.prioritized_decisions] == [1, 2, 3, 4]
    assert all(
        d.evidence and d.reasoning and d.business_impact and d.risk and d.confidence and d.priority
        for d in decision.prioritized_decisions
    )

    # 4. Investor & Founder Intelligence populated cleanly
    assert decision.investor_intelligence.competitive_moat
    assert decision.investor_intelligence.monetization_potential
    assert decision.founder_intelligence.first_customer
    assert decision.founder_intelligence.lowest_cost_mvp
    assert len(decision.founder_intelligence.decision_tradeoffs) >= 2

    # 5. Consistency verified cleanly
    assert decision.consistency_report.is_consistent is True
    assert decision.consistency_report.conflicts_detected == 0

    # 6. Advisor sees strategic_decision context with zero extra Tavily/LLM upstream calls
    adv_service = AdvisorService(agent=AdvisorAgent(service=mock_llm))
    stored_ctx = adv_service.store_session(f"dec_{industry}", pipeline_context=out["pipeline_context"])
    assert stored_ctx["strategic_decision"]["verdict"] == "Proceed"
    assert len(stored_ctx["strategic_decision"]["scorecard"]) == 11

    reply = adv_service.chat(f"dec_{industry}", "Challenge my MVP trade-offs and pricing risk.")
    assert "MVP Recommendations" in reply.referenced_sections
    assert mock_tavily.search.call_count == 4  # Zero additional Tavily searches
