"""Unit, conversation context, endpoint, and integration tests for Conversational Advisor."""

import logging
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from app.agents.advisor_agent import AdvisorAgent
from app.agents.orchestrator import PipelineContext
from app.main import app
from app.prompt import CONVERSATIONAL_ADVISOR_PROMPT
from app.schemas.idea_schema import (
    ConversationalAdvisorOutput,
    GoToMarketStrategyOutput,
    GTMAcquisitionChannel,
    GTMCustomerProfile,
    GTMPricingStrategy,
    GTMStrategyHighlight,
    MVPFeatureItem,
    MVPRecommendationOutput,
)
from app.services.advisor_service import AdvisorService, AdvisorSessionNotFoundError
from app.services.llm_service import LLMConfigurationError

SAMPLE_PIPELINE_CONTEXT = PipelineContext(
    original_idea="I want to build an AI platform that helps students prepare for interviews.",
    consolidated_idea={
        "startup_name": "InterviewPrep AI",
        "industry": "EdTech & Career Tech",
        "problem_statement": "Students lack affordable realistic interview practice.",
        "proposed_solution": "AI mock interviewer with STAR and coding rubric feedback.",
        "target_customers": "College seniors and recent graduates",
        "business_model": "Freemium + University B2B pilots",
        "value_proposition": "Unlimited realistic practice at <10% live coaching cost.",
    },
    search_results=[
        {
            "title": "Interviewing.io Official Pricing",
            "url": "https://interviewing.io",
            "content": "Technical mock interviews with FAANG engineers starting around $225 per session.",
            "score": 0.95,
        }
    ],
    market_analysis={
        "tam": "$96.7B Global EdTech Market",
        "sam": "$4.5B Career & Skills Prep",
        "som": "$220M North America Campus Segment",
        "cagr": "12.1%",
        "trends": ["AI coaching adoption"],
    },
    competitor_analysis={
        "direct_competitors": [
            {
                "name": "Interviewing.io",
                "offering": "Mock technical interviews with FAANG engineers",
                "pricing": "$225/session",
                "market_position": "Premium live marketplace",
                "strengths": ["Senior engineer interviewers"],
                "weaknesses": ["Expensive per-session cost for students"],
                "source": "https://interviewing.io",
            },
            {
                "name": "Pramp",
                "offering": "Peer-to-peer mock interviews",
                "pricing": "Freemium credits",
                "market_position": "Budget peer network",
                "strengths": ["Free tier"],
                "weaknesses": ["Inconsistent peer interviewer quality"],
                "source": "https://pramp.com",
            },
        ],
        "market_gap": "Consistent AI scoring plus behavioral STAR coaching at student prices",
        "defensive_moats": ["University career-center rubric telemetry"],
    },
    swot_analysis={
        "strengths": ["Low marginal inference cost vs $225/session human coaching"],
        "weaknesses": ["Unproven brand credibility at launch"],
        "opportunities": ["Campus career center licensing"],
        "threats": ["Incumbents adding basic LLM scoring"],
    },
    mvp_recommendations=MVPRecommendationOutput(
        core_value_proposition="Instant STAR + coding rubric feedback on mock interviews.",
        must_have_features=[
            MVPFeatureItem(
                name="Interactive AI Mock Runner",
                description="Timed role-specific mock sessions with structured grading.",
                reasoning="Exploits Interviewing.io cost gap and Pramp consistency gap.",
            )
        ],
    ),
    gtm_strategy=GoToMarketStrategyOutput(
        executive_gtm_summary=GTMStrategyHighlight(
            statement="Launch via university CS clubs before pitching career centers.",
            reasoning="Low CAC access to dense senior cohorts.",
        ),
        ideal_customer_profile=GTMCustomerProfile(
            persona_name="Final-Year CS Student",
            demographics_and_role="Senior applying to SWE internships with <$25/mo budget.",
            reasoning="Acute prep urgency and budget sensitivity.",
        ),
        beachhead_market=GTMStrategyHighlight(
            statement="Top-50 university engineering career cohorts.",
            reasoning="Concentrated organic referral loop.",
        ),
        positioning_statement=GTMStrategyHighlight(
            statement="24/7 rubric-scored interview coaching unlike $225/session Interviewing.io.",
            reasoning="Directly leverages incumbent pricing weakness.",
        ),
        unique_selling_proposition=GTMStrategyHighlight(
            statement="Consistent behavioral + technical AI feedback for $15/mo.",
            reasoning="Fixes Pramp inconsistency and Interviewing.io cost.",
        ),
        pricing_strategy=GTMPricingStrategy(
            model="Freemium Tiered SaaS",
            recommended_tiers=["Free (2 mocks)", "Pro Student ($15/mo)"],
            reasoning="Calibrated to student discretionary budgets.",
        ),
        customer_acquisition_channels=[
            GTMAcquisitionChannel(
                channel="University Career Clubs",
                tactic="Co-host mock interview workshops.",
                expected_cac_profile="Low",
                reasoning="Direct captive audience.",
            )
        ],
    ),
)


