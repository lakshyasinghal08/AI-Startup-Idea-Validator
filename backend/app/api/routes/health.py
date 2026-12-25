"""
Health Check API Route
======================
Purpose:
    Provides service liveness, readiness, and runtime metadata probes.
    Crucial for automated health checks on Render, Docker containers, and CI pipelines.

Milestone Notes:
    - Milestone 1: Server and environment liveness status.
    - Future Milestones: Add database connectivity and LLM service reachability probes.
"""

from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, status

from app.core.config import settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "/",
    response_model=dict[str, Any],
    status_code=status.HTTP_200_OK,
    summary="Service Health Check",
    response_description="Returns runtime status and server environment",
)
@router.get(
    "",
    response_model=dict[str, Any],
    status_code=status.HTTP_200_OK,
    include_in_schema=False,
)
def check_health() -> dict[str, Any]:
    """
    Performs liveness and readiness probe verifying that the FastAPI ASGI
    application is running and reporting non-sensitive configuration readiness.
    """
    groq_ok = bool((settings.GROQ_API_KEY or "").strip()) and not settings.GROQ_API_KEY.startswith("your-")
    gemini_ok = bool((settings.GEMINI_API_KEY or "").strip()) and not settings.GEMINI_API_KEY.startswith("your-")
    openai_ok = bool((settings.OPENAI_API_KEY or "").strip()) and not settings.OPENAI_API_KEY.startswith("your-")
    tavily_ok = bool((settings.TAVILY_API_KEY or "").strip()) and not settings.TAVILY_API_KEY.startswith("your-")
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "version": "1.2.0",
        "timestamp": datetime.now(UTC).isoformat(),
        "checks": {
            "api": "up",
            "llm_configured": groq_ok or gemini_ok or openai_ok,
            "search_configured": tavily_ok,
        },
    }


if __name__ == "__main__":
    print("Health Check Route Module Loaded Successfully!")
    print("Health Status:", check_health())
