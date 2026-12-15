"""Unit tests for ValidationOrchestrator sequential execution, context passing, and error handling."""

from unittest.mock import MagicMock

import pytest

from app.agents.orchestrator import (
    OrchestrationError,
    PipelineContext,
    ValidationOrchestrator,
)
from app.schemas.idea_schema import (
    GoToMarketStrategyOutput,
    GTMAcquisitionChannel,
    GTMCustomerProfile,
    GTMPricingStrategy,
    GTMStrategyHighlight,
    MVPDevelopmentPhase,
    MVPFeatureItem,
    MVPRecommendationOutput,
    MVPSuccessCriterion,
    MVPTechStackItem,
    MVPValidationMetric,
)
from app.services.tavily_service import TavilyConfigurationError

MOCK_IDEA_OUTPUT = {
    "startup_name": "InterviewPrep AI",
    "industry": "EdTech & Career Tech",
    "problem_statement": "Students lack personalized interview practice.",
    "proposed_solution": "AI-driven mock interviews with instant feedback.",
    "target_customers": "College seniors and recent graduates",
    "business_model": "Freemium Subscription",
    "value_proposition": "Unlimited realistic interview simulations.",
}

MOCK_SEARCH_OUTPUT = [
    {
        "title": "Interviewing.io",
        "url": "https://interviewing.io",
        "content": "Technical mock interviews with engineers.",
        "score": 0.94,
    }
]

MOCK_MARKET_OUTPUT = {
    "industry": "EdTech & Career Tech",
    "market_size": "$96.7B US EdTech Market",
    "growth_rate": "12.1% CAGR",
    "customer_segments": ["College Seniors"],
    "trends": ["AI coaching adoption"],
    "opportunities": ["University career center integrations"],
    "challenges": ["Student price sensitivity"],
    "tam": "$96.7B",
    "sam": "$4.5B",
    "som": "$220M",
    "cagr": "12.1%",
}

MOCK_COMPETITOR_OUTPUT = {
    "direct_competitors": [{"name": "Interviewing.io", "source": "https://interviewing.io"}],
    "indirect_competitors": [],
    "strengths": ["24/7 availability"],
    "weaknesses": ["Early brand awareness"],
    "market_gaps": ["Combined coding and behavioral analytics"],
    "risks": ["Incumbent feature bundling"],
    "unique_opportunities": ["Campus licensing"],
}

MOCK_SWOT_OUTPUT = {
    "strengths": ["Personalized AI mock interview feedback loop"],
    "weaknesses": ["Zero institutional credibility compared to Interviewing.io"],
    "opportunities": ["Partner with university career centers across $4.5B SAM"],
    "threats": ["Established platforms bundling AI mock interviews"],
    "business_risks": ["High student churn after job placement"],
    "technical_risks": ["LLM scoring calibration drift"],
    "market_risks": ["Student price sensitivity slows paid conversion"],
    "regulatory_risks": ["FERPA and student data privacy compliance"],
    "risk_severity": {
        "business_risk": "Medium",
        "technical_risk": "Medium",
        "market_risk": "High",
        "regulatory_risk": "Low",
    },
    "risk_mitigation_recommendations": ["Launch B2B2C campus career center licenses"],
    "overall_strategic_summary": "InterviewPrep AI can differentiate via combined behavioral and coding feedback.",
}

MOCK_MVP_OUTPUT = MVPRecommendationOutput(
    core_value_proposition="24/7 AI behavioral + technical mock interviews with rubric scoring for college seniors.",
    must_have_features=[
        MVPFeatureItem(
            name="Interactive AI Mock Session + Rubric Feedback",
            description="Runs timed technical and behavioral questions with actionable scoring.",
            reasoning="Addresses students' inability to afford $225/session human coaching.",
            priority="Must Have",
            implementation_effort="Medium",
        )
    ],
    recommended_development_priority=[
        MVPDevelopmentPhase(
            phase="Phase 1 (Weeks 1-3)",
            focus="Core audio/text mock loop + structured grading rubric",
            reasoning="Validates feedback quality first before adding B2B dashboards.",
        )
    ],
    suggested_tech_stack=[
        MVPTechStackItem(
            layer="Backend",
            technology="FastAPI + Python",
            reasoning="Rapid AI service integration with low latency.",
        )
    ],
    estimated_mvp_timeline="6 weeks",
    validation_metrics=[
        MVPValidationMetric(
            metric="Completed Mock Sessions / Student / Week",
            target=">= 3 sessions",
            reasoning="Proves recurring interview prep utility.",
        )
    ],
    success_criteria=[
        MVPSuccessCriterion(
            criterion=">= 35% Week-4 retention across 50 beta students",
            reasoning="Confirms strong product-market pull prior to scaling.",
        )
    ],
)

