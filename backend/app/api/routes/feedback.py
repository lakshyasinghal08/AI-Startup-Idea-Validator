"""
Report Feedback API Routes
==========================
Purpose:
    Provides additive, optional endpoints for founders to rate generated
    reports, flag inaccurate sections, and suggest improvements cleanly.
"""

from typing import Any

from fastapi import APIRouter, status

from app.schemas.idea_schema import ReportFeedbackRequest, ReportFeedbackResponse
from app.services.feedback_service import feedback_service

router = APIRouter(prefix="/feedback", tags=["Feedback"])


@router.post(
    "/",
    response_model=ReportFeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit Report Quality Feedback",
    description="Records optional founder helpfulness, rating, flagged inaccurate sections, and comments.",
)
@router.post(
    "",
    response_model=ReportFeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
def submit_report_feedback(payload: ReportFeedbackRequest) -> ReportFeedbackResponse:
    """Record optional post-report user feedback."""
    return feedback_service.submit_feedback(payload)


@router.get(
    "/{report_id}",
    status_code=status.HTTP_200_OK,
    summary="Get Recorded Feedback for Report",
    description="Retrieves submitted feedback records associated with a report ID.",
)
def get_report_feedback(report_id: str) -> dict[str, Any]:
    """Return recorded feedback records for `report_id`."""
    clean_id = (report_id or "").strip()
    entries = feedback_service.get_feedback_for_report(clean_id)
    return {
        "success": True,
        "report_id": clean_id,
        "count": len(entries),
        "items": entries,
    }
