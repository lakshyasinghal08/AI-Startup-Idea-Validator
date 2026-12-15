"""Unit, integration, and failure tests for GoToMarketStrategyAgent."""

import logging
from unittest.mock import MagicMock

import pytest

from app.agents.gtm_agent import GoToMarketStrategyAgent
from app.agents.orchestrator import ValidationOrchestrator
from app.prompt import GTM_STRATEGY_PROMPT
from app.schemas.idea_schema import (
    GoToMarketStrategyOutput,
    GTMAcquisitionChannel,
    GTMCustomerProfile,
    GTMCustomerSegment,
    GTMFirst100Step,
    GTMGrowthMilestone,
    GTMKPIItem,
    GTMLaunchPhase,
    GTMLaunchRisk,
    GTMPricingStrategy,
    GTMStrategyHighlight,
    GTMStrategyPillar,
    GTMSuccessMetric,
    MVPFeatureItem,
    MVPRecommendationOutput,
)
from app.services.llm_service import LLMConfigurationError

MOCK_IDEA = {
    "startup_name": "InterviewPrep AI",
    "industry": "EdTech & Career Tech",
    "problem_statement": "Students lack affordable personalized mock interview practice.",
    "proposed_solution": "AI mock interviewer analyzing STAR responses, body language, and coding.",
    "target_customers": "College seniors and recent graduates",
    "business_model": "Freemium B2C subscription + university career center licensing",
    "value_proposition": "24/7 AI mock interviews at 1/10th live coaching cost.",
}

MOCK_MARKET = {
    "industry": "EdTech & Career Tech",
    "market_size": "$96.7B Global EdTech Market",
    "growth_rate": "12.1% CAGR",
    "tam": "$96.7B",
    "sam": "$4.5B",
    "som": "$220M",
    "customer_segments": ["College Seniors", "Coding Bootcamp Grads"],
    "trends": ["AI career coaching adoption"],
    "opportunities": ["Campus career center partnerships"],
}

MOCK_COMPETITORS = {
    "direct_competitors": [
        {
            "name": "Interviewing.io",
            "pricing": "$225/session",
            "market_position": "Premium live human coaching",
            "weaknesses": ["Expensive per-session cost for students"],
        }
    ],
    "market_gaps": ["Affordable combined behavioral + coding AI drills"],
    "defensive_moats": ["Longitudinal student readiness scoring"],
    "comparison_summary": "Undercuts $225/session human interviews with scalable AI coaching.",
}

MOCK_SWOT = {
    "strengths": ["24/7 AI mock sessions eliminate $225/session cost barrier"],
    "weaknesses": ["Low initial employer credibility compared to incumbents"],
    "opportunities": ["Campus career center B2B pilots across $4.5B SAM"],
    "threats": ["Incumbents bundling lightweight LLM mock bots"],
    "business_risks": ["High post-graduation B2C churn"],
    "market_risks": ["Student price sensitivity"],
    "overall_strategic_summary": "Prioritize B2B2C university pilots to bypass consumer CAC traps.",
}

MOCK_MVP = MVPRecommendationOutput(
    core_value_proposition="Role-tailored AI behavioral and coding mock sessions with instant rubric feedback.",
    must_have_features=[
        MVPFeatureItem(
            name="Role-Specific AI Mock Runner",
            description="Interactive mock interview prompts with STAR rubric grading.",
            reasoning="Addresses static question limits and unaffordable human sessions.",
        )
    ],
    estimated_mvp_timeline="6 weeks",
)