MOCK_GTM_OUTPUT = GoToMarketStrategyOutput(
    executive_gtm_summary=GTMStrategyHighlight(
        statement="Launch via university career clubs and CS cohorts to capture initial 100 active users.",
        reasoning="Avoids high B2C ad spend while validating AI mock rubric quality.",
    ),
    ideal_customer_profile=GTMCustomerProfile(
        persona_name="Final-Year CS Student",
        demographics_and_role="Senior seeking SWE internships/full-time roles with limited coaching budget.",
        reasoning="Acute interview anxiety and inability to pay $225/session.",
    ),
    beachhead_market=GTMStrategyHighlight(
        statement="US/India engineering college placement cells & coding clubs.",
        reasoning="Dense cohort aggregation with minimal acquisition friction.",
    ),
    positioning_statement=GTMStrategyHighlight(
        statement="For graduating students, InterviewPrep AI offers unlimited behavioral + coding mocks unlike high-cost Interviewing.io.",
        reasoning="Turns incumbent pricing premium into our entry advantage.",
    ),
    unique_selling_proposition=GTMStrategyHighlight(
        statement="Instant combined coding and STAR behavioral grading for less than a textbook.",
        reasoning="Bridges verified market gap across single-focus competitors.",
    ),
    pricing_strategy=GTMPricingStrategy(
        model="Freemium + Semester Pass",
        recommended_tiers=["Free (2 mocks/mo)", "Pro Student ($12/mo)"],
        reasoning="Matches student budget ceiling while beating coaching rates.",
    ),
    customer_acquisition_channels=[
        GTMAcquisitionChannel(
            channel="University Career Clubs",
            tactic="Host live 30-student resume + mock interview sprint workshops.",
            expected_cac_profile="Low",
            reasoning="High cohort trust and zero paid CPC competition.",
        )
    ],
)


def test_orchestrator_executes_sequentially_and_passes_full_context():
    execution_order: list[str] = []

    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    def _extract(raw_idea):
        execution_order.append("Idea Agent")
        assert "students prepare for interviews" in raw_idea
        return MOCK_IDEA_OUTPUT

    def _search(idea_ctx):
        execution_order.append("Search Agent")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert idea_ctx["startup_name"] == "InterviewPrep AI"
        return MOCK_SEARCH_OUTPUT

    def _market(idea_ctx, snippets):
        execution_order.append("Market Agent")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert snippets == MOCK_SEARCH_OUTPUT
        return MOCK_MARKET_OUTPUT

    def _comp(idea_ctx, snippets, market_data=None):
        execution_order.append("Competitor Agent")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert snippets == MOCK_SEARCH_OUTPUT
        assert market_data == MOCK_MARKET_OUTPUT
        return MOCK_COMPETITOR_OUTPUT

    def _swot(idea_ctx, market_data=None, competitor_data=None):
        execution_order.append("SWOT Agent")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert market_data == MOCK_MARKET_OUTPUT
        assert competitor_data == MOCK_COMPETITOR_OUTPUT
        return MOCK_SWOT_OUTPUT

    def _mvp(idea_ctx, market_data=None, competitor_data=None, swot_data=None):
        execution_order.append("MVP Recommendation")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert market_data == MOCK_MARKET_OUTPUT
        assert competitor_data == MOCK_COMPETITOR_OUTPUT
        assert swot_data == MOCK_SWOT_OUTPUT
        return MOCK_MVP_OUTPUT

    def _gtm(idea_ctx, market_data=None, competitor_data=None, swot_data=None, mvp_data=None):
        execution_order.append("Go-To-Market")
        assert idea_ctx["original_idea"] == "I want to build an AI platform that helps students prepare for interviews."
        assert market_data == MOCK_MARKET_OUTPUT
        assert competitor_data == MOCK_COMPETITOR_OUTPUT
        assert swot_data == MOCK_SWOT_OUTPUT
        assert mvp_data == MOCK_MVP_OUTPUT
        return MOCK_GTM_OUTPUT

    mock_idea.extract_idea.side_effect = _extract
    mock_search.execute.side_effect = _search
    mock_market.execute.side_effect = _market
    mock_comp.execute.side_effect = _comp
    mock_swot.execute.side_effect = _swot
    mock_mvp.execute.side_effect = _mvp
    mock_gtm.execute.side_effect = _gtm

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    result = orch.run("I want to build an AI platform that helps students prepare for interviews.")

    assert execution_order == [
        "Idea Agent",
        "Search Agent",
        "Market Agent",
        "Competitor Agent",
        "SWOT Agent",
        "MVP Recommendation",
        "Go-To-Market",
    ]
    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET_OUTPUT
    assert result["competitor_analysis"] == MOCK_COMPETITOR_OUTPUT
    assert result["swot_analysis"] == MOCK_SWOT_OUTPUT
    assert isinstance(result["mvp_recommendations"], MVPRecommendationOutput)
    assert result["mvp_recommendations"] == MOCK_MVP_OUTPUT
    assert isinstance(result["gtm_strategy"], GoToMarketStrategyOutput)
    assert result["gtm_strategy"] == MOCK_GTM_OUTPUT
    assert set(result["stage_timings"].keys()) == {
        "Idea Agent",
        "Search Agent",
        "Market Agent",
        "Competitor Agent",
        "SWOT Agent",
        "MVP Recommendation",
        "Go-To-Market",
    }
    assert result["total_execution_time"] >= 0.0


