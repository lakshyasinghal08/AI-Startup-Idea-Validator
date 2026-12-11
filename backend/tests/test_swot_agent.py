<<<<<<< HEAD
"""Unit and integration tests for SWOTAgent (SWOT & Risk Analysis Agent)."""

import json
from unittest.mock import MagicMock

import pytest
from app.agents.report_agent import ReportAgent
from app.agents.swot_agent import SWOTAgent
from app.prompt import SWOT_RISK_ANALYSIS_PROMPT
from app.schemas.idea_schema import SWOTRiskOutput
from app.services.llm_service import LLMConfigurationError

MOCK_IDEA = {
    "startup_name": "InterviewPrep AI",
    "industry": "EdTech & Career Tech",
    "problem_statement": "College students lack affordable personalized mock interview feedback.",
    "proposed_solution": "AI mock interviewer analyzing verbal clarity, STAR structure, and live code.",
    "target_customers": "University seniors and bootcamp graduates",
    "business_model": "Freemium B2C subscription + university career center B2B licenses",
    "value_proposition": "24/7 realistic technical and behavioral interview practice at 1/10th coaching cost.",
}

MOCK_MARKET = {
    "industry": "EdTech & Career Tech",
    "market_size": "$96.7B Global EdTech Market",
    "growth_rate": "12.1% CAGR",
    "tam": "$96.7B",
    "sam": "$4.5B",
    "som": "$220M",
    "customer_segments": ["College Seniors", "Bootcamp Grads"],
    "trends": ["AI interview coaching adoption"],
    "opportunities": ["Campus career center partnerships"],
    "challenges": ["High student seasonality and price sensitivity"],
}

MOCK_COMPETITORS = {
    "direct_competitors": [
        {
            "name": "Interviewing.io",
            "offering": "Anonymous peer & FAANG engineer mock interviews",
            "pricing": "$225/session",
            "market_position": "Premium technical marketplace",
            "strengths": ["Real senior engineer interviewers", "Recruiter pipeline"],
            "weaknesses": ["Expensive per-session pricing for students"],
        }
    ],
    "market_gaps": ["Affordable combined behavioral + live coding AI feedback"],
    "risks": ["Incumbent interview platforms bundling LLM feedback"],
    "defensive_moats": ["University grading rubric integrations"],
    "comparison_summary": "InterviewPrep AI undercuts $225/session human mocks with scalable AI drills.",
}


def test_swot_agent_synthesizes_grounded_output_and_validates_schema():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "strengths": [
            "Scalable 24/7 AI feedback cuts per-session cost vs Interviewing.io ($225/session).",
            "Scalable 24/7 AI feedback cuts per-session cost vs Interviewing.io ($225/session).",
        ],
        "weaknesses": [
            "No direct FAANG recruiter referral network compared to Interviewing.io."
        ],
        "opportunities": [
            "Tap $4.5B SAM through university career center B2B licenses."
        ],
        "threats": [
            "Incumbent prep platforms can bundle generic LLM mock feedback."
        ],
        "business_risks": [
            {"description": "Seasonal B2C churn spikes once students land full-time offers."}
        ],
        "technical_risks": [
            "ASR and LLM rubric drift across non-native accents or niche system-design topics."
        ],
        "market_risks": [
            "College student price sensitivity slows freemium-to-paid conversion."
        ],
        "regulatory_risks": [
            "FERPA and GDPR compliance required when storing recorded student interviews."
        ],
        "risk_severity": {
            "business_risk": "Medium",
            "technical_risk": "Medium",
            "market_risk": "High",
            "regulatory_risk": "Medium",
        },
        "risk_mitigation_recommendations": [
            "Prioritize annual campus career center licensing to smooth seasonal consumer churn."
        ],
        "overall_strategic_summary": "Strong cost advantage over $225/session coaching, contingent on B2B campus distribution.",
    }

    agent = SWOTAgent(service=mock_llm)
    output = agent.execute(MOCK_IDEA, market_data=MOCK_MARKET, competitor_data=MOCK_COMPETITORS)

    mock_llm.generate_structured_json_sync.assert_called_once()
    call_kwargs = mock_llm.generate_structured_json_sync.call_args.kwargs
    assert call_kwargs["system_prompt"] == SWOT_RISK_ANALYSIS_PROMPT
    assert "InterviewPrep AI" in call_kwargs["user_prompt"]
    assert "Interviewing.io" in call_kwargs["user_prompt"]
    assert "$4.5B" in call_kwargs["user_prompt"]

    # Case-insensitive duplicate bullets must be deduplicated cleanly
    assert len(output["strengths"]) == 1
    assert output["business_risks"] == [
        "Seasonal B2C churn spikes once students land full-time offers."
    ]

    # Output conforms strictly to SWOTRiskOutput schema
    validated = SWOTRiskOutput(**output)
    assert isinstance(validated.risk_severity, dict)
    assert validated.risk_severity["market_risk"] == "High"


def test_swot_agent_handles_missing_market_and_competitor_context():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "strengths": ["Clear problem focus on student interview anxiety"],
        "weaknesses": ["Unvalidated market size and competitor pricing"],
        "opportunities": ["Target campus career prep clubs"],
        "threats": ["Generic LLM chatbots offering free Q&A"],
        "business_risks": ["Unproven willingness to pay"],
        "technical_risks": ["Inconsistent grading prompts"],
        "market_risks": ["Short user lifecycle"],
        "regulatory_risks": ["Audio/video consent storage"],
        "risk_severity": "Moderate",
        "risk_mitigation_recommendations": ["Run 20-student beta before full launch"],
        "overall_strategic_summary": "Promising concept needing quantitative market benchmarking.",
    }

    agent = SWOTAgent(service=mock_llm)
    output = agent.execute(MOCK_IDEA, market_data=None, competitor_data={})

    user_prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Market analysis data not available." in user_prompt
    assert "Competitor analysis data not available." in user_prompt
    assert output["risk_severity"] == "Moderate"
    assert len(output["strengths"]) == 1


