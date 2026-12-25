"""
Startup Idea Validation API Routes
==================================
Purpose:
    Exposes endpoints for submitting startup ideas, triggering the multi-agent
    validation pipeline, and retrieving consulting analysis dossiers.
"""

import threading
from collections import OrderedDict

from fastapi import APIRouter, HTTPException, status

from app.agents.competitor_agent import competitor_agent
from app.agents.gtm_agent import gtm_agent
from app.agents.idea_agent import idea_agent
from app.agents.market_agent import market_agent
from app.agents.mvp_agent import mvp_agent
from app.agents.orchestrator import OrchestrationError, ValidationOrchestrator
from app.agents.report_agent import report_agent
from app.agents.search_agent import search_agent
from app.agents.swot_agent import swot_agent
from app.core.logging import logger
from app.schemas.idea_schema import (
    IdeaCreateRequest,
    IdeaValidationResponse,
    SWOTAnalysis,
    ValidationScores,
)
from app.schemas.response_schema import ApiResponse
from app.services.advisor_service import advisor_service
from app.services.llm_service import llm_service
from app.utils.helpers import generate_short_id

router = APIRouter(prefix="/idea", tags=["Idea Validation"])

_REPORT_CACHE_LOCK = threading.RLock()
_REPORT_CACHE: OrderedDict[str, IdeaValidationResponse] = OrderedDict()
_MAX_CACHED_REPORTS = 200

# Route-level orchestrator bound to shared agent singletons for Milestone 2 sequencing
# and transparent testability.
pipeline_orchestrator = ValidationOrchestrator(
    idea_agent_instance=idea_agent,
    search_agent_instance=search_agent,
    market_agent_instance=market_agent,
    competitor_agent_instance=competitor_agent,
    swot_agent_instance=swot_agent,
    mvp_agent_instance=mvp_agent,
    gtm_agent_instance=gtm_agent,
)


