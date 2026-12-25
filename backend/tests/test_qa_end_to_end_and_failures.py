"""
M4.3 End-to-End QA, Input Validation & Failure Simulation Suite
================================================================
Covers:
- Step 1: Full API user journey (Health -> Validate -> Cached Get -> Advisor -> Feedback)
- Step 3: Input validation edge cases (empty, short, symbols-only, oversized, special chars, duplicate submits)
- Step 4: Simulated failures (LLM unavailable, Search API 502, invalid response, partial agent failure degradation)
"""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.idea_schema import ConversationalAdvisorOutput
from app.services.llm_service import LLMConfigurationError
from app.services.tavily_service import TavilySearchError


def test_full_api_user_journey_and_duplicate_submissions():
    """Verify Health -> Validate -> Get Cached Report -> Advisor -> Feedback -> Duplicate Resubmit."""
    client = TestClient(app)

    health = client.get("/api/v1/health/")
    assert health.status_code == 200
    assert health.json()["status"] == "healthy"

    mock_idea = {
        "startup_name": "MedBridge AI",
        "industry": "Healthcare AI",
        "problem_statement": "Clinics lose 90 min daily on manual symptom intake.",
        "proposed_solution": "Pre-visit smartphone triage writing structured SOAP notes.",
        "target_customers": "Independent medical clinics",
        "business_model": "SaaS $149/mo",
        "value_proposition": "Automated patient intake",
        "search_keywords": ["patient intake", "clinic triage"],
    }
    mock_search = [
        {"title": "Phreesia Pricing", "url": "https://www.phreesia.com", "content": "Hospital intake $350/mo.", "score": 0.9},
        {"title": "Healthcare Trends", "url": "https://www.healthbenchmarks.org", "content": "$7.8B market at 15% CAGR.", "score": 0.88},
    ]
    mock_market = {
        "tam": "$7.8B",
        "sam": "$1.6B",
        "som": "$95M",
        "cagr": "15% CAGR",
        "trends": ["Mobile intake growth"],
        "opportunities": ["SMB clinic adoption"],
        "market_demand_score": 85.0,
    }
    mock_comp = {
        "direct_competitors": [{"name": "Phreesia", "pricing": "$350/mo", "strengths": ["EHR scale"], "weaknesses": ["Expensive for SMB"], "source": "https://www.phreesia.com"}],
        "market_gap": "Self-serve SMB clinic workflow",
        "defensive_moats": ["Clinic triage telemetry"],
        "recommendation": "Launch with regional independent clinics.",
    }
    mock_advisor_out = ConversationalAdvisorOutput(
        answer="Start with SMS intake Flow before deep EHR write-back.",
        referenced_sections=["MVP Recommendations"],
        actionable_next_steps=["Pilot with 5 clinics."],
        follow_up_questions=["What are the HIPAA risks?"],
    )

    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.pipeline_orchestrator.idea_agent.extract_idea", return_value=mock_idea),
        patch("app.api.routes.idea.pipeline_orchestrator.search_agent.execute", return_value=mock_search),
        patch("app.api.routes.idea.pipeline_orchestrator.market_agent.execute", return_value=mock_market),
        patch("app.api.routes.idea.pipeline_orchestrator.competitor_agent.execute", return_value=mock_comp),
        patch("app.api.routes.idea.pipeline_orchestrator.swot_agent.execute", side_effect=RuntimeError("SWOT timeout")),
        patch("app.api.routes.idea.pipeline_orchestrator.mvp_agent.execute", side_effect=RuntimeError("MVP timeout")),
        patch("app.api.routes.idea.pipeline_orchestrator.gtm_agent.execute", side_effect=RuntimeError("GTM timeout")),
    ):
        # Supports special characters & Unicode smoothly + gracefully survives partial non-critical stage failures
        r1 = client.post(
            "/api/v1/idea/validate",
            json={"idea": "MedBridge AI — automated clinic triage & intake (€149/mo) with 90%+ accuracy!"},
        )
        assert r1.status_code == 200
        report = r1.json()["data"]
        rid = report["id"]
        assert report["title"] == "MedBridge AI"
        assert len(report["swot_analysis"]["strengths"]) > 0  # Graceful fallback SWOT preserved

        # Duplicate submission generates clean distinct session without crash
        r2 = client.post(
            "/api/v1/idea/validate",
            json={"idea": "MedBridge AI — automated clinic triage & intake (€149/mo) with 90%+ accuracy!"},
        )
        assert r2.status_code == 200
        assert r2.json()["data"]["id"] != rid

    # Retrieve cached report
    fetched = client.get(f"/api/v1/idea/{rid}")
    assert fetched.status_code == 200
    assert fetched.json()["data"]["id"] == rid

    # Cached Advisor turn (zero Tavily calls)
    with patch("app.services.advisor_service.advisor_service.advisor_agent.execute", return_value=mock_advisor_out):
        adv = client.post("/api/v1/advisor/chat", json={"session_id": rid, "message": "What should I build first?"})
    assert adv.status_code == 200
    assert "SMS intake" in adv.json()["answer"]

    # Feedback submission + retrieval
    fb = client.post("/api/v1/feedback/", json={"report_id": rid, "helpful": True, "rating": 5, "comment": "Accurate risk gap."})
    assert fb.status_code == 201
    fb_list = client.get(f"/api/v1/feedback/{rid}")
    assert fb_list.status_code == 200
    assert fb_list.json()["count"] >= 1


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"idea": ""},
        {"idea": "     "},
        {"idea": "!!! ??? --- $$$"},
        {"idea": "ai"},
        {"idea": "X" * 5100},
        {"idea": 12345},
    ],
)
def test_input_validation_rejects_invalid_and_low_signal_inputs(bad_payload):
    """Invalid, empty, symbols-only, 2-char, and oversized payloads return HTTP 422 without invoking LLM."""
    client = TestClient(app)
    with patch("app.api.routes.idea.pipeline_orchestrator.run") as mock_run:
        resp = client.post("/api/v1/idea/validate", json=bad_payload)
        assert resp.status_code == 422
        mock_run.assert_not_called()


