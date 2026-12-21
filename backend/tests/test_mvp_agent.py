"""Unit, integration, and failure tests for MVPRecommendationAgent."""

import logging
from unittest.mock import MagicMock

import pytest

from app.agents.mvp_agent import MVPRecommendationAgent
from app.agents.orchestrator import ValidationOrchestrator
from app.prompt import MVP_RECOMMENDATION_PROMPT
from app.schemas.idea_schema import (
    MVPDevelopmentPhase,
    MVPFeatureItem,
    MVPRecommendationOutput,
    MVPSuccessCriterion,
    MVPTechStackItem,
    MVPValidationMetric,
)
from app.services.llm_service import LLMConfigurationError

MOCK_IDEA = {
    "startup_name": "InterviewPrep AI",
    "industry": "EdTech & Career Tech",
    "problem_statement": "Students lack affordable, personalized mock interview practice.",
    "proposed_solution": "AI-guided behavioral and technical mock interviews with instant rubric feedback.",
    "target_customers": "College seniors and recent graduates",
    "business_model": "Freemium B2C subscription + university career center B2B licensing",
    "value_proposition": "24/7 personalized interview simulations at 1/10th live coaching cost.",
}

MOCK_MARKET = {
    "industry": "EdTech & Career Tech",
    "market_size": "$96.7B Global EdTech Market",
    "growth_rate": "12.1% CAGR",
    "customer_segments": ["College Seniors", "Bootcamp Grads"],
    "trends": ["AI interview coaching adoption"],
    "opportunities": ["Campus career center partnerships"],
    "challenges": ["Student price sensitivity"],
}

MOCK_COMPETITORS = {
    "direct_competitors": [
        {
            "name": "Interviewing.io",
            "offering": "Mock technical interviews with FAANG engineers",
            "pricing": "$225/session",
            "strengths": ["Real senior engineer interviewers"],
            "weaknesses": ["High per-session pricing for students"],
        }
    ],
    "market_gaps": ["Affordable combined behavioral and live coding AI drills"],
    "unique_opportunities": ["University career center rubric templates"],
    "defensive_moats": ["Longitudinal student readiness analytics"],
    "comparison_summary": "Undercuts $225/session human mocks with scalable AI simulations.",
}

MOCK_SWOT = {
    "strengths": ["24/7 low-cost AI feedback addresses Interviewing.io pricing gap"],
    "weaknesses": ["Lack of employer brand trust relative to established platforms"],
    "opportunities": ["Campus career center B2B2C licensing across $4.5B SAM"],
    "threats": ["Incumbents adding low-cost LLM feedback wrappers"],
    "technical_risks": ["LLM rubric drift across diverse student responses"],
    "business_risks": ["Seasonal student churn post-graduation"],
    "risk_mitigation_recommendations": ["Launch 50-student campus pilot with curated rubrics"],
    "overall_strategic_summary": "Strong B2B2C upside if initial AI rubric accuracy earns pilot trust.",
}