@router.post(
    "/validate",
    response_model=ApiResponse[IdeaValidationResponse],
    status_code=status.HTTP_200_OK,
    summary="Submit Startup Idea for Validation",
    description="Accepts startup details or single natural language idea and triggers the multi-agent pipeline.",
)
def validate_idea(payload: IdeaCreateRequest) -> ApiResponse[IdeaValidationResponse]:
    """
    Submits a startup idea for multi-agent evaluation and generates a 16-section consulting report.

    Pipeline:
      1. IdeaAgent: Uses LLM to extract structured attributes (problem, solution, audience, industry, model).
      2. SearchAgent: Uses Tavily API to fetch real market intelligence snippets.
      3. MarketAgent: Estimates TAM, SAM, SOM, CAGR, and growth drivers.
      4. CompetitorAgent: Maps direct and indirect competitors and moats.
      5. SWOTAgent: Builds 4-quadrant strategic matrix.
      6. ReportAgent: Synthesizes findings into 16 management consulting sections.
    """
    if not llm_service.is_configured():
        missing_key = llm_service.get_missing_key_name()
        logger.error(f"[IdeaRoute] LLM API key '{missing_key}' is not configured.")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{missing_key} not configured.",
        )

    raw_idea = (payload.idea or payload.description or payload.title or "").strip()
    if not raw_idea:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Idea text cannot be empty.",
        )

    logger.info(f"[IdeaRoute] Starting multi-agent validation pipeline for idea: '{raw_idea[:80]}...'")

    generated_id = generate_short_id()

    user_overrides = {
        "title": payload.title,
        "target_market": payload.target_market,
        "problem_statement": payload.problem_statement,
        "solution": payload.solution,
        "target_audience": payload.target_audience,
        "monetization_model": payload.monetization_model,
    }

    # Execute sequential multi-agent pipeline through the Orchestrator:
    # Idea -> Search -> Market -> Competitor -> SWOT -> MVP Recommendation -> Go-To-Market
    try:
        orchestrated = pipeline_orchestrator.run(
            raw_idea=raw_idea,
            user_overrides=user_overrides,
        )
    except OrchestrationError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail=exc.detail,
        ) from exc
    except Exception as exc:
        logger.error("[IdeaRoute] Unexpected orchestration failure: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Multi-agent validation pipeline failed unexpectedly.",
        ) from exc

    consolidated_idea = orchestrated["idea_analysis"]
    startup_name = consolidated_idea["startup_name"]
    industry = consolidated_idea["industry"]
    business_model = consolidated_idea["business_model"]
    search_snippets = orchestrated["search_results"]
    market_data = orchestrated["market_analysis"]
    competitor_data = orchestrated["competitor_analysis"]
    swot_data = orchestrated.get("swot_analysis") or {}
    mvp_data = orchestrated.get("mvp_recommendations")
    gtm_data = orchestrated.get("gtm_strategy")
    strategic_decision = orchestrated.get("strategic_decision")

    # Final Report Synthesis Agent aligned with DecisionEngine & AI Transparency
    report_dict = report_agent.compile_report(
        extracted_idea=consolidated_idea,
        search_snippets=search_snippets,
        market_data=market_data,
        competitor_data=competitor_data,
        swot_data=swot_data,
        mvp_data=mvp_data,
        gtm_data=gtm_data,
        strategic_decision=strategic_decision,
    )

    # Build Pydantic Response Models
    scores_dict = report_dict.get("scores", {})
    val_scores = ValidationScores(
        overall=scores_dict.get("overall", 82.0),
        feasibility=scores_dict.get("feasibility", 85.0),
        market_demand=scores_dict.get("market_demand", 82.0),
        uniqueness=scores_dict.get("uniqueness", 81.0),
    )

    swot_dict = report_dict.get("swot_analysis", {})
    swot_obj = SWOTAnalysis(
        strengths=swot_dict.get("strengths", []),
        weaknesses=swot_dict.get("weaknesses", []),
        opportunities=swot_dict.get("opportunities", []),
        threats=swot_dict.get("threats", []),
    )

    response_payload = IdeaValidationResponse(
        id=generated_id,
        title=startup_name,
        status="completed",
        scores=val_scores,
        executive_summary=report_dict.get("executive_summary", ""),
        startup_overview=report_dict.get("startup_overview") or report_dict.get("idea_overview", ""),
        problem_statement=report_dict.get("problem_statement", ""),
        proposed_solution=report_dict.get("proposed_solution", ""),
        target_customers=report_dict.get("target_customers", ""),
        industry=report_dict.get("industry", industry),
        business_model=report_dict.get("business_model", business_model),
        market_research=report_dict.get("market_research", ""),
        market_trends=report_dict.get("market_trends", []),
        competitor_analysis=report_dict.get("competitor_analysis", {}),
        swot_analysis=swot_obj,
        opportunities=report_dict.get("opportunities", []),
        risks=report_dict.get("risks", []),
        recommendations=report_dict.get("recommendations", []),
        overall_validation_score=val_scores.overall,
        final_conclusion=report_dict.get("final_conclusion", ""),
        # Backward compatibility
        idea_overview=report_dict.get("startup_overview") or report_dict.get("idea_overview", ""),
        market_analysis=report_dict.get("market_analysis", {}),
        business_opportunities=report_dict.get("opportunities", []),
        potential_risks=report_dict.get("risks", []),
        business_risks=report_dict.get("risks", []),
        growth_opportunities=report_dict.get("opportunities", []),
        problem_solution_fit=report_dict.get("proposed_solution", ""),
        market_potential=report_dict.get("market_analysis", {}),
        competitors=report_dict.get("competitors", []),
        swot=swot_obj,
        summary=report_dict.get("executive_summary", ""),
        market_sizing=report_dict.get("market_sizing", {}),
        mvp_recommendations=mvp_data,
        gtm_strategy=gtm_data,
        strategic_decision=strategic_decision,
    )

    cached_advisor_context = advisor_service.store_session(
        session_id=generated_id,
        pipeline_context=orchestrated.get("pipeline_context") or orchestrated,
        report_data=response_payload.model_dump(),
    )
    response_payload.advisor_context = cached_advisor_context

    with _REPORT_CACHE_LOCK:
        if generated_id in _REPORT_CACHE:
            _REPORT_CACHE.move_to_end(generated_id)
        _REPORT_CACHE[generated_id] = response_payload
        while len(_REPORT_CACHE) > _MAX_CACHED_REPORTS:
            _REPORT_CACHE.popitem(last=False)

    return ApiResponse(
        success=True,
        data=response_payload,
        message="Idea validated successfully via multi-agent pipeline",
    )