def test_advisor_agent_answers_using_cached_context_and_logs(caplog):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "answer": "**Interviewing.io** is strongest in live FAANG credibility, while **Pramp** offers peer mocks. However, Interviewing.io charges **$225/session**, leaving students underserved.",
        "referenced_sections": ["Competitor Analysis", "SWOT Analysis", "Competitor Analysis"],
        "actionable_next_steps": [
            "Position your $15/mo Pro Student tier explicitly against Interviewing.io's $225/session fee.",
            "Highlight consistent AI STAR grading where Pramp's peer quality varies.",
        ],
        "follow_up_prompts": [
            "How should we structure the first campus workshop pilot?",
            "What MVP metrics prove students trust the AI rubric?",
        ],
    }

    agent = AdvisorAgent(service=mock_llm)
    context_dict = AdvisorService.build_advisor_context(SAMPLE_PIPELINE_CONTEXT)

    with caplog.at_level(logging.INFO):
        output = agent.execute(
            question="Which competitor is strongest?",
            advisor_context=context_dict,
            conversation_history=[],
            session_id="idea_demo01",
        )

    assert isinstance(output, ConversationalAdvisorOutput)
    assert output.success is True
    assert "Interviewing.io" in output.answer
    assert output.referenced_sections == ["Competitor Analysis", "SWOT Analysis"]
    assert len(output.actionable_next_steps) == 2
    assert len(output.follow_up_questions) == 2
    assert output.follow_up_prompts == output.follow_up_questions

    call_kwargs = mock_llm.generate_structured_json_sync.call_args.kwargs
    assert call_kwargs["system_prompt"] == CONVERSATIONAL_ADVISOR_PROMPT
    assert call_kwargs["max_tokens"] == 1500
    assert "$96.7B" in call_kwargs["user_prompt"]
    assert "Interviewing.io Official Pricing" in call_kwargs["user_prompt"]
    assert "University Career Clubs" in call_kwargs["user_prompt"]

    logs = "\n".join(rec.getMessage() for rec in caplog.records)
    assert "[AdvisorAgent] Started answering question" in logs
    assert "[AdvisorAgent] Generating advisor response" in logs
    assert "[AdvisorAgent] Completed" in logs
    assert "duration=" in logs


@pytest.mark.parametrize(
    ("bad_q", "bad_ctx", "expected_exc"),
    [
        (123, {"a": 1}, TypeError),
        ("   ", {"a": 1}, ValueError),
        ("What is the pricing?", "not-a-dict", TypeError),
        ("What is the pricing?", {}, ValueError),
    ],
)
def test_advisor_agent_validates_inputs(bad_q, bad_ctx, expected_exc):
    agent = AdvisorAgent(service=MagicMock())
    with pytest.raises(expected_exc):
        agent.execute(question=bad_q, advisor_context=bad_ctx)


@pytest.mark.parametrize(
    ("bad_llm_out", "expected_exc"),
    [
        (["unexpected"], TypeError),
        ({}, ValueError),
        ({"referenced_sections": ["SWOT Analysis"]}, ValueError),
    ],
)
def test_advisor_agent_rejects_invalid_llm_output(bad_llm_out, expected_exc):
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = bad_llm_out
    agent = AdvisorAgent(service=mock_llm)

    with pytest.raises(expected_exc):
        agent.execute(question="Explain risks", advisor_context={"startup_idea": {"startup_name": "Test"}})


def test_advisor_agent_propagates_llm_configuration_error():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = LLMConfigurationError("GROQ_API_KEY missing")
    agent = AdvisorAgent(service=mock_llm)

    with pytest.raises(LLMConfigurationError):
        agent.execute(question="Explain risks", advisor_context={"startup_idea": {"startup_name": "Test"}})