def test_failure_scenarios_return_structured_http_errors():
    """LLM unavailable, Search API 502 failure, and malformed agent outputs fail gracefully without crashes."""
    client = TestClient(app)
    valid_body = {"idea": "AI freight route optimization cutting fuel costs for regional trucking fleets."}

    # 1. Unconfigured LLM key -> HTTP 400
    with patch("app.api.routes.idea.llm_service.is_configured", return_value=False):
        res_400 = client.post("/api/v1/idea/validate", json=valid_body)
        assert res_400.status_code == 400
        assert "error" in res_400.json()

    # 2. LLM runtime configuration failure mid-pipeline -> HTTP 400
    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.pipeline_orchestrator.idea_agent.extract_idea", side_effect=LLMConfigurationError("Missing key")),
    ):
        res_cfg = client.post("/api/v1/idea/validate", json=valid_body)
        assert res_cfg.status_code == 400

    # 3. Search API outage -> HTTP 502
    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.pipeline_orchestrator.idea_agent.extract_idea", return_value={"startup_name": "RouteAI", "industry": "Logistics"}),
        patch("app.api.routes.idea.pipeline_orchestrator.search_agent.execute", side_effect=TavilySearchError("Tavily 503")),
    ):
        res_502 = client.post("/api/v1/idea/validate", json=valid_body)
        assert res_502.status_code == 502
        assert "Market search failed" in res_502.json()["error"]

    # 4. Invalid non-dict LLM structure -> HTTP 500
    with (
        patch("app.api.routes.idea.llm_service.is_configured", return_value=True),
        patch("app.api.routes.idea.pipeline_orchestrator.idea_agent.extract_idea", return_value="not-a-dict"),
    ):
        res_500 = client.post("/api/v1/idea/validate", json=valid_body)
        assert res_500.status_code == 500
        assert "invalid structured response" in res_500.json()["error"]