@pytest.mark.parametrize(
    ("bad_input", "expected_exc"),
    [
        ("not a dict", TypeError),
        ({}, ValueError),
    ],
)
def test_swot_agent_rejects_invalid_idea_input(bad_input, expected_exc):
    agent = SWOTAgent(service=MagicMock())
    with pytest.raises(expected_exc):
        agent.execute(bad_input)


@pytest.mark.parametrize(
    ("bad_llm_output", "expected_exc"),
    [
        (["unexpected", "list"], TypeError),
        ({}, ValueError),
        ({"unrelated": "payload"}, ValueError),
    ],
)
def test_swot_agent_rejects_invalid_llm_response(bad_llm_output, expected_exc):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = bad_llm_output
    agent = SWOTAgent(service=mock_llm)

    with pytest.raises(expected_exc):
        agent.execute(MOCK_IDEA)


def test_swot_agent_propagates_llm_configuration_error():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = LLMConfigurationError("GROQ_API_KEY missing")
    agent = SWOTAgent(service=mock_llm)

    with pytest.raises(LLMConfigurationError):
        agent.execute(MOCK_IDEA, market_data=MOCK_MARKET, competitor_data=MOCK_COMPETITORS)


def test_report_agent_integrates_swot_output_and_graceful_fallback():
    report_agent = ReportAgent()
    swot_payload = {
        "strengths": ["Cost edge over $225/session coaches"],
        "weaknesses": ["No established hiring partner network"],
        "opportunities": ["B2B university career center contracts"],
        "threats": ["Big Tech free AI coaching tools"],
        "business_risks": ["High post-graduation churn"],
        "technical_risks": ["Scoring hallucination on niche prompts"],
        "market_risks": ["Student budget ceiling"],
        "regulatory_risks": ["FERPA audio storage rules"],
        "risk_severity": {
            "business_risk": "Medium",
            "technical_risk": "Medium",
            "market_risk": "High",
            "regulatory_risk": "Low",
        },
        "risk_mitigation_recommendations": ["Bundle campus-wide semester passes"],
        "overall_strategic_summary": "Viable B2B2C opportunity if campus distribution lowers CAC.",
    }

    full_report = report_agent.compile_report(
        extracted_idea=MOCK_IDEA,
        market_data=MOCK_MARKET,
        competitor_data=MOCK_COMPETITORS,
        swot_data=swot_payload,
        search_snippets=[],
    )
    assert full_report["swot_analysis"]["strengths"] == swot_payload["strengths"]
    assert full_report["swot"]["weaknesses"] == swot_payload["weaknesses"]
    assert full_report["swot"]["threats"] == swot_payload["threats"]
    assert "High post-graduation churn" in full_report["risks"]
    assert "Scoring hallucination on niche prompts" in full_report["risks"]
    assert "Risk Mitigation: Bundle campus-wide semester passes" in full_report["recommendations"]
    assert "Viable B2B2C opportunity" in full_report["final_conclusion"]

    # Fallback when SWOTAgent fails gracefully (empty swot_data dict)
    fallback_report = report_agent.compile_report(
        extracted_idea=MOCK_IDEA,
        market_data=MOCK_MARKET,
        competitor_data=MOCK_COMPETITORS,
        swot_data={},
        search_snippets=[],
    )
    assert len(fallback_report["swot_analysis"]["strengths"]) >= 1
    assert len(fallback_report["risks"]) >= 1
    assert json.loads(json.dumps(fallback_report))  # JSON-serializable check
=======

from app.agents.swot_agent import SWOTAgent

def test_swot_agent_returns_all_four_categories():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={
            "startup_name": "PrepAI",
            "industry": "Education",
            "target_customers": "College Students",
            "business_model": "Freemium",
        },
        market_data={},
        competitor_data={},
    )

    assert set(result.keys()) == {
        "strengths",
        "weaknesses",
        "opportunities",
        "threats",
    }

def test_swot_agent_returns_three_points_per_category():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={"startup_name": "PrepAI"},
        market_data={},
        competitor_data={},
    )

    for category in ["strengths", "weaknesses", "opportunities", "threats"]:
        assert len(result[category]) == 3

def test_swot_agent_uses_startup_details():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={
            "startup_name": "PrepAI",
            "industry": "Education",
            "target_customers": "College Students",
            "business_model": "Freemium",
        },
        market_data={},
        competitor_data={},
    )

    assert any("College Students" in point for point in result["strengths"])
    assert any("Freemium" in point for point in result["strengths"])
    assert any("Education" in point for point in result["opportunities"])

def test_swot_agent_uses_default_values():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={},
        market_data={},
        competitor_data={},
    )

    assert any("Target users" in point for point in result["strengths"])
    assert any("SaaS Subscription" in point for point in result["strengths"])
    assert any("Technology" in point for point in result["opportunities"])

def test_swot_agent_handles_empty_market_and_competitor_data():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={"startup_name": "Test Startup"},
        market_data={},
        competitor_data={},
    )

    assert isinstance(result, dict)
    assert all(isinstance(points, list) for points in result.values())

def test_swot_agent_accepts_custom_service():
    class DummyLLMService:
        pass

    service = DummyLLMService()
    agent = SWOTAgent(service=service)

    assert agent.llm_service is service
>>>>>>> 7c45482aabaedfac8183ef0004f3b90df99cb248
