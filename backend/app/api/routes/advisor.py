"""
Conversational Advisor API Routes
=================================
Purpose:
    Exposes interactive follow-up Q&A endpoints backed strictly by cached
    PipelineContext and compiled startup validation reports without re-running
    Search, Market, Competitor, SWOT, MVP, or GTM agents.
"""

from typing import Any

from fastapi import APIRouter, HTTPException, status

from app.core.logging import logger
from app.schemas.idea_schema import AdvisorChatRequest, ConversationalAdvisorOutput
from app.services.advisor_service import AdvisorSessionNotFoundError, advisor_service
from app.services.llm_service import LLMConfigurationError

router = APIRouter(prefix="/advisor", tags=["Conversational Advisor"])


@router.post(
    "/chat",
    response_model=ConversationalAdvisorOutput,
    status_code=status.HTTP_200_OK,
    summary="Ask Follow-Up Questions to Startup Advisor",
    description="Answers founder follow-up questions using cached PipelineContext and report data without re-running upstream agents.",
)
def advisor_chat(payload: AdvisorChatRequest) -> ConversationalAdvisorOutput:
    """
    Execute a conversational turn against the cached validation context for `session_id`.
    """
    try:
        return advisor_service.chat(
            session_id=payload.session_id,
            message=payload.message,
            report_context=payload.report_context,
        )
    except AdvisorSessionNotFoundError as exc:
        logger.warning("[AdvisorRoute] Session lookup failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except LLMConfigurationError as exc:
        logger.error("[AdvisorRoute] LLM configuration error: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        logger.error("[AdvisorRoute] Unexpected advisor failure: %s", exc)
        err_text = str(exc).lower()
        if any(kw in err_text for kw in ("429", "rate_limit", "rate limit")):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="AI advisor is temporarily rate-limited. Please wait a few seconds and click Retry.",
            ) from exc
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Conversational advisor could not generate a response.",
        ) from exc


@router.get(
    "/session/{session_id}",
    status_code=status.HTTP_200_OK,
    summary="Inspect Cached Advisor Session State",
    description="Returns whether a validation session context is cached along with recorded conversation history.",
)
def get_advisor_session(session_id: str) -> dict[str, Any]:
    """Retrieve cached session availability and conversation turns cleanly."""
    clean_id = (session_id or "").strip()
    session = advisor_service.get_session(clean_id)
    if session is None:
        return {
            "session_id": clean_id,
            "exists": False,
            "history_count": 0,
            "history": [],
        }
    history = advisor_service.get_history(clean_id)
    return {
        "session_id": clean_id,
        "exists": True,
        "history_count": len(history),
        "history": history,
    }


@router.delete(
    "/session/{session_id}",
    status_code=status.HTTP_200_OK,
    summary="Clear Advisor Conversation History",
    description="Clears prior chat messages for a session while preserving the cached validation report context.",
)
def clear_advisor_session(session_id: str) -> dict[str, Any]:
    """Reset multi-turn conversation history while retaining cached PipelineContext."""
    clean_id = (session_id or "").strip()
    cleared = advisor_service.clear_history(clean_id)
    return {
        "success": True,
        "session_id": clean_id,
        "cleared": cleared,
    }