FULL_LLM_RESPONSE = {
    "core_value_proposition": "Deliver unlimited AI-graded behavioral and coding mock interviews at student-friendly cost.",
    "must_have_features": [
        {
            "name": "Timed Behavioral & Coding AI Mock Runner",
            "description": "Guided role-specific interview prompt session with voice/text or code capture.",
            "reasoning": "Directly solves student practice access gaps without $225/session coach fees.",
            "priority": "Must Have",
            "implementation_effort": "Medium",
        },
        {
            "name": "Structured STAR & Code Rubric Feedback",
            "description": "Scores clarity, structure, and correctness immediately after each question.",
            "reasoning": "Addresses SWOT technical risk of generic AI feedback and fills competitor gap.",
            "priority": "Must Have",
            "implementation_effort": "Medium",
        },
    ],
    "should_have_features": [
        {
            "name": "Timed Behavioral & Coding AI Mock Runner",
            "description": "Duplicate entry to test cross-bucket deduplication.",
            "reasoning": "Should be ignored because already present in Must Have.",
            "priority": "Should Have",
            "implementation_effort": "Low",
        },
        {
            "name": "Longitudinal Progress & Weak-Area Tracker",
            "description": "Tracks repeated session score trends across core competencies.",
            "reasoning": "Builds switching barriers and validates repeat practice value hypothesis.",
            "priority": "Should Have",
            "implementation_effort": "Low",
        },
    ],
    "could_have_features": [
        {
            "name": "Peer Practice Prompt Sharing",
            "description": "Share custom interview prompt packs with study groups.",
            "reasoning": "Low-cost organic campus referral loop deferred until core loop retains users.",
            "priority": "Could Have",
            "implementation_effort": "Low",
        }
    ],
    "wont_have_features": [
        {
            "name": "Enterprise ATS & Workday Bi-Directional Sync",
            "description": "Deep HRIS/ATS webhook synchronization.",
            "reasoning": "Premature enterprise complexity before validating student retention metrics.",
            "priority": "Won't Have",
            "implementation_effort": "High",
        }
    ],
    "recommended_development_priority": [
        {
            "phase": "Phase 1 (Weeks 1-3): Core Mock Loop & Rubric Engine",
            "focus": "Ship role-based Q&A runner + structured scoring pipeline.",
            "reasoning": "De-risks AI grading accuracy highlighted in SWOT technical risks first.",
        },
        {
            "phase": "Phase 2 (Weeks 4-6): Progress Tracking & Pilot Onboarding",
            "focus": "Add session history analytics and campus beta cohort tracking.",
            "reasoning": "Enables quantitative retention validation across 50 pilot students.",
        },
    ],
    "suggested_tech_stack": [
        {
            "layer": "Frontend",
            "technology": "React + Vite + Tailwind CSS",
            "reasoning": "Fast component iteration with responsive desktop/mobile support.",
        },
        {
            "layer": "Backend",
            "technology": "FastAPI + Python",
            "reasoning": "Clean async/REST API orchestration for LLM grading workflows.",
        },
        {
            "layer": "AI / ML",
            "technology": "Groq LLM Inference + Structured Rubric Prompts",
            "reasoning": "Low-latency feedback keeps interactive mock sessions responsive.",
        },
    ],
    "estimated_mvp_timeline": "6 weeks across 2 iterative 3-week build-and-pilot sprints",
    "validation_metrics": [
        {
            "metric": "Weekly Mock Sessions Completed per Active Student",
            "target": ">= 3 completed sessions/week",
            "reasoning": "Demonstrates recurring interview preparation engagement beyond curiosity.",
        }
    ],
    "success_criteria": [
        {
            "criterion": ">= 40% of beta students return for a second mock week over week and rate rubric feedback >= 4/5",
            "reasoning": "Proves feedback quality warrants freemium-to-paid or campus pilot investment.",
        }
    ],
}


def test_mvp_agent_returns_strongly_typed_deduplicated_output(caplog):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = FULL_LLM_RESPONSE

    agent = MVPRecommendationAgent(service=mock_llm)
    with caplog.at_level(logging.INFO):
        result = agent.execute(
            MOCK_IDEA,
            market_data=MOCK_MARKET,
            competitor_data=MOCK_COMPETITORS,
            swot_data=MOCK_SWOT,
        )

    assert isinstance(result, MVPRecommendationOutput)
    mock_llm.generate_structured_json_sync.assert_called_once()
    call_kwargs = mock_llm.generate_structured_json_sync.call_args.kwargs
    assert call_kwargs["system_prompt"] == MVP_RECOMMENDATION_PROMPT
    assert "InterviewPrep AI" in call_kwargs["user_prompt"]
    assert "Interviewing.io" in call_kwargs["user_prompt"]
    assert "campus career center" in call_kwargs["user_prompt"].lower()

    assert len(result.must_have_features) == 2
    assert len(result.should_have_features) == 1
    assert all(isinstance(item, MVPFeatureItem) and item.reasoning for item in result.must_have_features)
    assert all(isinstance(item, MVPFeatureItem) and item.reasoning for item in result.should_have_features)
    assert all(isinstance(item, MVPFeatureItem) and item.reasoning for item in result.could_have_features)
    assert all(isinstance(item, MVPFeatureItem) and item.reasoning for item in result.wont_have_features)
    assert all(isinstance(item, MVPDevelopmentPhase) and item.reasoning for item in result.recommended_development_priority)
    assert all(isinstance(item, MVPTechStackItem) and item.reasoning for item in result.suggested_tech_stack)
    assert all(isinstance(item, MVPValidationMetric) and item.reasoning for item in result.validation_metrics)
    assert all(isinstance(item, MVPSuccessCriterion) and item.reasoning for item in result.success_criteria)
    assert "6 weeks" in result.estimated_mvp_timeline

    messages = "\n".join(record.getMessage() for record in caplog.records)
    assert "[MVPAgent] Started" in messages
    assert "[MVPAgent] Generating recommendations" in messages
    assert "[MVPAgent] Completed" in messages
    assert "duration=" in messages


