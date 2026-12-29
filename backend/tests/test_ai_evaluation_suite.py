"""
Multi-Domain AI Quality & Validation Evaluation Suite
=====================================================
Tests AI pipeline intelligence, validation layers, search query quality,
anti-hallucination filters, context propagation, and consulting output consistency
across 10 diverse startup domains:
    Healthcare, FinTech, EdTech, Climate Tech, Marketplace,
    AI SaaS, Manufacturing, Agriculture, Logistics, Cybersecurity.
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
from app.agents.report_agent import ReportAgent
from app.agents.search_agent import SearchAgent
from app.agents.swot_agent import SWOTAgent
from app.prompt import CONVERSATIONAL_ADVISOR_PROMPT, MARKET_ANALYSIS_PROMPT
from app.services.advisor_service import AdvisorService
from app.services.decision_engine import StrategicDecisionEngine
from app.utils.helpers import summarize_competitor_context
from app.utils.validation import (
    assess_evidence_quality,
    contains_template_placeholder,
    deduplicate_across_buckets,
    extract_search_keywords,
    filter_competitor_entries,
    select_diverse_evidence,
    strip_generic_ai_phrases,
    transform_tavily_evidence,
)

TEN_DOMAIN_SCENARIOS = [
    ("Healthcare", "ClinicTriage AI", "AI pre-visit symptom intake and EHR routing for independent outpatient clinics", "Clinic administrators and physicians"),
    ("FinTech", "TreasuryPulse", "Automated multi-bank cash flow forecasting and FX hedging alerts for SMB CFOs", "Mid-market finance controllers"),
    ("EdTech", "SkillPath AI", "Adaptive coding and behavioral interview coaching with automated rubric feedback", "Graduating STEM students and bootcamps"),
    ("Climate Tech", "GridFlex AI", "Commercial HVAC peak-shaving battery dispatch software cutting utility demand charges", "Commercial building energy managers"),
    ("Marketplace", "LocalCraft Exchange", "B2B vetted regional packaging supplier marketplace with instant freight quoting", "Independent CPG brand buyers"),
    ("AI SaaS", "PromptGuard Ops", "Real-time LLM hallucination monitoring and PII redaction proxy for engineering teams", "AI platform engineers"),
    ("Manufacturing", "ShopFloor Vision", "Edge-camera CNC defect detection and scrap root-cause alerts for precision machine shops", "Plant quality directors"),
    ("Agriculture", "SoilSense IoT", "Low-power soil moisture telemetry and precision irrigation scheduling for smallholder farms", "Commercial orchard and row-crop growers"),
    ("Logistics", "DockSync AI", "Automated LTL yard slot scheduling and detention-fee alerts for regional cold-chain warehouses", "Warehouse operations managers"),
    ("Cybersecurity", "VendorShield", "Continuous SaaS shadow-IT discovery and SOC2 vendor risk monitoring for mid-market security", "CISOs at 100-500 person firms"),
]


def test_validation_layer_anti_hallucination_and_diversity():
    """Verify domain diversity caps, keyword distillation, self-competitor blocking, and bucket dedup."""
    kw = extract_search_keywords("I want to build a platform that helps outpatient clinics automate patient triage scheduling.")
    assert "outpatient" in kw and "clinics" in kw
    assert "want" not in kw.split()

    noised_snippets = [
        {"title": "Spam Pin", "url": "https://www.pinterest.com/pin/123", "content": "spam", "score": 0.99},
        {"title": "Site A1", "url": "https://alpha.com/a", "content": "Alpha data 1", "score": 0.95},
        {"title": "Site A2", "url": "https://alpha.com/b", "content": "Alpha data 2", "score": 0.94},
        {"title": "Site A3", "url": "https://alpha.com/c", "content": "Alpha data 3", "score": 0.93},
        {"title": "Site B1", "url": "https://beta.io/report", "content": "Beta report", "score": 0.85},
        {"title": "Site C1", "url": "https://gamma.org/pricing", "content": "Gamma pricing $49/mo", "score": 0.80},
    ]
    selected, urls = select_diverse_evidence(noised_snippets, max_items=4, max_per_domain=2)
    assert len(selected) == 4
    assert all("pinterest.com" not in u for u in urls)
    assert sum(1 for s in selected if "alpha.com" in s["url"]) == 2
    assert any("beta.io" in u for u in urls)
    assert any("gamma.org" in u for u in urls)

    raw_comps = [
        {"name": "ClinicTriage AI", "offering": "Self leak"},
        {"name": "IntakePro", "offering": "Digital patient intake"},
        {"name": "IntakePro Inc.", "offering": "Duplicate name"},
        {"name": "TriageFlow", "offering": "Hospital triage"},
    ]
    cleaned_comps = filter_competitor_entries(raw_comps, "ClinicTriage AI")
    assert [c["name"] for c in cleaned_comps] == ["IntakePro", "TriageFlow"]

    assert contains_template_placeholder("For [target customer], [Startup] replaces legacy tools.") is True
    assert contains_template_placeholder("For clinics, ClinicTriage AI replaces fax intake forms.") is False

    occupied: set[str] = set()
    first = deduplicate_across_buckets(["High enterprise customer churn!"], occupied)
    second = deduplicate_across_buckets(["High enterprise customer churn", "Distinct API downtime risk"], occupied)
    assert first == ["High enterprise customer churn!"]
    assert second == ["Distinct API downtime risk"]


def test_market_prompt_and_indirect_competitor_context_alignment():
    """Ensure Market prompt requests demand score + maturity/barriers and indirect competitor dicts survive."""
    assert "market_demand_score" in MARKET_ANALYSIS_PROMPT
    assert "entry_barriers" in MARKET_ANALYSIS_PROMPT
    assert "competition_level" in MARKET_ANALYSIS_PROMPT

    comp_ctx = summarize_competitor_context({
        "direct_competitors": [{"name": "VendorA", "offering": "Core suite", "pricing": "$99/mo"}],
        "indirect_competitors": [{"name": "Manual Spreadsheets", "offering": "Ad-hoc tracking"}],
        "market_gaps": [{"gap": "Real-time SMB automation"}],
    })
    assert len(comp_ctx["indirect_competitors"]) == 1
    assert "Manual Spreadsheets" in comp_ctx["indirect_competitors"][0]
    assert comp_ctx["market_gaps"] == ["Real-time SMB automation"]


def test_search_agent_generates_four_distinct_high_signal_queries():
    """Verify SearchAgent builds competitor, pricing, market/CAGR, and barrier queries with domain diversification."""
    mock_tavily = MagicMock()
    mock_tavily.is_configured.return_value = True
    mock_tavily.search.side_effect = [
        [{"title": "Comp A", "url": "https://compa.com", "content": "Comp A software", "score": 0.9}],
        [{"title": "Pricing", "url": "https://compa.com/pricing", "content": "$49/mo plan", "score": 0.88}],
        [{"title": "Market", "url": "https://compa.com/blog", "content": "3rd same domain should cap", "score": 0.85}],
        [{"title": "Report", "url": "https://marketresearch.org/r1", "content": "14% CAGR", "score": 0.92}],
    ]

    agent = SearchAgent(service=mock_tavily)
    results = agent.execute({
        "startup_name": "TreasuryPulse",
        "industry": "FinTech & SMB Treasury",
        "proposed_solution": "Automated multi-bank cash flow forecasting",
        "target_customers": "Mid-market finance controllers",
        "search_keywords": ["treasury forecasting", "cash flow management"],
    })

    assert mock_tavily.search.call_count == 4
    called_queries = [c.kwargs["query"].lower() for c in mock_tavily.search.call_args_list]
    assert any("pricing" in q for q in called_queries)
    assert any("cagr" in q for q in called_queries)
    assert any("barriers" in q for q in called_queries)
    assert sum(1 for r in results if "compa.com" in r["url"]) <= 2


def test_report_agent_honest_missing_evidence_and_cross_stage_recommendations():
    """ReportAgent must never emit fake $12.8B numbers when market sizing is missing, and aligns with MVP/GTM."""
    report = ReportAgent().compile_report(
        extracted_idea={
            "startup_name": "SoilSense IoT",
            "industry": "AgriTech",
            "problem_statement": "Growers over-irrigate due to guesswork.",
            "proposed_solution": "LoRaWAN soil sensors + irrigation schedule engine.",
            "target_customers": "Commercial growers",
            "business_model": "Hardware + SaaS",
        },
        search_snippets=[],
        market_data={"industry": "AgriTech", "challenges": ["Rural connectivity dead zones"]},
        competitor_data={"direct_competitors": []},
        swot_data={"strengths": ["Low power sensors"], "risk_mitigation_recommendations": ["Bundle solar gateway"]},
        mvp_data={
            "estimated_mvp_timeline": "8 weeks",
            "must_have_features": [{"name": "Field Moisture Alerts"}],
        },
        gtm_data={
            "beachhead_market": {"statement": "Midwest specialty fruit orchards"},
            "customer_acquisition_channels": [{"channel": "County Co-op Extension Workshops"}],
        },
    )

    assert "$12.8B" not in report["market_analysis"]["tam"]
    assert "unavailable" in report["market_analysis"]["tam"].lower()
    assert report["market_analysis"]["evidence_confidence"] == "Limited"
    assert any("MVP Focus (8 weeks)" in r for r in report["recommendations"])
    assert any("County Co-op Extension Workshops" in r for r in report["recommendations"])
    assert any("Risk Mitigation: Bundle solar gateway" in r for r in report["recommendations"])


@pytest.mark.parametrize("domain,name,pitch,audience", TEN_DOMAIN_SCENARIOS)
def test_multi_domain_ai_quality_pipeline_evaluation(domain, name, pitch, audience):
    """
    Evaluate all 10 startup domains end-to-end through ValidationOrchestrator -> ReportAgent -> Advisor:
    checks grounding, self-competitor rejection, SWOT non-duplication, MVP effort ordering,
    placeholder-free GTM, and Advisor cache reuse.
    """
    mock_llm = MagicMock()
    mock_llm.extract_startup_details.return_value = {
        "startup_name": name,
        "industry": domain,
        "problem": f"{audience} waste significant time on manual workflows related to {pitch}.",
        "solution": pitch,
        "target_users": audience,
        "business_model": "Tiered SaaS Subscription",
        "value_proposition": f"Automated workflow intelligence delivering measurable ROI in {domain}.",
        "search_keywords": [domain.lower(), name.lower().split()[0], "workflow automation"],
    }

    mock_tavily = MagicMock()
    mock_tavily.is_configured.return_value = True
    mock_tavily.search.side_effect = [
        [
            {"title": f"{domain} Incumbent Alpha", "url": f"https://alpha-{domain.lower().replace(' ', '')}.com", "content": f"Enterprise suite for {audience} starting at $299/mo.", "score": 0.94},
            {"title": f"{domain} Market Report", "url": f"https://research-{domain.lower().replace(' ', '')}.org/report", "content": f"The {domain} software segment totals $6.4B TAM with 16.5% CAGR.", "score": 0.91},
        ],
        [{"title": "Pricing Guide", "url": "https://benchpricing.io/tier", "content": "Mid-market plans range $49-$199/mo.", "score": 0.87}],
        [{"title": "Growth Trends", "url": "https://industrypulse.net/trends", "content": f"{domain} buyer adoption accelerating due to labor costs.", "score": 0.85}],
        [{"title": "Adoption Barriers", "url": "https://fieldnotes.dev/barriers", "content": f"Key hurdles in {domain}: onboarding friction and legacy integrations.", "score": 0.83}],
    ]

    # Sequential LLM responses for: Market, Competitor (with deliberate self-leak!), SWOT (with duplicate risk!), MVP, GTM, Advisor
    mock_llm.generate_structured_json_sync.side_effect = [
        {
            "industry": domain,
            "market_size": f"$6.4B Global {domain} Software Market",
            "growth_rate": "16.5% CAGR",
            "competition_level": "Moderate",
            "market_maturity": "Growing",
            "market_demand_score": 84,
            "customer_segments": [audience],
            "trends": [f"Rapid digital workflow migration in {domain}"],
            "opportunities": [f"Underserved mid-market segment within {domain}"],
            "challenges": ["Legacy system integration overhead"],
            "entry_barriers": ["Domain trust and workflow switching cost"],
            "demand_indicators": ["Growing mid-market budget allocation"],
            "tam": "$6.4B",
            "sam": "$1.4B",
            "som": "$85M",
            "cagr": "16.5%",
        },
        {
            "direct_competitors": [
                {"name": name, "offering": "Self reference must be removed", "pricing": "$49/mo"},
                {
                    "name": f"{domain} Incumbent Alpha",
                    "offering": f"Legacy {domain} suite",
                    "target_market": audience,
                    "pricing": "$299/mo",
                    "strengths": ["Established customer base"],
                    "weaknesses": ["High $299/mo price excludes smaller teams"],
                    "market_position": "Enterprise Incumbent",
                    "source": f"https://alpha-{domain.lower().replace(' ', '')}.com",
                },
            ],
            "indirect_competitors": [{"name": "Manual Spreadsheets", "offering": "Offline tracking"}],
            "market_gaps": [f"Affordable self-serve automation for {audience}"],
            "market_gap": f"Sub-$100/mo specialized {domain} automation",
            "recommendation": f"Undercut {domain} Incumbent Alpha ($299/mo) with rapid self-serve onboarding.",
            "defensive_moats": [f"Proprietary {domain} workflow telemetry"],
            "comparison_summary": f"{name} targets SMB {audience} underserved by $299/mo enterprise suites.",
        },
        {
            "strengths": [f"Lower price wedge vs {domain} Incumbent Alpha ($299/mo)"],
            "weaknesses": ["No existing enterprise reference accounts at launch"],
            "opportunities": [f"Rising 16.5% CAGR demand across {domain} mid-market"],
            "threats": [f"{domain} Incumbent Alpha bundling basic automation tiers"],
            "business_risks": ["No existing enterprise reference accounts at launch", "Seasonal budget approval delays"],
            "technical_risks": ["API schema drift in legacy exports"],
            "market_risks": ["Slow initial switching away from spreadsheets"],
            "regulatory_risks": ["Regional data privacy compliance"] if domain in ("Healthcare", "FinTech", "Cybersecurity") else [],
            "risk_severity": {"overall": "Moderate"},
            "risk_mitigation_recommendations": [f"Run 30-day proof-of-ROI design partner pilots with {audience}"],
            "overall_strategic_summary": f"{name} holds a clear pricing and automation wedge in growing {domain} ($6.4B TAM).",
        },
        {
            "core_value_proposition": f"Deliver instant automated {domain} workflows in under 15 minutes.",
            "must_have_features": [
                {"name": "Core Workflow Automation Engine", "description": pitch, "reasoning": "Solves core buyer bottleneck.", "implementation_effort": "High"},
                {"name": "CSV / One-Click Onboarding Importer", "description": "Imports spreadsheet workflows fast.", "reasoning": "Overcomes switching barrier.", "implementation_effort": "Low"},
            ],
            "should_have_features": [{"name": "Core Workflow Automation Engine", "description": "Duplicate name test", "reasoning": "Must dedupe", "implementation_effort": "Medium"}],
            "wont_have_features": [{"name": "Enterprise SAML & Multi-Region Clustering", "description": "Deferred", "reasoning": "Avoids premature enterprise bloat.", "implementation_effort": "High"}],
            "recommended_development_priority": [{"phase": "Weeks 1-3", "focus": "One-Click Importer + Core Engine", "reasoning": "Proves core ROI fast."}],
            "suggested_tech_stack": [{"layer": "Backend", "technology": "FastAPI + PostgreSQL", "reasoning": "Fast iteration."}],
            "estimated_mvp_timeline": "6 weeks",
            "validation_metrics": [{"metric": "Weekly Active Teams", "target": ">= 20 pilots", "reasoning": "Measures recurring pull."}],
            "success_criteria": [{"criterion": ">= 40% Week-4 pilot retention", "reasoning": "Confirms PMF before scaling."}],
        },
        {
            "executive_gtm_summary": {"statement": f"Win initial {audience} cohort via founder-led workflow audits.", "reasoning": "Keeps CAC low."},
            "ideal_customer_profile": {"persona_name": f"{domain} Ops Lead", "demographics_and_role": audience, "core_pain_points": ["Manual busywork"], "buying_triggers": ["Audit or quarter close"], "reasoning": "Acute time pain."},
            "beachhead_market": {"statement": f"Mid-sized {audience} currently paying over $250/mo for legacy tools.", "reasoning": "Fastest ROI proof."},
            "customer_segments": [{"segment": audience, "priority": "Primary", "reasoning": "Highest urgency."}],
            "positioning_statement": {"statement": "For [target customer], [Startup] replaces legacy suites.", "reasoning": "Deliberate bracket placeholder test fallback."},
            "unique_selling_proposition": {"statement": f"Automated {domain} execution at one-third incumbent pricing.", "reasoning": "Exploits price gap."},
            "pricing_strategy": {"model": "Tiered SaaS", "recommended_tiers": ["Starter $49/mo", "Growth $99/mo"], "reasoning": "Undercuts $299/mo incumbent."},
            "customer_acquisition_channels": [{"channel": f"{domain} Practitioner Slack & Associations", "tactic": "Share benchmark ROI templates.", "expected_cac_profile": "Low", "reasoning": "Direct buyer concentration."}],
            "marketing_strategy": [{"pillar": "ROI Teardown Case Studies", "description": "Publish before/after time savings.", "reasoning": "Builds buyer trust."}],
            "sales_strategy": [{"pillar": "30-Day Pilot Conversion", "description": "Convert design partners after measurable KPI lift.", "reasoning": "Lowers purchase friction."}],
            "launch_plan": [{"phase": "Private Beta (Weeks 4-6)", "objectives": ["Onboard 10 pilots"], "actions": ["Founder onboarding calls"], "reasoning": "Syncs with MVP."}],
            "first_100_customers_strategy": [{"step": "Direct Founder Outreach", "target_channel": f"{domain} Communities", "execution_tactic": "Offer free setup audit.", "reasoning": "Zero ad burn."}],
            "growth_roadmap": [{"timeframe": "Months 1-3", "milestone": "Convert first 25 paying accounts with <5% churn.", "reasoning": "Retention before scale."}],
            "key_business_kpis": [{"kpi": "Net Dollar Retention", "target": ">= 105%", "reasoning": "Sustains unit economics."}],
            "risks_during_launch": [{"risk": "Slow onboarding", "mitigation": "Guided CSV import.", "reasoning": "Mitigates switching hurdle."}],
            "success_metrics": [{"metric": "Paid Pilot Conversion", "threshold": ">= 25%", "reasoning": "Validates pricing."}],
        },
        {
            "answer": f"Against **{domain} Incumbent Alpha ($299/mo)**, launch with the $49/mo Starter tier targeting {audience}.",
            "referenced_sections": ["Competitor Analysis", "gtm"],
            "actionable_next_steps": ["Run 10 design-partner audits using the CSV importer."],
            "follow_up_prompts": ["How do we protect margins on Starter tier?"],
        },
    ]

    orchestrator = ValidationOrchestrator(
        idea_agent_instance=IdeaAgent(service=mock_llm),
        search_agent_instance=SearchAgent(service=mock_tavily),
        market_agent_instance=MarketAgent(service=mock_llm),
        competitor_agent_instance=CompetitorAgent(service=mock_llm),
        swot_agent_instance=SWOTAgent(service=mock_llm),
        mvp_agent_instance=MVPRecommendationAgent(service=mock_llm),
        gtm_agent_instance=GoToMarketStrategyAgent(service=mock_llm),
    )

    orch_out = orchestrator.run(pitch)
    comp_names = [c["name"] for c in orch_out["competitor_analysis"]["direct_competitors"]]
    assert name not in comp_names
    assert f"{domain} Incumbent Alpha" in comp_names

    # SWOT duplicate bullet stripped from business_risks
    assert "No existing enterprise reference accounts at launch" not in orch_out["swot_analysis"]["business_risks"]

    # MVP Low-effort sorted first & cross-bucket duplicate stripped
    must_haves = orch_out["mvp_recommendations"].must_have_features
    assert must_haves[0].implementation_effort == "Low"
    assert len(orch_out["mvp_recommendations"].should_have_features) == 0

    # GTM unfilled [Startup] bracket replaced cleanly
    assert not contains_template_placeholder(orch_out["gtm_strategy"].positioning_statement.statement)

    report = ReportAgent().compile_report(
        extracted_idea=orch_out["idea_analysis"],
        search_snippets=orch_out["search_results"],
        market_data=orch_out["market_analysis"],
        competitor_data=orch_out["competitor_analysis"],
        swot_data=orch_out["swot_analysis"],
        mvp_data=orch_out["mvp_recommendations"],
        gtm_data=orch_out["gtm_strategy"],
    )
    assert report["market_analysis"]["evidence_confidence"] == "High"
    assert assess_evidence_quality(orch_out["search_results"], orch_out["market_analysis"], orch_out["competitor_analysis"])["unique_domain_count"] >= 4
    assert any("MVP Focus (6 weeks)" in rec for rec in report["recommendations"])

    # Conversational Advisor reuses cached context without calling Tavily again
    advisor_service = AdvisorService(agent=AdvisorAgent(service=mock_llm))
    advisor_service.store_session(
        session_id=f"eval_{domain}",
        pipeline_context=orch_out["pipeline_context"],
        report_data=report,
    )
    reply = advisor_service.chat(f"eval_{domain}", "How should I position against incumbents?")
    assert "Incumbent Alpha" in reply.answer
    assert reply.referenced_sections == ["Competitor Analysis", "Go-To-Market Strategy"]
    assert mock_tavily.search.call_count == 4


def test_consulting_intelligence_and_tavily_transformation():
    """
    Verify cliché stripping, structured Tavily intelligence synthesis, zero raw snippet leakage
    in ReportAgent.market_research, explicit DecisionEngine Why Proceed/Caution/Pivot rationales,
    and mentor-style Advisor prompting.
    """
    cleaned = strip_generic_ai_phrases(
        "It is important to note that buyers want ROI. In conclusion, target SMB finance leads."
    )
    assert "it is important to note" not in cleaned.lower()
    assert "in conclusion" not in cleaned.lower()
    assert "Buyers want ROI" in cleaned
    assert "Target SMB finance leads" in cleaned

    transformed = transform_tavily_evidence(
        [
            {
                "title": "Cold-Chain Logistics Forecast",
                "url": "https://freightpulse.org/coldchain",
                "content": "Cold-chain dock detention fees cost US shippers $1.4B annually with 14% CAGR automation adoption.",
            }
        ],
        industry="Logistics",
        problem_hint="Automated LTL yard slot scheduling",
    )
    assert len(transformed) == 1
    signal = transformed[0]
    for key in ("market_finding", "business_meaning", "founder_insight", "recommended_action", "evidence"):
        assert signal[key].strip()

    report = ReportAgent().compile_report(
        extracted_idea={
            "startup_name": "DockSync AI",
            "industry": "Logistics",
            "problem_statement": "LTL carriers wait 3+ hours at regional cold-chain loading docks.",
            "proposed_solution": "Predictive yard slot booking with automated detention alerts.",
            "target_customers": "Warehouse operations managers",
            "business_model": "Per-facility SaaS",
        },
        search_snippets=[
            {"title": "Freight Study", "url": "https://freightpulse.org/report", "content": "Warehouse detention costs rise 14% YoY."},
            {"title": "Yard SaaS Pricing", "url": "https://yardpricing.io/plans", "content": "Competitors charge $499/facility/mo."},
        ],
        market_data={"industry": "Logistics", "tam": "$3.2B", "cagr": "14%", "market_demand_score": 85},
    )
    assert "Supporting research excerpt:" not in report["market_research"]
    assert "Business Meaning:" in report["market_research"] or "Founder Action:" in report["market_research"]

    engine = StrategicDecisionEngine()
    base_idea = {"startup_name": "DockSync AI", "industry": "Logistics", "target_customers": "Warehouse managers", "business_model": "SaaS"}
    four_domains = [
        {"title": "Market", "url": "https://a.com/1", "content": "$4B TAM growing 18%"},
        {"title": "Comp", "url": "https://b.org/2", "content": "LegacyYMS pricing $499/mo"},
        {"title": "Bench", "url": "https://c.io/3", "content": "Dock scheduling automation"},
        {"title": "Ops", "url": "https://d.net/4", "content": "Carrier slot analytics"},
    ]
    proceed_brief = engine.synthesize(
        consolidated_idea=base_idea,
        search_results=four_domains,
        market_data={"market_demand_score": 88, "tam": "$4B", "cagr": "18%", "opportunities": ["Automation pull"]},
        competitor_data={
            "direct_competitors": [{"name": "LegacyYMS", "pricing": "$499/mo"}],
            "market_gap": "SMB cold-chain slots",
            "defensive_moats": ["Yard arrival telemetry", "Facility dock schedule network"],
        },
        swot_data={
            "strengths": ["Fast onboarding", "API sync", "Low CAC"],
            "opportunities": ["Rising 18% CAGR cold-chain automation demand"],
            "risk_severity": {"overall": "Low"},
        },
        mvp_data={
            "estimated_mvp_timeline": "4 weeks",
            "must_have_features": [{"name": "Slot Queue", "implementation_effort": "Low"}],
            "success_criteria": [{"criterion": ">= 40% Week-4 pilot retention"}],
        },
        gtm_data={"beachhead_market": {"statement": "Midwest cold-chain hubs"}, "pricing_strategy": {"model": "$199/mo"}},
    )
    assert proceed_brief.executive_decision.verdict == "Proceed"
    assert "Why Proceed:" in proceed_brief.executive_decision.should_proceed_rationale

    caution_brief = engine.synthesize(
        consolidated_idea=base_idea,
        search_results=[{"url": "https://a.com/1"}],
        market_data={"market_demand_score": 76},
        competitor_data={"direct_competitors": [{"name": "LegacyYMS", "pricing": "$499/mo"}]},
    )
    assert caution_brief.executive_decision.verdict == "Proceed with Caution"
    assert "Why Caution:" in caution_brief.executive_decision.should_proceed_rationale

    pivot_brief = engine.synthesize(
        consolidated_idea=base_idea,
        search_results=[{"url": "https://a.com/1"}],
        market_data={"market_demand_score": 45, "competition_level": "Intense"},
        competitor_data={
            "direct_competitors": [
                {"name": "C1"}, {"name": "C2"}, {"name": "C3"}, {"name": "C4"}
            ],
            "defensive_moats": [],
        },
        swot_data={"weaknesses": ["Slow sales", "High CAC", "Thin moat"], "risk_severity": {"overall": "High"}},
    )
    assert pivot_brief.executive_decision.verdict == "Pivot / Refine Scope"
    assert "Why Pivot:" in pivot_brief.executive_decision.should_proceed_rationale

    assert "validation experiment" in CONVERSATIONAL_ADVISOR_PROMPT.lower()
    assert "mvp scope cut" in CONVERSATIONAL_ADVISOR_PROMPT.lower()
    assert "customer interview questions" in CONVERSATIONAL_ADVISOR_PROMPT.lower()