def test_advisor_service_caches_pipeline_context_and_tracks_conversation_history():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = [
        {
            "answer": "Interviewing.io is the strongest technical incumbent at $225/session.",
            "referenced_sections": ["Competitor Analysis"],
            "actionable_next_steps": ["Target budget-constrained CS seniors first."],
            "follow_up_prompts": ["How should we price our Pro tier?"],
        },
        {
            "answer": "Based on the stored pricing strategy, anchor at $15/mo ($150/yr) after 2 free mocks.",
            "referenced_sections": ["Go-To-Market Strategy", "Market Analysis"],
            "actionable_next_steps": ["Test $15/mo pricing with 3 university clubs."],
            "follow_up_prompts": ["What churn rate should we target?"],
        },
        {
            "answer": "Your core value is delivering affordable AI mock interviews.",
            "referenced_sections": ["Startup Idea"],
            "actionable_next_steps": ["Launch a beta pilot with 20 seniors."],
            "follow_up_prompts": ["What is our pricing tier?"],
        },
    ]

    service = AdvisorService(agent=AdvisorAgent(service=mock_llm), max_sessions=2, max_history_messages=4)
    stored = service.store_session("idea_sess1", pipeline_context=SAMPLE_PIPELINE_CONTEXT)

    assert stored["startup_idea"]["startup_name"] == "InterviewPrep AI"
    assert SAMPLE_PIPELINE_CONTEXT.advisor_context == stored

    # Turn 1
    reply1 = service.chat("idea_sess1", "Which competitor is strongest?")
    assert "Interviewing.io" in reply1.answer
    assert len(service.get_history("idea_sess1")) == 2

    # Turn 2 must receive Turn 1 conversation history automatically
    reply2 = service.chat("idea_sess1", "How should we price against them?")
    assert "$15/mo" in reply2.answer
    second_prompt = mock_llm.generate_structured_json_sync.call_args_list[1].kwargs["user_prompt"]
    assert "Which competitor is strongest?" in second_prompt
    assert "Interviewing.io is the strongest technical incumbent" in second_prompt

    # Missing session without report_context raises AdvisorSessionNotFoundError
    with pytest.raises(AdvisorSessionNotFoundError):
        service.chat("nonexistent_session", "Hello?")

    # Fallback hydration from report_context works cleanly when session cache missed
    reply_fallback = service.chat(
        "idea_rehydrated",
        "What is our core value?",
        report_context={"title": "InterviewPrep AI", "executive_summary": "Affordable AI mock interviews."},
    )
    assert reply_fallback.answer
    assert service.get_session("idea_rehydrated") is not None


