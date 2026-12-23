"""
Feedback Loop, AI Transparency & Advisor Decision Framing Tests
==============================================================
Verifies:
- Additive /feedback/ & /api/v1/feedback/ endpoints, validation (422), and service persistence
- ReportAgent metadata propagation for source_urls, evidence_note, and missing_evidence
- Advisor prompt instructions covering trade-offs, alternatives, failure modes, and validation questions
"""

from fastapi.testclient import TestClient

from app.agents.report_agent import ReportAgent
from app.main import app
from app.prompt import CONVERSATIONAL_ADVISOR_PROMPT
from app.services.feedback_service import FeedbackService, InMemoryFeedbackRepository


def test_feedback_service_and_route_roundtrip():
    """POST and GET feedback routes record and retrieve structured entries safely."""
    repo = InMemoryFeedbackRepository(max_entries=10)
    service = FeedbackService(repository=repo)

    from app.schemas.idea_schema import ReportFeedbackRequest

    created = service.submit_feedback(
        ReportFeedbackRequest(
            report_id="idea_test_999",
            helpful=True,
            rating=5,
            inaccurate_sections=["Market Analysis"],
            comment="Great GTM detail; verify local CAGR source.",
        )
    )
    assert created.success is True
    assert created.feedback_id.startswith("fb_")
    assert created.report_id == "idea_test_999"
    assert created.helpful is True

    stored = service.get_feedback_for_report("idea_test_999")
    assert len(stored) == 1
    assert stored[0]["inaccurate_sections"] == ["Market Analysis"]

    client = TestClient(app)
    resp_post = client.post(
        "/api/v1/feedback/",
        json={
            "report_id": "idea_api_route_1",
            "helpful": False,
            "rating": 3,
            "inaccurate_sections": ["Competitors"],
            "comment": "Pricing missing for local clinic software.",
        },
    )
    assert resp_post.status_code == 201
    body = resp_post.json()
    assert body["success"] is True
    assert body["report_id"] == "idea_api_route_1"

    resp_get = client.get("/api/v1/feedback/idea_api_route_1")
    assert resp_get.status_code == 200
    items = resp_get.json()["items"]
    assert len(items) >= 1
    assert items[-1]["helpful"] is False

    # Root alias works identically for backward compatibility
    resp_alias = client.get("/feedback/idea_api_route_1")
    assert resp_alias.status_code == 200
    assert resp_alias.json()["count"] >= 1


def test_feedback_validation_rejects_empty_report_id_and_invalid_rating():
    """Whitespace-only report_id and out-of-range rating return HTTP 422."""
    client = TestClient(app)
    bad_id = client.post("/api/v1/feedback/", json={"report_id": "   ", "helpful": True})
    assert bad_id.status_code == 422

    bad_rating = client.post(
        "/api/v1/feedback/",
        json={"report_id": "idea_1", "helpful": True, "rating": 9},
    )
    assert bad_rating.status_code == 422


def test_report_agent_propagates_sources_confidence_and_missing_evidence():
    """Compiled report preserves retrieved source_urls, evidence_note, and honest gaps."""
    report = ReportAgent().compile_report(
        extracted_idea={
            "startup_name": "ClinicTriage AI",
            "industry": "Healthcare SaaS",
            "problem_statement": "Front-desk staff waste hours re-keying intake forms.",
            "proposed_solution": "Pre-visit smartphone triage writing SOAP drafts.",
            "target_customers": "Independent medical clinics",
            "business_model": "B2B SaaS ($149/mo)",
        },
        market_data={
            "tam": "$7.8B global outpatient workflow market",
            "sam": "Unavailable in current search snippets",
            "som": "$95M reachable US specialty clinics",
            "cagr": "Unavailable in current search snippets",
            "source_urls": ["https://www.phreesia.com"],
        },
        competitor_data={
            "direct_competitors": [
                {
                    "name": "Phreesia",
                    "offering": "Enterprise hospital intake",
                    "pricing": "Not available from current search results.",
                    "source": "https://www.phreesia.com",
                }
            ],
            "market_gap": "Self-serve SMB intake under $200/mo",
        },
        search_snippets=[
            {
                "title": "Clinic intake benchmark",
                "url": "https://intakeq.com",
                "content": "Outpatient clinics spend $7.8B on workflow tools.",
            }
        ],
    )

    ma = report["market_analysis"]
    assert ma["source_urls"] == ["https://www.phreesia.com", "https://intakeq.com"]
    assert isinstance(ma["evidence_note"], str) and len(ma["evidence_note"]) > 10
    assert any("SAM" in gap for gap in ma["missing_evidence"])
    assert any("CAGR" in gap for gap in ma["missing_evidence"])
    assert any("pricing" in gap.lower() for gap in ma["missing_evidence"])


def test_advisor_prompt_includes_tradeoffs_and_failure_modes():
    """Conversational Advisor system prompt guides strategic decision trade-offs."""
    assert "Decision Trade-Offs" in CONVERSATIONAL_ADVISOR_PROMPT
    assert "Alternative Strategies" in CONVERSATIONAL_ADVISOR_PROMPT
    assert "Risks & Failure Modes" in CONVERSATIONAL_ADVISOR_PROMPT
    assert "Questions Founders Should Validate Next" in CONVERSATIONAL_ADVISOR_PROMPT