def test_mvp_agent_handles_missing_market_competitor_and_swot_context():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "core_value_proposition": "Validate rapid AI mock interview drills for students.",
        "must_have_features": [
            {
                "name": "Text-Based Mock Q&A Loop",
                "description": "Ask role-specific interview prompts and grade answers.",
                "reasoning": "Minimum loop needed when competitor benchmarks are unavailable.",
                "implementation_effort": "Low",
            }
        ],
        "should_have_features": [],
        "could_have_features": [],
        "wont_have_features": [],
        "recommended_development_priority": ["Build core prompt runner before user accounts"],
        "suggested_tech_stack": ["FastAPI", "React"],
        "estimated_mvp_timeline_weeks": 4,
        "validation_metrics": ["Mock completion rate"],
        "success_criteria": ["25 active student completions in week 1"],
    }

    agent = MVPRecommendationAgent(service=mock_llm)
    result = agent.execute(MOCK_IDEA, market_data=None, competitor_data={}, swot_data=None)

    assert isinstance(result, MVPRecommendationOutput)
    user_prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Market analysis data not available." in user_prompt
    assert "Competitor analysis data not available." in user_prompt
    assert "SWOT analysis data not available." in user_prompt
    assert result.estimated_mvp_timeline == "4 weeks"
    assert len(result.recommended_development_priority) == 1
    assert len(result.suggested_tech_stack) == 2


@pytest.mark.parametrize(
    ("bad_input", "expected_exc"),
    [
        ("invalid string", TypeError),
        ({}, ValueError),
    ],
)
def test_mvp_agent_rejects_invalid_idea_input(bad_input, expected_exc):
    agent = MVPRecommendationAgent(service=MagicMock())
    with pytest.raises(expected_exc):
        agent.execute(bad_input)


@pytest.mark.parametrize(
    ("bad_llm_output", "expected_exc"),
    [
        (["unexpected"], TypeError),
        ({}, ValueError),
        ({"unrelated": "data"}, ValueError),
    ],
)
def test_mvp_agent_rejects_invalid_llm_response(bad_llm_output, expected_exc):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = bad_llm_output
    agent = MVPRecommendationAgent(service=mock_llm)

    with pytest.raises(expected_exc):
        agent.execute(MOCK_IDEA)