def test_advisor_chat_endpoint_uses_cached_context_and_never_reruns_upstream_agents():
    client = TestClient(app)

    mock_idea = {
        "startup_name": "InterviewPrep AI",
        "industry": "EdTech & Career Tech",
        "problem_statement": "Students lack affordable mock interview coaching.",
        "proposed_solution": "AI mock interviewer with rubric feedback.",
        "target_customers": "College seniors",
        "business_model": "Freemium SaaS",
        "value_proposition": "24/7 AI mock interviews.",
    }
    mock_search = [
        {"title": "Interviewing.io", "url": "https://interviewing.io", "content": "Tech interviews", "score": 0.9}
    ]
    mock_market = {"tam": "$96.7B", "sam": "$4.5B", "som": "$220M", "cagr": "12.1%"}
    mock_comp = {
        "direct_competitors": [{"name": "Interviewing.io", "pricing": "$225/session", "weaknesses": ["High price"]}],
        "market_gap": "Affordable behavioral + coding AI feedback",
        "defensive_moats": ["Campus progress analytics"],
    }
    mock_swot = {"strengths": ["Low cost"], "weaknesses": ["Low initial trust"], "opportunities": ["Campus clubs"], "threats": ["Incumbents"]}

    mock_advisor_llm_response = {
        "answer": "**Interviewing.io** is your highest-profile technical competitor, priced at $225/session. Leverage your **$15/mo** tier and campus club channels.",
        "referenced_sections": ["Competitor Analysis", "Go-To-Market Strategy"],
        "actionable_next_steps": ["Pilot with 2 campus career clubs this month."],
        "follow_up_prompts": ["Which MVP feature validates fastest?"],
    }

    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.idea_agent.extract_idea", return_value=mock_idea) as m_idea,
        patch("app.api.routes.idea.search_agent.execute", return_value=mock_search) as m_search,
        patch("app.api.routes.idea.market_agent.execute", return_value=mock_market) as m_market,
        patch("app.api.routes.idea.competitor_agent.execute", return_value=mock_comp) as m_comp,
        patch("app.api.routes.idea.swot_agent.execute", return_value=mock_swot) as m_swot,
        patch("app.api.routes.idea.mvp_agent.execute", return_value=SAMPLE_PIPELINE_CONTEXT.mvp_recommendations) as m_mvp,
        patch("app.api.routes.idea.gtm_agent.execute", return_value=SAMPLE_PIPELINE_CONTEXT.gtm_strategy) as m_gtm,
        patch("app.services.advisor_service.advisor_service.advisor_agent.llm_service.generate_structured_json_sync", return_value=mock_advisor_llm_response) as m_adv_llm,
    ):
        # 1. Run full validation pipeline once
        val_res = client.post(
            "/api/v1/idea/validate",
            json={"idea": "I want to build an AI platform that helps students prepare for interviews."},
        )
        assert val_res.status_code == 200
        session_id = val_res.json()["data"]["id"]

        # 2. Ask advisor follow-up via both /advisor/chat and /api/v1/advisor/chat
        chat_res_root = client.post(
            "/advisor/chat",
            json={"session_id": session_id, "message": "Which competitor is strongest?"},
        )
        assert chat_res_root.status_code == 200
        body = chat_res_root.json()
        assert set(body.keys()) == {
            "success",
            "answer",
            "referenced_sections",
            "actionable_next_steps",
            "follow_up_questions",
            "follow_up_prompts",
        }
        assert body["success"] is True
        assert "Interviewing.io" in body["answer"]

        chat_res_v1 = client.post(
            "/api/v1/advisor/chat",
            json={"session_id": session_id, "message": "How do we acquire the first 100 users?"},
        )
        assert chat_res_v1.status_code == 200

        # Confirm zero upstream agents were re-run during advisor calls
        assert m_idea.call_count == 1
        assert m_search.call_count == 1
        assert m_market.call_count == 1
        assert m_comp.call_count == 1
        assert m_swot.call_count == 1
        assert m_mvp.call_count == 1
        assert m_gtm.call_count == 1
        assert m_adv_llm.call_count == 2

        # 3. Inspect and clear cached session history (retaining context)
        sess_res = client.get(f"/advisor/session/{session_id}")
        assert sess_res.status_code == 200
        assert sess_res.json()["exists"] is True
        assert sess_res.json()["history_count"] == 4
        assistant_turn = sess_res.json()["history"][1]
        assert assistant_turn["referenced_sections"] == ["Competitor Analysis", "Go-To-Market Strategy"]
        assert assistant_turn["actionable_next_steps"] == ["Pilot with 2 campus career clubs this month."]
        assert assistant_turn["follow_up_questions"] == ["Which MVP feature validates fastest?"]

        del_res = client.delete(f"/api/v1/advisor/session/{session_id}")
        assert del_res.status_code == 200
        assert del_res.json()["cleared"] is True
        assert client.get(f"/advisor/session/{session_id}").json()["history_count"] == 0


def test_advisor_long_conversation_sliding_history_and_timeout_handling():
    # Verify bounded sliding history across 12 sequential turns (24 messages capped at max_history_messages=8)
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "answer": "Follow-up strategic guidance grounded in the cached dossier.",
        "referenced_sections": ["Market Analysis"],
        "actionable_next_steps": ["Validate pricing with 10 students."],
        "follow_up_questions": ["What next risk applies?"],
    }
    service = AdvisorService(agent=AdvisorAgent(service=mock_llm), max_history_messages=8)
    service.store_session("idea_long", pipeline_context=SAMPLE_PIPELINE_CONTEXT)

    for idx in range(12):
        reply = service.chat("idea_long", f"Turn {idx} question about GTM")
        assert reply.success is True

    history = service.get_history("idea_long")
    assert len(history) == 8
    assert "Turn 11" in history[-2]["content"]

    # Verify LLM timeout returns graceful 502 error envelope without crashing API
    client = TestClient(app)
    with patch(
        "app.api.routes.advisor.advisor_service.chat",
        side_effect=TimeoutError("Groq upstream request timed out after 30s"),
    ):
        res_timeout = client.post(
            "/api/v1/advisor/chat",
            json={"session_id": "idea_long", "message": "Summarize my launch risks"},
        )
        assert res_timeout.status_code == 502
        assert "could not generate a response" in res_timeout.json()["error"].lower()


def test_advisor_chat_endpoint_error_responses():
    client = TestClient(app)

    # Unknown session without report_context -> 404
    res_404 = client.post(
        "/advisor/chat",
        json={"session_id": "missing_session_999", "message": "Who are our competitors?"},
    )
    assert res_404.status_code == 404

    # Blank message -> 422
    res_422 = client.post(
        "/advisor/chat",
        json={"session_id": "missing_session_999", "message": "   "},
    )
    assert res_422.status_code == 422


