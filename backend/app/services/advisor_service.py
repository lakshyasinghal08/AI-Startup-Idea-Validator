"""
Conversational Advisor Session Service
======================================
Purpose:
    Caches completed validation PipelineContext & report snapshots by session_id,
    maintains bounded multi-turn conversation history, and delegates follow-up
    questions exclusively to AdvisorAgent without re-running upstream agents.
"""

import threading
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any

from app.agents.advisor_agent import AdvisorAgent, advisor_agent
from app.agents.orchestrator import PipelineContext
from app.core.logging import logger
from app.schemas.idea_schema import ConversationalAdvisorOutput
from app.utils.helpers import (
    serialize_model,
    summarize_competitor_context,
    summarize_market_context,
    summarize_swot_context,
)


class AdvisorSessionNotFoundError(Exception):
    """Raised when an advisor chat request references an unknown/expired session_id."""


@dataclass
class AdvisorSessionState:
    """Cached validation dossier context and conversation turn history for a session."""

    session_id: str
    advisor_context: dict[str, Any]
    history: list[dict[str, Any]] = field(default_factory=list)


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
        return serialize_model(value)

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
            decision_data = cls._serialize_value(pipeline_context.strategic_decision) or {}
        elif isinstance(pipeline_context, dict):
            idea_data = dict(pipeline_context.get("idea_analysis") or pipeline_context.get("consolidated_idea") or {})
            raw_search = list(pipeline_context.get("search_results") or [])
            market_data = dict(pipeline_context.get("market_analysis") or {})
            competitor_data = dict(pipeline_context.get("competitor_analysis") or {})
            swot_data = dict(pipeline_context.get("swot_analysis") or {})
            mvp_data = cls._serialize_value(pipeline_context.get("mvp_recommendations")) or {}
            gtm_data = cls._serialize_value(pipeline_context.get("gtm_strategy")) or {}
            decision_data = cls._serialize_value(pipeline_context.get("strategic_decision")) or {}
        else:
            raw_embedded_ctx = report.get("advisor_context")
            embedded_ctx: dict[str, Any] = raw_embedded_ctx if isinstance(raw_embedded_ctx, dict) else {}
            raw_embedded_idea = embedded_ctx.get("startup_idea")
            embedded_idea: dict[str, Any] = raw_embedded_idea if isinstance(raw_embedded_idea, dict) else {}
            idea_data = {
                "startup_name": embedded_idea.get("startup_name") or report.get("title", "Startup Venture"),
                "original_idea": embedded_idea.get("original_idea") or report.get("startup_overview", ""),
                "industry": embedded_idea.get("industry") or report.get("industry", ""),
                "problem_statement": embedded_idea.get("problem_statement") or report.get("problem_statement", ""),
                "proposed_solution": embedded_idea.get("proposed_solution") or report.get("proposed_solution", ""),
                "target_customers": embedded_idea.get("target_customers") or report.get("target_customers", ""),
                "business_model": embedded_idea.get("business_model") or report.get("business_model", ""),
                "value_proposition": embedded_idea.get("value_proposition") or report.get("executive_summary", ""),
            }
            raw_search = list(report.get("search_results") or embedded_ctx.get("search_results") or [])
            market_data = dict(report.get("market_analysis") or report.get("market_potential") or {})
            competitor_data = dict(report.get("competitor_analysis") or {})
            swot_raw = cls._serialize_value(report.get("swot_analysis") or report.get("swot")) or {}
            swot_data = dict(swot_raw) if isinstance(swot_raw, dict) else {}
            if report.get("risks"):
                swot_data.setdefault("risks", report.get("risks"))
            if report.get("opportunities"):
                swot_data.setdefault("opportunities", report.get("opportunities"))
            if report.get("recommendations"):
                swot_data.setdefault("risk_mitigation_recommendations", report.get("recommendations"))
            mvp_data = cls._serialize_value(report.get("mvp_recommendations")) or {}
            gtm_data = cls._serialize_value(report.get("gtm_strategy")) or {}
            decision_data = cls._serialize_value(report.get("strategic_decision")) or {}

        if not decision_data and report.get("strategic_decision"):
            decision_data = serialize_model(report.get("strategic_decision")) or {}

        compact_search = [
            {
                "title": str(item.get("title") or "").strip()[:140],
                "url": str(item.get("url") or "").strip(),
                "snippet": str(item.get("content") or item.get("snippet") or "").strip()[:320],
            }
            for item in raw_search[:6]
            if isinstance(item, dict)
        ]

        if not mvp_data and report.get("mvp_recommendations"):
            mvp_data = serialize_model(report.get("mvp_recommendations")) or {}
        if not gtm_data and report.get("gtm_strategy"):
            gtm_data = serialize_model(report.get("gtm_strategy")) or {}

        compact_mvp: dict[str, Any] = {"status": "MVP recommendations not available."}
        if isinstance(mvp_data, dict) and mvp_data:
            compact_mvp = {
                "core_value_proposition": str(mvp_data.get("core_value_proposition", ""))[:260],
                "estimated_mvp_timeline": str(mvp_data.get("estimated_mvp_timeline", ""))[:100],
                "must_have_features": [
                    {
                        "name": str(f.get("name", ""))[:90],
                        "effort": str(f.get("implementation_effort", ""))[:30],
                        "description": str(f.get("description") or "")[:180],
                        "reasoning": str(f.get("reasoning") or "")[:180],
                    }
                    for f in (mvp_data.get("must_have_features") or [])[:5]
                    if isinstance(f, dict)
                ],
                "should_have_features": [
                    str(f.get("name", ""))[:90]
                    for f in (mvp_data.get("should_have_features") or [])[:4]
                    if isinstance(f, dict)
                ],
                "wont_have_features": [
                    str(f.get("name", ""))[:90]
                    for f in (mvp_data.get("wont_have_features") or [])[:4]
                    if isinstance(f, dict)
                ],
                "recommended_development_priority": [
                    {
                        "phase": str(p.get("phase", ""))[:60],
                        "focus": str(p.get("focus", ""))[:150],
                    }
                    for p in (mvp_data.get("recommended_development_priority") or [])[:4]
                    if isinstance(p, dict)
                ],
                "suggested_tech_stack": [
                    f"{t.get('layer', '')}: {t.get('technology', '')}"[:90]
                    for t in (mvp_data.get("suggested_tech_stack") or [])[:5]
                    if isinstance(t, dict)
                ],
                "validation_metrics": [
                    {"metric": str(m.get("metric", ""))[:80], "target": str(m.get("target", ""))[:80]}
                    for m in (mvp_data.get("validation_metrics") or [])[:4]
                    if isinstance(m, dict)
                ],
                "success_criteria": [
                    str(c.get("criterion", ""))[:150]
                    for c in (mvp_data.get("success_criteria") or [])[:4]
                    if isinstance(c, dict)
                ],
            }

        compact_gtm: dict[str, Any] = {"status": "Go-To-Market strategy not available."}
        if isinstance(gtm_data, dict) and gtm_data:
            exec_sum = gtm_data.get("executive_gtm_summary") or {}
            icp = gtm_data.get("ideal_customer_profile") or {}
            beachhead = gtm_data.get("beachhead_market") or {}
            pos = gtm_data.get("positioning_statement") or {}
            usp = gtm_data.get("unique_selling_proposition") or {}
            pricing = gtm_data.get("pricing_strategy") or {}
            compact_gtm = {
                "executive_gtm_summary": str(exec_sum.get("statement", "") if isinstance(exec_sum, dict) else exec_sum)[:180],
                "icp": {
                    "persona": str(icp.get("persona_name", ""))[:70],
                    "profile": str(icp.get("demographics_and_role") or "")[:110],
                    "pain_points": [str(p)[:80] for p in (icp.get("core_pain_points") or [])[:2]],
                } if isinstance(icp, dict) else {},
                "beachhead_market": str(beachhead.get("statement", "") if isinstance(beachhead, dict) else beachhead)[:140],
                "customer_segments": [
                    f"{s.get('segment', '')} ({s.get('priority', '')})"[:70]
                    for s in (gtm_data.get("customer_segments") or [])[:3]
                    if isinstance(s, dict)
                ],
                "positioning_statement": str(pos.get("statement", "") if isinstance(pos, dict) else pos)[:140],
                "unique_selling_proposition": str(usp.get("statement", "") if isinstance(usp, dict) else usp)[:140],
                "pricing_strategy": {
                    "model": str(pricing.get("model", ""))[:80],
                    "tiers": [str(t)[:60] for t in (pricing.get("recommended_tiers") or [])[:3]],
                } if isinstance(pricing, dict) else {},
                "acquisition_channels": [
                    {"channel": str(c.get("channel", ""))[:50], "tactic": str(c.get("tactic") or "")[:90]}
                    for c in (gtm_data.get("customer_acquisition_channels") or [])[:3]
                    if isinstance(c, dict)
                ],
                "marketing_strategy": [
                    f"{m.get('pillar', '')}: {str(m.get('description') or '')[:70]}"[:90]
                    for m in (gtm_data.get("marketing_strategy") or [])[:3]
                    if isinstance(m, dict)
                ],
                "sales_strategy": [
                    f"{s.get('pillar', '')}: {str(s.get('description') or '')[:70]}"[:90]
                    for s in (gtm_data.get("sales_strategy") or [])[:3]
                    if isinstance(s, dict)
                ],
                "launch_plan": [
                    {
                        "phase": str(p.get("phase", ""))[:40],
                        "objectives": [str(o)[:60] for o in (p.get("objectives") or [])[:2]],
                    }
                    for p in (gtm_data.get("launch_plan") or [])[:3]
                    if isinstance(p, dict)
                ],
                "first_100_customers": [
                    f"{s.get('step', '')} ({s.get('target_channel', '')}): {str(s.get('execution_tactic') or '')[:80]}"
                    for s in (gtm_data.get("first_100_customers_strategy") or [])[:3]
                    if isinstance(s, dict)
                ],
                "growth_roadmap": [
                    f"{g.get('timeframe', '')}: {str(g.get('milestone') or '')[:70]}"[:90]
                    for g in (gtm_data.get("growth_roadmap") or [])[:3]
                    if isinstance(g, dict)
                ],
                "key_business_kpis": [
                    f"{k.get('kpi', '')}: {k.get('target', '')}"[:80]
                    for k in (gtm_data.get("key_business_kpis") or [])[:3]
                    if isinstance(k, dict)
                ],
                "risks_during_launch": [
                    {"risk": str(r.get("risk", ""))[:80], "mitigation": str(r.get("mitigation") or "")[:90]}
                    for r in (gtm_data.get("risks_during_launch") or [])[:2]
                    if isinstance(r, dict)
                ],
                "success_metrics": [
                    f"{m.get('metric', '')}: {m.get('threshold', '')}"[:80]
                    for m in (gtm_data.get("success_metrics") or [])[:3]
                    if isinstance(m, dict)
                ],
            }

        advisor_context: dict[str, Any] = {
            "startup_idea": {
                "startup_name": idea_data.get("startup_name") or report.get("title", "Startup Venture"),
                "original_idea": str(idea_data.get("original_idea") or report.get("startup_overview", ""))[:400],
                "industry": idea_data.get("industry") or report.get("industry", ""),
                "problem_statement": str(idea_data.get("problem_statement") or report.get("problem_statement", ""))[:320],
                "proposed_solution": str(idea_data.get("proposed_solution") or report.get("proposed_solution", ""))[:320],
                "target_customers": str(idea_data.get("target_customers") or report.get("target_customers", ""))[:220],
                "business_model": str(idea_data.get("business_model") or report.get("business_model", ""))[:180],
                "value_proposition": str(idea_data.get("value_proposition") or report.get("executive_summary", ""))[:320],
            },
            "search_results": compact_search,
            "market_analysis": {
                **summarize_market_context(market_data),
                "research_summary": str(market_data.get("research_summary") or report.get("market_research", ""))[:450],
            },
            "competitor_analysis": summarize_competitor_context(competitor_data),
            "swot_analysis": summarize_swot_context(swot_data),
            "mvp_recommendations": compact_mvp,
            "gtm_strategy": compact_gtm,
            "report_scores": report.get("scores") or {},
            "recommendations": [str(r)[:220] for r in (report.get("recommendations") or [])[:4]],
            "final_conclusion": str(report.get("final_conclusion", ""))[:360],
        }

        if isinstance(decision_data, dict) and decision_data:
            exec_dec = decision_data.get("executive_decision") or {}
            cons = decision_data.get("consistency_report") or {}
            inv = decision_data.get("investor_intelligence") or {}
            fnd = decision_data.get("founder_intelligence") or {}
            advisor_context["strategic_decision"] = {
                "verdict": exec_dec.get("verdict", ""),
                "verdict_confidence": exec_dec.get("verdict_confidence", ""),
                "should_proceed_rationale": str(exec_dec.get("should_proceed_rationale", ""))[:260],
                "top_three_priorities": (exec_dec.get("top_three_priorities") or [])[:3],
                "critical_assumptions_to_validate": (exec_dec.get("critical_assumptions_to_validate") or [])[:3],
                "recommended_first_milestone": str(exec_dec.get("recommended_first_milestone", ""))[:200],
                "consistency_summary": cons.get("summary", ""),
                "consistency_issues": [
                    f"{iss.get('area', '')}: {iss.get('conflict_description', '')}"[:160]
                    for iss in (cons.get("issues") or [])[:3]
                    if isinstance(iss, dict)
                ],
                "investor_readiness": str(inv.get("investment_readiness", ""))[:180],
                "founder_tradeoffs": (fnd.get("decision_tradeoffs") or [])[:2],
                "scorecard": [
                    f"{s.get('dimension', '')}: {s.get('rating', '')}"
                    for s in (decision_data.get("business_scorecard") or [])
                    if isinstance(s, dict)
                ],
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

    def get_history(self, session_id: str) -> list[dict[str, Any]]:
        """Return shallow copy of recorded conversation turns for a session."""
        session = self.get_session(session_id)
        if not session:
            return []
        with self._lock:
            return [dict(turn) for turn in session.history]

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
            history_snapshot = [
                {"role": str(turn.get("role", "user")), "content": str(turn.get("content", ""))}
                for turn in session.history
            ]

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
                active_session.history.append(
                    {
                        "role": "assistant",
                        "content": response.answer,
                        "referenced_sections": list(response.referenced_sections),
                        "actionable_next_steps": list(response.actionable_next_steps),
                        "follow_up_questions": list(response.follow_up_questions),
                        "follow_up_prompts": list(response.follow_up_prompts),
                    }
                )
                if len(active_session.history) > self.max_history_messages:
                    active_session.history = active_session.history[-self.max_history_messages:]

        return response


# Singleton instance shared across idea validation and advisor routes
advisor_service = AdvisorService()
