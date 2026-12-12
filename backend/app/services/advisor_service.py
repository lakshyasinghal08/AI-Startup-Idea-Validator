"""
Conversational Advisor Session Service
======================================
Purpose:
    Caches completed validation PipelineContext & report snapshots by session_id,
    maintains bounded multi-turn conversation history, and delegates follow-up
    questions exclusively to AdvisorAgent without re-running upstream agents.
"""

import os
import sys
import threading
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.agents.advisor_agent import AdvisorAgent, advisor_agent
from app.agents.orchestrator import PipelineContext
from app.core.logging import logger
from app.schemas.idea_schema import ConversationalAdvisorOutput


class AdvisorSessionNotFoundError(Exception):
    """Raised when an advisor chat request references an unknown/expired session_id."""


@dataclass
class AdvisorSessionState:
    """Cached validation dossier context and conversation turn history for a session."""

    session_id: str
    advisor_context: dict[str, Any]
    history: list[dict[str, str]] = field(default_factory=list)


class AdvisorService:
    """
    Thread-safe service managing session-scoped PipelineContext caches and
    conversational follow-up turns over validated startup reports.
    """

    def __init__(
        self,
        agent: AdvisorAgent | None = None,
        max_sessions: int = 200,
        max_history_messages: int = 24,
    ):
        self.advisor_agent = agent or advisor_agent
        self.max_sessions = max_sessions
        self.max_history_messages = max_history_messages
        self._lock = threading.RLock()
        self._sessions: OrderedDict[str, AdvisorSessionState] = OrderedDict()

    @staticmethod
    def _serialize_value(value: Any) -> Any:
        """Convert Pydantic models cleanly into plain dictionaries for JSON prompting."""
        if isinstance(value, BaseModel):
            return value.model_dump()
        return value

    @classmethod
    def build_advisor_context(
        cls,
        pipeline_context: PipelineContext | dict[str, Any] | None = None,
        report_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Assemble unified advisor context from cached PipelineContext and/or
        serialized report payload, populating `pipeline_context.advisor_context`
        when a PipelineContext object is supplied.
        """
        report = cls._serialize_value(report_data) or {}
        if not isinstance(report, dict):
            report = {}

        if isinstance(pipeline_context, PipelineContext):
            idea_data = dict(pipeline_context.consolidated_idea or {})
            raw_search = list(pipeline_context.search_results or [])
            market_data = dict(pipeline_context.market_analysis or {})
            competitor_data = dict(pipeline_context.competitor_analysis or {})
            swot_data = dict(pipeline_context.swot_analysis or {})
            mvp_data = cls._serialize_value(pipeline_context.mvp_recommendations) or {}
            gtm_data = cls._serialize_value(pipeline_context.gtm_strategy) or {}
        elif isinstance(pipeline_context, dict):
            idea_data = dict(pipeline_context.get("idea_analysis") or pipeline_context.get("consolidated_idea") or {})
            raw_search = list(pipeline_context.get("search_results") or [])
            market_data = dict(pipeline_context.get("market_analysis") or {})
            competitor_data = dict(pipeline_context.get("competitor_analysis") or {})
            swot_data = dict(pipeline_context.get("swot_analysis") or {})
            mvp_data = cls._serialize_value(pipeline_context.get("mvp_recommendations")) or {}
            gtm_data = cls._serialize_value(pipeline_context.get("gtm_strategy")) or {}
        else:
            idea_data = {
                "startup_name": report.get("title", "Startup Venture"),
                "industry": report.get("industry", ""),
                "problem_statement": report.get("problem_statement", ""),
                "proposed_solution": report.get("proposed_solution", ""),
                "target_customers": report.get("target_customers", ""),
                "business_model": report.get("business_model", ""),
                "value_proposition": report.get("executive_summary", ""),
            }
            raw_search = list(report.get("search_results") or [])
            market_data = dict(report.get("market_analysis") or report.get("market_potential") or {})
            competitor_data = dict(report.get("competitor_analysis") or {})
            swot_raw = cls._serialize_value(report.get("swot_analysis") or report.get("swot")) or {}
            swot_data = dict(swot_raw) if isinstance(swot_raw, dict) else {}
            if report.get("risks"):
                swot_data.setdefault("risks", report.get("risks"))
            if report.get("opportunities"):
                swot_data.setdefault("opportunities", report.get("opportunities"))
            mvp_data = cls._serialize_value(report.get("mvp_recommendations")) or {}
            gtm_data = cls._serialize_value(report.get("gtm_strategy")) or {}

        compact_search = [
            {
                "title": str(item.get("title") or "").strip(),
                "url": str(item.get("url") or "").strip(),
                "snippet": str(item.get("content") or item.get("snippet") or "").strip()[:280],
            }
            for item in raw_search[:6]
            if isinstance(item, dict)
        ]

        if not gtm_data and report.get("gtm_strategy"):
            gtm_data = cls._serialize_value(report.get("gtm_strategy")) or {}

        # Compact market & competitor subtrees while preserving concrete numbers/names
        compact_competitors = []
        for comp in (competitor_data.get("direct_competitors") or [])[:6]:
            if isinstance(comp, dict):
                compact_competitors.append({
                    "name": comp.get("name", ""),
                    "offering": comp.get("offering", ""),
                    "pricing": comp.get("pricing", ""),
                    "market_position": comp.get("market_position", ""),
                    "strengths": (comp.get("strengths") or [])[:3],
                    "weaknesses": (comp.get("weaknesses") or [])[:3],
                    "source": comp.get("source", ""),
                })
            elif isinstance(comp, str):
                compact_competitors.append({"name": comp})

        advisor_context: dict[str, Any] = {
            "startup_idea": {
                "startup_name": idea_data.get("startup_name") or report.get("title", "Startup Venture"),
                "original_idea": idea_data.get("original_idea") or report.get("startup_overview", ""),
                "industry": idea_data.get("industry") or report.get("industry", ""),
                "problem_statement": idea_data.get("problem_statement") or report.get("problem_statement", ""),
                "proposed_solution": idea_data.get("proposed_solution") or report.get("proposed_solution", ""),
                "target_customers": idea_data.get("target_customers") or report.get("target_customers", ""),
                "business_model": idea_data.get("business_model") or report.get("business_model", ""),
                "value_proposition": idea_data.get("value_proposition") or report.get("executive_summary", ""),
            },
            "search_results": compact_search,
            "market_analysis": {
                "tam": market_data.get("tam") or report.get("market_sizing", {}).get("tam", ""),
                "sam": market_data.get("sam") or report.get("market_sizing", {}).get("sam", ""),
                "som": market_data.get("som") or report.get("market_sizing", {}).get("som", ""),
                "cagr": market_data.get("cagr") or market_data.get("growth_rate", ""),
                "market_size": market_data.get("market_size", ""),
                "trends": (market_data.get("trends") or report.get("market_trends") or [])[:6],
                "opportunities": (market_data.get("opportunities") or [])[:5],
                "challenges": (market_data.get("challenges") or [])[:5],
                "research_summary": market_data.get("research_summary") or report.get("market_research", ""),
            },
            "competitor_analysis": {
                "direct_competitors": compact_competitors,
                "market_gap": competitor_data.get("market_gap", ""),
                "market_gaps": (competitor_data.get("market_gaps") or [])[:5],
                "defensive_moats": (competitor_data.get("defensive_moats") or [])[:5],
                "comparison_summary": competitor_data.get("comparison_summary", ""),
            },
            "swot_analysis": swot_data if swot_data else {"status": "SWOT analysis not available."},
            "mvp_recommendations": mvp_data if mvp_data else {"status": "MVP recommendations not available."},
            "gtm_strategy": gtm_data if gtm_data else {"status": "Go-To-Market strategy not available."},
            "report_scores": report.get("scores") or {},
            "recommendations": (report.get("recommendations") or [])[:6],
            "final_conclusion": report.get("final_conclusion", ""),
        }

        if isinstance(pipeline_context, PipelineContext):
            pipeline_context.advisor_context = advisor_context

        return advisor_context

    def store_session(
        self,
        session_id: str,
        pipeline_context: PipelineContext | dict[str, Any] | None = None,
        report_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Store or refresh cached validation context for a session_id."""
        clean_id = (session_id or "").strip()
        if not clean_id:
            raise ValueError("session_id cannot be empty.")

        advisor_context = self.build_advisor_context(
            pipeline_context=pipeline_context,
            report_data=report_data,
        )

        with self._lock:
            existing = self._sessions.get(clean_id)
            history = existing.history if existing else []
            self._sessions[clean_id] = AdvisorSessionState(
                session_id=clean_id,
                advisor_context=advisor_context,
                history=history,
            )
            self._sessions.move_to_end(clean_id)
            while len(self._sessions) > self.max_sessions:
                self._sessions.popitem(last=False)

        logger.info("[AdvisorService] Cached validation context for session '%s'", clean_id)
        return advisor_context

    def get_session(self, session_id: str) -> AdvisorSessionState | None:
        """Retrieve cached session state by ID without modifying history."""
        clean_id = (session_id or "").strip()
        with self._lock:
            session = self._sessions.get(clean_id)
            if session is not None:
                self._sessions.move_to_end(clean_id)
            return session

    def get_history(self, session_id: str) -> list[dict[str, str]]:
        """Return shallow copy of recorded conversation turns for a session."""
        session = self.get_session(session_id)
        if not session:
            return []
        with self._lock:
            return list(session.history)

    def clear_history(self, session_id: str) -> bool:
        """Clear conversation turns for a session while preserving cached context."""
        clean_id = (session_id or "").strip()
        with self._lock:
            session = self._sessions.get(clean_id)
            if session is None:
                return False
            session.history.clear()
            return True

    def clear_sessions(self) -> None:
        """Clear in-memory session cache (intended for unit testing)."""
        with self._lock:
            self._sessions.clear()

    def chat(
        self,
        session_id: str,
        message: str,
        report_context: dict[str, Any] | None = None,
    ) -> ConversationalAdvisorOutput:
        """
        Answer a user follow-up question from cached context and append to history.
        If cache missed after restart and `report_context` is provided, hydrates once
        directly from `report_context` without re-executing upstream agents.
        """
        clean_id = (session_id or "").strip()
        clean_msg = (message or "").strip()
        if not clean_id:
            raise ValueError("session_id cannot be empty.")
        if not clean_msg:
            raise ValueError("message cannot be empty.")

        with self._lock:
            session = self.get_session(clean_id)
            if session is None:
                if isinstance(report_context, dict) and report_context:
                    self.store_session(session_id=clean_id, report_data=report_context)
                    session = self.get_session(clean_id)
                else:
                    raise AdvisorSessionNotFoundError(
                        f"Advisor session '{clean_id}' not found. Run startup validation first."
                    )

            assert session is not None
            context_snapshot = dict(session.advisor_context)
            history_snapshot = list(session.history)

        response = self.advisor_agent.execute(
            question=clean_msg,
            advisor_context=context_snapshot,
            conversation_history=history_snapshot,
            session_id=clean_id,
        )

        with self._lock:
            active_session = self._sessions.get(clean_id)
            if active_session is not None:
                active_session.history.append({"role": "user", "content": clean_msg})
                active_session.history.append({"role": "assistant", "content": response.answer})
                if len(active_session.history) > self.max_history_messages:
                    active_session.history = active_session.history[-self.max_history_messages:]

        return response


# Singleton instance shared across idea validation and advisor routes
advisor_service = AdvisorService()