def test_advisor_rehydration_preserves_full_mvp_gtm_search_and_dict_answers():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "answer": {"summary": "Prioritize Interactive AI Mock Runner in Phase 1."},
        "referenced_sections": ["MVP Recommendations", "Go-To-Market Strategy"],
        "actionable_next_steps": [{"step": "Launch Beta in Weeks 3-4."}],
        "follow_up_questions": [{"question": "What is our Months 4-6 milestone?"}],
    }
    service = AdvisorService(agent=AdvisorAgent(service=mock_llm))

    report_snapshot = {
        "id": "idea_rehydrate_rich",
        "title": "InterviewPrep AI",
        "industry": "EdTech & Career Tech",
        "risks": ["Incumbent bundling"],
        "advisor_context": {
            "startup_idea": {"startup_name": "InterviewPrep AI", "original_idea": "AI mock interviews for students"},
            "search_results": [{"title": "Interviewing.io", "url": "https://interviewing.io", "snippet": "$225/session"}],
        },
        "mvp_recommendations": {
            "core_value_proposition": "Instant mock interview feedback.",
            "must_have_features": [
                {"name": "Feature 1", "implementation_effort": "Low", "description": "d1", "reasoning": "r1"},
                {"name": "Feature 2", "implementation_effort": "Low", "description": "d2", "reasoning": "r2"},
                {"name": "Feature 3", "implementation_effort": "Medium", "description": "d3", "reasoning": "r3"},
                {"name": "Feature 4", "implementation_effort": "Medium", "description": "d4", "reasoning": "r4"},
                {"name": "Feature 5", "implementation_effort": "Medium", "description": "d5", "reasoning": "r5"},
            ],
            "recommended_development_priority": [{"phase": "Phase 1", "focus": "Core mock runner"}],
            "success_criteria": [{"criterion": "50 weekly active students"}],
        },
        "gtm_strategy": {
            "executive_gtm_summary": {"statement": "Start in campus CS clubs."},
            "customer_segments": [{"segment": "CS Seniors", "priority": "Primary"}],
            "marketing_strategy": [{"pillar": "Campus Workshops", "description": "Weekly mock sessions"}],
            "sales_strategy": [{"pillar": "Self-Serve Freemium", "description": "Upgrade after 2 mocks"}],
            "launch_plan": [{"phase": "Private Beta (Weeks 3-4)", "objectives": ["Onboard 50 seniors"]}],
            "growth_roadmap": [{"timeframe": "Months 4-6", "milestone": "3 university pilots"}],
            "success_metrics": [{"metric": "Trial-to-Pro", "threshold": ">= 8%"}],
        },
    }

    reply = service.chat("idea_rehydrate_rich", "What should I build first?", report_context=report_snapshot)
    assert reply.answer == "Prioritize Interactive AI Mock Runner in Phase 1."
    assert reply.actionable_next_steps == ["Launch Beta in Weeks 3-4."]
    assert reply.follow_up_questions == ["What is our Months 4-6 milestone?"]

    prompt_sent = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Feature 5" in prompt_sent
    assert "Core mock runner" in prompt_sent
    assert "50 weekly active students" in prompt_sent
    assert "Private Beta (Weeks 3-4)" in prompt_sent
    assert "3 university pilots" in prompt_sent
    assert "Interviewing.io" in prompt_sent
    assert "AI mock interviews for students" in prompt_sent

    # GET /api/v1/idea/{id} must also hydrate a usable advisor session
    client = TestClient(app)
    get_res = client.get("/api/v1/idea/idea_lookup_smoke")
    assert get_res.status_code == 200
    assert isinstance(get_res.json()["data"]["advisor_context"], dict)
    with patch(
        "app.services.advisor_service.advisor_service.advisor_agent.llm_service.generate_structured_json_sync",
        return_value={
            "answer": "Grounded answer from retrieved report.",
            "referenced_sections": ["Market Analysis"],
            "actionable_next_steps": ["Validate pricing"],
            "follow_up_questions": ["What next?"],
        },
    ):
        chat_after_get = client.post(
            "/api/v1/advisor/chat",
            json={"session_id": "idea_lookup_smoke", "message": "What is my TAM?"},
        )
        assert chat_after_get.status_code == 200
        assert "Grounded answer" in chat_after_get.json()["answer"]