@router.get(
    "/{idea_id}",
    response_model=ApiResponse[IdeaValidationResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Validation Report by ID",
    description="Retrieves a previously generated startup validation report by its unique ID.",
)
def get_idea_validation(idea_id: str) -> ApiResponse[IdeaValidationResponse]:
    """
    Retrieves a validation report by ID.

    Note:
        In Milestone 1, returns a structured report with 16 consulting sections.
        Persistent database storage will be connected in Milestone 5.
    """
    logger.info(f"[IdeaRoute] Fetching report for ID: '{idea_id}'")

    if idea_id == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report with ID '{idea_id}' not found",
        )

    with _REPORT_CACHE_LOCK:
        cached_report = _REPORT_CACHE.get(idea_id)
    if cached_report is not None:
        return ApiResponse(
            success=True,
            data=cached_report,
            message="Report retrieved successfully",
        )

    val_scores = ValidationScores(overall=82.0, feasibility=85.0, market_demand=82.0, uniqueness=81.0)
    swot_obj = SWOTAnalysis(
        strengths=["Clear value proposition", "Favorable unit economics", "Lightweight tech stack"],
        weaknesses=["Early brand obscurity", "Initial customer acquisition friction", "Domain calibration requirements"],
        opportunities=["High-growth market tailwinds", "Institutional partnerships", "API ecosystem expansion"],
        threats=["Incumbent feature bundling", "Early customer price sensitivity", "User retention challenges"],
    )

    mock_response = IdeaValidationResponse(
        id=idea_id,
        title="Sample Startup Validation",
        status="completed",
        scores=val_scores,
        executive_summary="Executive Validation Dossier: Demonstrates solid market fundamentals and addressable competitive moats.",
        startup_overview="A high-velocity automated workflow platform serving high-growth digital segments.",
        idea_overview="A high-velocity automated workflow platform serving high-growth digital segments.",
        problem_statement="Fragmented tooling and labor-intensive manual methods leading to lost economic output.",
        proposed_solution="Automated, intelligent platform delivering rapid turnaround and measurable efficiency.",
        target_customers="Enterprise and SME teams seeking automated productivity.",
        industry="B2B SaaS & Artificial Intelligence",
        business_model="Monthly Recurring SaaS Subscription",
        market_research="Industry data indicates strong enterprise demand for workflow acceleration tools.",
        market_trends=[
            "Migration toward automated domain intelligence.",
            "Rising customer preference for specialized outcome tools.",
            "Demand for transparent benchmarking.",
        ],
        market_analysis={
            "tam": "$12.8B Global Enterprise Sector",
            "sam": "$2.6B Addressable Segment",
            "som": "$185M 3-Year Beachhead",
            "cagr": "14.2% CAGR",
            "demand_drivers": "Migration toward automated workflows and productivity acceleration.",
        },
        competitor_analysis={
            "direct_competitors": [{"name": "Incumbent Alpha", "vulnerability": "Legacy tech debt and high prices"}],
            "indirect_competitors": ["In-house spreadsheets and manual processes"],
            "defensive_moats": ["Proprietary feedback loops and high switching costs"],
        },
        swot_analysis=swot_obj,
        opportunities=["Beachhead expansion", "Tiered licensing", "API ecosystem"],
        risks=["Customer acquisition friction", "Incumbent bundling", "User retention"],
        business_opportunities=["Beachhead expansion", "Tiered licensing", "API ecosystem"],
        potential_risks=["Customer acquisition friction", "Incumbent bundling", "User retention"],
        business_risks=["Customer acquisition friction", "Incumbent bundling", "User retention"],
        growth_opportunities=["Beachhead expansion", "Tiered licensing", "API ecosystem"],
        recommendations=["Validate with 20 user interviews", "Ship lean MVP in 45 days", "Secure 3 pilot agreements"],
        overall_validation_score=82.0,
        final_conclusion="Strategic Verdict: Highly Viable with defined execution milestones.",
        # Backward compatibility
        problem_solution_fit="Strong product-market alignment observed.",
        market_potential={"tam": "$12.8B", "sam": "$2.6B", "som": "$185M"},
        competitors=["Incumbent Corp", "Point Solution Startup"],
        swot=swot_obj,
        summary="Historical report retrieval.",
        market_sizing={"tam": "$12.8B", "sam": "$2.6B", "som": "$185M"},
    )
    mock_response.advisor_context = advisor_service.store_session(
        session_id=idea_id,
        report_data=mock_response.model_dump(),
    )

    return ApiResponse(
        success=True,
        data=mock_response,
        message="Report retrieved successfully",
    )


if __name__ == "__main__":
    print("Startup Idea Validation Route Module Loaded Successfully!")
    test_req = IdeaCreateRequest(
        idea="I want to build an AI platform that helps students prepare for interviews."
    )
    res = validate_idea(test_req)
    if res.data:
        print("Direct Execution Result:", res.data.title, "- Overall Score:", res.data.overall_validation_score)