def test_mvp_agent_llm_failure_propagates_and_orchestrator_falls_back_gracefully():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = LLMConfigurationError("GROQ_API_KEY missing")
    failing_agent = MVPRecommendationAgent(service=mock_llm)

    with pytest.raises(LLMConfigurationError):
        failing_agent.execute(MOCK_IDEA)

    mock_idea = MagicMock()
    mock_search = MagicMock()
    mock_market = MagicMock()
    mock_comp = MagicMock()
    mock_swot = MagicMock()
    mock_mvp_llm = MagicMock()
    mock_mvp_llm.generate_structured_json_sync.side_effect = RuntimeError("Upstream Groq timeout")

    mock_idea.extract_idea.return_value = MOCK_IDEA
    mock_search.execute.return_value = [{"title": "Example", "url": "https://example.com", "content": "Info", "score": 0.9}]
    mock_market.execute.return_value = MOCK_MARKET
    mock_comp.execute.return_value = MOCK_COMPETITORS
    mock_swot.execute.return_value = MOCK_SWOT

    orch = ValidationOrchestrator(
        idea_agent_instance=mock_idea,
        search_agent_instance=mock_search,
        market_agent_instance=mock_market,
        competitor_agent_instance=mock_comp,
        swot_agent_instance=mock_swot,
        mvp_agent_instance=MVPRecommendationAgent(service=mock_mvp_llm),
        gtm_agent_instance=MagicMock(),
    )

    result = orch.run("AI interview preparation platform")
    assert result["status"] == "completed"
    assert result["swot_analysis"] == MOCK_SWOT
    assert result["mvp_recommendations"] is None
    assert "MVP Recommendation" in result["stage_timings"]
    assert any("MVP Recommendation" in warning for warning in result["warnings"])


def test_mvp_agent_normalizes_effort_sorts_buckets_and_caps_must_have_scope():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "core_value_proposition": "Validate automated interview practice loops.",
        "must_have_features": [
            {"name": "Heavy Feature", "description": "Complex", "reasoning": "Core", "effort": "hard"},
            {"name": "Quick Feature", "description": "Fast", "reasoning": "Core", "effort": "easy"},
            {"name": "Med Feature 1", "description": "Moderate", "reasoning": "Core", "effort": "moderate"},
            {"name": "Med Feature 2", "description": "Normal", "reasoning": "Core", "effort": "normal"},
            {"name": "Quick Feature 2", "description": "Small", "reasoning": "Core", "effort": "small"},
            {"name": "Overflow Feature", "description": "Extra", "reasoning": "Overflow", "effort": "quick"},
        ],
        "should_have_features": [
            {"name": "Existing Should", "description": "Near term", "reasoning": "Retention", "effort": "large"}
        ],
    }

    agent = MVPRecommendationAgent(service=mock_llm)
    output = agent.execute(MOCK_IDEA)

    # Sorted Low -> Medium -> High before capping to MAX_MUST_HAVE_FEATURES (5); High item demoted
    assert len(output.must_have_features) == 5
    assert [f.implementation_effort for f in output.must_have_features] == [
        "Low",
        "Low",
        "Low",
        "Medium",
        "Medium",
    ]
    demoted_names = [f.name for f in output.should_have_features]
    assert "Heavy Feature" in demoted_names
    assert any(f.implementation_effort == "High" and f.priority == "Should Have" for f in output.should_have_features)

    # Missing must-have features must raise ValueError
    mock_llm.generate_structured_json_sync.return_value = {
        "core_value_proposition": "Core value only",
        "must_have_features": [],
    }
    with pytest.raises(ValueError, match="Must Have"):
        agent.execute(MOCK_IDEA)


def test_mvp_agent_preserves_relative_order_on_effort_ties_and_tags_demoted_reasoning():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "core_value_proposition": "Lean interview MVP.",
        "must_have_features": [
            {"name": "Alpha Tie", "implementation_effort": "MEDIUM"},
            {"name": "Beta Tie", "implementation_effort": "moderate"},
            {"name": "Quick 1", "implementation_effort": "easy"},
            {"name": "Quick 2", "implementation_effort": "low"},
            {"name": "Quick 3", "implementation_effort": "quick"},
            {"name": "Demoted Complex", "implementation_effort": "complex"},
        ],
        "should_have_features": [
            {"name": "Existing Should", "implementation_effort": "Low"},
        ],
    }

    agent = MVPRecommendationAgent(service=mock_llm)
    result = agent.execute(MOCK_IDEA)

    assert [f.name for f in result.must_have_features] == [
        "Quick 1",
        "Quick 2",
        "Quick 3",
        "Alpha Tie",
        "Beta Tie",
    ]
    demoted = next(f for f in result.should_have_features if f.name == "Demoted Complex")
    assert demoted.priority == "Should Have"
    assert demoted.implementation_effort == "High"
    assert "Demoted from Must Have" in demoted.reasoning
