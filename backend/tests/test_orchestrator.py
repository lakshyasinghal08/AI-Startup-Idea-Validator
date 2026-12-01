"""Unit tests for ValidationOrchestrator sequential execution, context passing, and error handling."""

from unittest.mock import MagicMock

import pytest
from app.agents.orchestrator import (
    OrchestrationError,
    PipelineContext,
    ValidationOrchestrator,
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


def test_orchestrator_executes_sequentially_and_passes_full_context():
    execution_order: list[str] = []

    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()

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

    mock_idea.extract_idea.side_effect = _extract
    mock_search.execute.side_effect = _search
    mock_market.execute.side_effect = _market
    mock_comp.execute.side_effect = _comp

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
    )

    result = orch.run("I want to build an AI platform that helps students prepare for interviews.")

    assert execution_order == [
        "Idea Agent",
        "Search Agent",
        "Market Agent",
        "Competitor Agent",
    ]
    assert result["status"] == "completed"
    assert result["market_analysis"] == MOCK_MARKET_OUTPUT
    assert result["competitor_analysis"] == MOCK_COMPETITOR_OUTPUT
    assert set(result["stage_timings"].keys()) == {
        "Idea Agent",
        "Search Agent",
        "Market Agent",
        "Competitor Agent",
    }
    assert result["total_execution_time"] >= 0.0


def test_orchestrator_halts_when_critical_stage_fails():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.side_effect = TavilyConfigurationError("TAVILY_API_KEY not configured.")

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
    )

    with pytest.raises(OrchestrationError) as exc_info:
        orch.run("AI interview platform")

    assert exc_info.value.stage == "Search Agent"
    assert exc_info.value.status_code == 400
    assert "TAVILY_API_KEY not configured." in exc_info.value.detail
    mock_market.execute.assert_not_called()
    mock_comp.execute.assert_not_called()


def test_orchestrator_supports_extensible_milestone3_stages():
    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()

    mock_idea.extract_idea.return_value = MOCK_IDEA_OUTPUT
    mock_search.execute.return_value = MOCK_SEARCH_OUTPUT
    mock_market.execute.return_value = MOCK_MARKET_OUTPUT
    mock_comp.execute.return_value = MOCK_COMPETITOR_OUTPUT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
    )

    def future_swot_hook(ctx: PipelineContext):
        assert ctx.competitor_analysis == MOCK_COMPETITOR_OUTPUT
        return {"strengths": ["Extensible pipeline hook"]}

    orch.register_stage("SWOT Hook", future_swot_hook, critical=False)
    result = orch.run("AI interview platform")

    assert "SWOT Hook" in result["stage_timings"]
    assert result["extra_results"]["SWOT Hook"] == {"strengths": ["Extensible pipeline hook"]}