FULL_GTM_LLM_RESPONSE = {
    "executive_gtm_summary": {
        "statement": "Enter via computer-science career clubs using founder-led workshops before expanding into annual university career center licenses.",
        "reasoning": "Matches SWOT advice to bypass expensive B2C ads while leveraging dense student cohorts.",
    },
    "ideal_customer_profile": {
        "persona_name": "Campus Job-Seeking Senior",
        "demographics_and_role": "Final-year STEM/business undergraduate applying to 30+ roles with <$25/mo discretionary budget.",
        "core_pain_points": ["$225/session mock fees at Interviewing.io are unaffordable"],
        "buying_triggers": ["Receiving first technical/behavioral screening invite"],
        "reasoning": "High interview urgency aligns directly with v1 role-specific mock runner.",
    },
    "beachhead_market": {
        "statement": "Pre-placement engineering and business cohorts at 15 mid-to-large universities.",
        "reasoning": "Concentrated buying window maximizes referrals per workshop with zero paid ad spend.",
    },
    "customer_segments": [
        {
            "segment": "Graduating STEM Undergraduates",
            "priority": "Primary",
            "reasoning": "Strongest overlap with AI STAR + coding rubric MVP.",
        },
        {
            "segment": "University Career Centers",
            "priority": "Secondary",
            "reasoning": "Smoothes individual B2C post-graduation churn highlighted in SWOT business risks.",
        },
    ],
    "positioning_statement": {
        "statement": "For graduating students, InterviewPrep AI is a 24/7 AI interview coach delivering rubric-scored feedback unlike $225/session Interviewing.io.",
        "reasoning": "Directly exploits competitor pricing barriers revealed in upstream competitor analysis.",
    },
    "unique_selling_proposition": {
        "statement": "Unified STAR behavioral and coding mock analytics at student-friendly pricing.",
        "reasoning": "Addresses identified market white space left open by single-domain tools.",
    },
    "pricing_strategy": {
        "model": "Freemium + Semester Pass",
        "recommended_tiers": [
            "Free Tier: 2 AI mock sessions/month",
            "Semester Sprint Pass: $15/mo or $49/semester unlimited drills",
            "Campus Cohort License: $2,500/semester for 200 students",
        ],
        "reasoning": "Respects student price sensitivity while remaining >90% cheaper than live coaching.",
    },
    "customer_acquisition_channels": [
        {
            "channel": "University Career Clubs & ACM Chapters",
            "tactic": "Sponsor live 45-minute mock interview teardowns yielding instant signups.",
            "expected_cac_profile": "Low",
            "reasoning": "Captures pre-aggregated student cohorts cleanly.",
        },
        {
            "channel": "University Career Clubs & ACM Chapters",
            "tactic": "Duplicate test entry",
            "expected_cac_profile": "Low",
            "reasoning": "Must be deduplicated.",
        },
    ],
    "marketing_strategy": [
        {
            "pillar": "Founder-Led Teardown Content",
            "description": "Publish annotated STAR & system-design breakdowns on LinkedIn/Campus Discords.",
            "reasoning": "Builds trust against SWOT weakness of low initial credibility.",
        }
    ],
    "sales_strategy": [
        {
            "pillar": "Product-Led Freemium -> Cohort Pilot Conversion",
            "description": "Demonstrate student usage engagement data from club pilots when pitching career directors.",
            "reasoning": "Shortens institutional sales cycles using live bottom-up demand evidence.",
        }
    ],
    "launch_plan": [
        {
            "phase": "Private Beta (Weeks 1-3)",
            "objectives": ["Onboard 40 CS club seniors"],
            "actions": ["Run 2 campus prep workshops and collect NPS feedback"],
            "reasoning": "Validates rubric quality before public rollout.",
        }
    ],
    "first_100_customers_strategy": [
        {
            "step": "Partner with 3 Campus Career Clubs",
            "target_channel": "Campus Discord & Engineering Societies",
            "execution_tactic": "Run live AI interview prep clinic in exchange for free cohort beta access.",
            "reasoning": "Reaches first 100 active users with near-zero cash outlay.",
        }
    ],
    "growth_roadmap": [
        {
            "timeframe": "Months 1-3",
            "milestone": "100 active students across 3 campuses + 15% free-to-paid conversion.",
            "reasoning": "Confirms organic retention before scaling paid channels.",
        }
    ],
    "key_business_kpis": [
        {
            "kpi": "Free-to-Paid Conversion Rate",
            "target": ">= 15%",
            "reasoning": "Validates willingness to pay at $15/mo anchor.",
        }
    ],
    "risks_during_launch": [
        {
            "risk": "Students distrust AI behavioral grading accuracy",
            "mitigation": "Expose transparent STAR rubric scores + benchmark example answers.",
            "reasoning": "Directly mitigates SWOT weakness around unproven AI accuracy.",
        }
    ],
    "success_metrics": [
        {
            "metric": "90-Day Campus Pilot Renewal Commitment",
            "threshold": ">= 2 career centers converting to paid semester plans",
            "reasoning": "De-risks high B2C seasonal churn before expansion spend.",
        }
    ],
}