def test_orchestrator_halts_when_critical_stage_fails():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.side_effect = TavilyConfigurationError("TAVILY_API_KEY not configured.")

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    with pytest.raises(OrchestrationError) as exc_info:
        orch.run("AI interview platform")

    assert exc_info.value.stage == "Search Agent"
    assert exc_info.value.status_code == 400
    assert "TAVILY_API_KEY not configured." in exc_info.value.detail
    mock_market.execute.assert_not_called()
    mock_comp.execute.assert_not_called()
    mock_swot.execute.assert_not_called()
    mock_mvp.execute.assert_not_called()
    mock_gtm.execute.assert_not_called()


def test_orchestrator_supports_extensible_milestone3_stages():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT
    mock_swot.execute.return_value = MOCK_SWOT_OUTPUT
    mock_mvp.execute.return_value = MOCK_MVP_OUTPUT
    mock_gtm.execute.return_value = MOCK_GTM_OUTPUT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    def future_advisor_hook(ctx: PipelineContext):
        assert ctx.competitor_analysis == MOCK_COMPETITOR_OUTPUT
        assert ctx.swot_analysis == MOCK_SWOT_OUTPUT
        assert ctx.mvp_recommendations == MOCK_MVP_OUTPUT
        assert ctx.gtm_strategy == MOCK_GTM_OUTPUT
        return {"context_ready": True}

    orch.register_stage("Advisor Hook", future_advisor_hook, critical=False)
    result = orch.run("AI interview platform")

    assert "Advisor Hook" in result["stage_timings"]
    assert result["extra_results"]["Advisor Hook"] == {"context_ready": True}


def test_orchestrator_continues_on_non_critical_stage_failure():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT
    mock_swot.execute.return_value = MOCK_SWOT_OUTPUT
    mock_mvp.execute.return_value = MOCK_MVP_OUTPUT
    mock_gtm.execute.return_value = MOCK_GTM_OUTPUT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    def failing_optional_stage(ctx: PipelineContext):
        raise RuntimeError("Transient Advisor hook error")

    orch.register_stage("Advisor Context Builder", failing_optional_stage, critical=False)
    result = orch.run("AI interview platform")

    assert result["status"] == "completed"
    assert "Advisor Context Builder" in result["stage_timings"]
    assert result["extra_results"]["Advisor Context Builder"] is None


def test_orchestrator_handles_swot_agent_failure_gracefully():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT
    mock_swot.execute.side_effect = RuntimeError("Groq SWOT timeout")
    mock_mvp.execute.return_value = MOCK_MVP_OUTPUT
    mock_gtm.execute.return_value = MOCK_GTM_OUTPUT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    result = orch.run("AI interview platform")

    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET_OUTPUT
    assert result["competitor_analysis"] == MOCK_COMPETITOR_OUTPUT
    assert result["swot_analysis"] == {}
    assert result["mvp_recommendations"] == MOCK_MVP_OUTPUT
    assert result["gtm_strategy"] == MOCK_GTM_OUTPUT
    assert "SWOT Agent" in result["stage_timings"]
    assert any("SWOT Agent" in w for w in result["warnings"])


def test_orchestrator_handles_mvp_agent_failure_gracefully():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT
    mock_swot.execute.return_value = MOCK_SWOT_OUTPUT
    mock_mvp.execute.side_effect = RuntimeError("Groq MVP generation timeout")
    mock_gtm.execute.return_value = MOCK_GTM_OUTPUT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    result = orch.run("AI interview platform")

    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET_OUTPUT
    assert result["competitor_analysis"] == MOCK_COMPETITOR_OUTPUT
    assert result["swot_analysis"] == MOCK_SWOT_OUTPUT
    assert result["mvp_recommendations"] is None
    assert result["gtm_strategy"] == MOCK_GTM_OUTPUT
    assert "MVP Recommendation" in result["stage_timings"]
    assert any("MVP Recommendation" in w for w in result["warnings"])


def test_orchestrator_handles_gtm_agent_failure_gracefully():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp = MagicMock()
    mock_gtm = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT
    mock_swot.execute.return_value = MOCK_SWOT_OUTPUT
    mock_mvp.execute.return_value = MOCK_MVP_OUTPUT
    mock_gtm.execute.side_effect = RuntimeError("Groq GTM generation timeout")

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=mock_mvp,
        gtm_agent_instance=mock_gtm,
    )

    result = orch.run("AI interview platform")

    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET_OUTPUT
    assert result["competitor_analysis"] == MOCK_COMPETITOR_OUTPUT
    assert result["swot_analysis"] == MOCK_SWOT_OUTPUT
    assert result["mvp_recommendations"] == MOCK_MVP_OUTPUT
    assert result["gtm_strategy"] is None
    assert "Go-To-Market" in result["stage_timings"]
    assert any("Go-To-Market" in w for w in result["warnings"])