def test_gtm_agent_returns_strongly_typed_16_section_strategy(caplog):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = FULL_GTM_LLM_RESPONSE

    agent = GoToMarketStrategyAgent(service=mock_llm)
    with caplog.at_level(logging.INFO):
        result = agent.execute(
            MOCK_IDEA,
            market_data=MOCK_MARKET,
            competitor_data=MOCK_COMPETITORS,
            swot_data=MOCK_SWOT,
            mvp_data=MOCK_MVP,
        )

    assert isinstance(result, GoToMarketStrategyOutput)
    call_kwargs = mock_llm.generate_structured_json_sync.call_args.kwargs
    assert call_kwargs["system_prompt"] == GTM_STRATEGY_PROMPT
    assert "InterviewPrep AI" in call_kwargs["user_prompt"]
    assert "Interviewing.io" in call_kwargs["user_prompt"]
    assert "Role-Specific AI Mock Runner" in call_kwargs["user_prompt"]

    # Validate strongly-typed models across all 16 sections with explicit reasoning
    assert isinstance(result.executive_gtm_summary, GTMStrategyHighlight) and result.executive_gtm_summary.reasoning
    assert isinstance(result.ideal_customer_profile, GTMCustomerProfile) and result.ideal_customer_profile.reasoning
    assert isinstance(result.beachhead_market, GTMStrategyHighlight) and result.beachhead_market.reasoning
    assert isinstance(result.positioning_statement, GTMStrategyHighlight) and result.positioning_statement.reasoning
    assert isinstance(result.unique_selling_proposition, GTMStrategyHighlight) and result.unique_selling_proposition.reasoning
    assert isinstance(result.pricing_strategy, GTMPricingStrategy) and result.pricing_strategy.reasoning

    assert all(isinstance(x, GTMCustomerSegment) and x.reasoning for x in result.customer_segments)
    assert len(result.customer_acquisition_channels) == 1  # Duplicate channel removed
    assert isinstance(result.customer_acquisition_channels[0], GTMAcquisitionChannel)
    assert all(isinstance(x, GTMStrategyPillar) and x.reasoning for x in result.marketing_strategy)
    assert all(isinstance(x, GTMStrategyPillar) and x.reasoning for x in result.sales_strategy)
    assert all(isinstance(x, GTMLaunchPhase) and x.reasoning for x in result.launch_plan)
    assert all(isinstance(x, GTMFirst100Step) and x.reasoning for x in result.first_100_customers_strategy)
    assert all(isinstance(x, GTMGrowthMilestone) and x.reasoning for x in result.growth_roadmap)
    assert all(isinstance(x, GTMKPIItem) and x.reasoning for x in result.key_business_kpis)
    assert all(isinstance(x, GTMLaunchRisk) and x.reasoning for x in result.risks_during_launch)
    assert all(isinstance(x, GTMSuccessMetric) and x.reasoning for x in result.success_metrics)

    logs = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "[GTMAgent] Started" in logs
    assert "[GTMAgent] Generating Go-To-Market Strategy" in logs
    assert "[GTMAgent] Completed" in logs
    assert "duration=" in logs


def test_gtm_agent_handles_missing_upstream_stages_gracefully():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "executive_gtm_summary": "Start with founder-led student interviews to validate demand.",
        "ideal_customer_profile": "University CS Seniors",
        "beachhead_market": "Campus engineering clubs",
        "customer_segments": ["CS Seniors"],
        "positioning_statement": "Affordable 24/7 interview coach",
        "unique_selling_proposition": "Instant structured mock grading",
        "pricing_strategy": "Freemium + $12/mo",
        "customer_acquisition_channels": ["Campus Discord Communities"],
        "marketing_strategy": ["Mock interview breakdowns"],
        "sales_strategy": ["Self-serve freemium funnel"],
        "launch_plan": ["Private campus beta"],
        "first_100_customers_strategy": ["Host 3 club workshops"],
        "growth_roadmap": ["Expand to 10 regional campuses"],
        "key_business_kpis": ["Weekly active mocks per student"],
        "risks_during_launch": ["Low initial awareness"],
        "success_metrics": ["40% Week-4 retention"],
    }

    agent = GoToMarketStrategyAgent(service=mock_llm)
    result = agent.execute(
        MOCK_IDEA,
        market_data=None,
        competitor_data=None,
        swot_data={},
        mvp_data=None,
    )

    assert isinstance(result, GoToMarketStrategyOutput)
    user_prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Market analysis data not available." in user_prompt
    assert "Competitor analysis data not available." in user_prompt
    assert "SWOT analysis data not available." in user_prompt
    assert "MVP recommendation data not available." in user_prompt
    assert result.ideal_customer_profile.persona_name == "University CS Seniors"
    assert len(result.customer_acquisition_channels) == 1


@pytest.mark.parametrize(
    ("bad_input", "expected_exc"),
    [
        ("invalid string", TypeError),
        ({}, ValueError),
    ],
)
def test_gtm_agent_rejects_invalid_idea_input(bad_input, expected_exc):
    agent = GoToMarketStrategyAgent(service=MagicMock())
    with pytest.raises(expected_exc):
        agent.execute(bad_input)


@pytest.mark.parametrize(
    ("bad_llm_output", "expected_exc"),
    [
        (["unexpected"], TypeError),
        ({}, ValueError),
        ({"unrelated": "payload"}, ValueError),
    ],
)
def test_gtm_agent_rejects_invalid_llm_response(bad_llm_output, expected_exc):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = bad_llm_output
    agent = GoToMarketStrategyAgent(service=mock_llm)

    with pytest.raises(expected_exc):
        agent.execute(MOCK_IDEA)


def test_gtm_agent_llm_failure_and_orchestrator_context_fallback():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = LLMConfigurationError("GROQ_API_KEY missing")
    failing_agent = GoToMarketStrategyAgent(service=mock_llm)

    with pytest.raises(LLMConfigurationError):
        failing_agent.execute(MOCK_IDEA)

    # Integration through ValidationOrchestrator: preserves all upstream outputs & skips cleanly on failure
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm_llm = MagicMock()
    mock_gtm_llm.generate_structured_json_sync.side_effect = RuntimeError("Upstream Groq rate limit")

    mock_idea.extract_idea.return_value = MOCK_IDEA
    mock_search.execute.return_value = [
        {"title": "Example", "url": "https://example.com", "content": "Market data", "score": 0.9}
    ]
    mock_market.execute.return_value = MOCK_MARKET
    mock_comp.execute.return_value = MOCK_COMPETITORS
    mock_swot.execute.return_value = MOCK_SWOT
    mock_mvp.execute.return_value = MOCK_MVP

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=GoToMarketStrategyAgent(service=mock_gtm_llm),
    )

    result = orch.run("AI interview preparation platform")
    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET
    assert result["competitor_analysis"] == MOCK_COMPETITORS
    assert result["swot_analysis"] == MOCK_SWOT
    assert result["mvp_recommendations"] == MOCK_MVP
    assert result["gtm_strategy"] is None
    assert "Go-To-Market" in result["stage_timings"]
    assert any("Go-To-Market" in w for w in result["warnings"])
