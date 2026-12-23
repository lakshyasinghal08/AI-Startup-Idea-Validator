"""
Multi-Agent Validation Orchestrator
===================================
Purpose:
    Central coordinator governing the sequential execution, context passing,
    stage-level latency telemetry, error isolation, and Milestone 3 extensibility
    of the startup validation multi-agent pipeline.

Milestone 2 Execution Pipeline:
    User Startup Idea
        -> Idea Agent
        -> Search Agent
        -> Market Agent
        -> Competitor Agent
        -> Combined Structured Result

Milestone 3 Extensibility:
    Additional downstream agents (e.g., SWOT Agent, Report Agent) can be
    registered via `register_stage()` without altering the core coordinator.
"""

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from app.agents.competitor_agent import CompetitorAgent, competitor_agent
from app.agents.gtm_agent import GoToMarketStrategyAgent, gtm_agent
from app.agents.idea_agent import IdeaAgent, idea_agent
from app.agents.market_agent import MarketAgent, market_agent
from app.agents.mvp_agent import MVPRecommendationAgent, mvp_agent
from app.agents.search_agent import SearchAgent, search_agent
from app.agents.swot_agent import SWOTAgent, swot_agent
from app.core.logging import logger
from app.schemas.idea_schema import (
    GoToMarketStrategyOutput,
    MVPRecommendationOutput,
    StrategicDecisionBrief,
)
from app.services.decision_engine import StrategicDecisionEngine, decision_engine
from app.services.llm_service import LLMConfigurationError
from app.services.tavily_service import TavilyConfigurationError


class OrchestrationError(Exception):
    """
    Domain exception raised when a critical orchestrated agent stage fails.
    Carries sanitized HTTP status codes and client-safe error details.
    """

    def __init__(self, stage: str, status_code: int, detail: str):
        self.stage = stage
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


@dataclass
class PipelineContext:
    """Shared state container passed sequentially across all orchestrated stages."""

    original_idea: str
    user_overrides: dict[str, Any] = field(default_factory=dict)
    idea_agent_output: dict[str, Any] = field(default_factory=dict)
    consolidated_idea: dict[str, Any] = field(default_factory=dict)
    search_results: list[dict[str, Any]] = field(default_factory=list)
    market_analysis: dict[str, Any] = field(default_factory=dict)
    competitor_analysis: dict[str, Any] = field(default_factory=dict)
    # Milestone 3 extensible context slots
    swot_analysis: dict[str, Any] = field(default_factory=dict)
    mvp_recommendations: MVPRecommendationOutput | None = None
    gtm_strategy: GoToMarketStrategyOutput | None = None
    strategic_decision: StrategicDecisionBrief | None = None
    advisor_context: dict[str, Any] = field(default_factory=dict)
    extra_results: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    stage_timings: dict[str, float] = field(default_factory=dict)
    total_execution_time: float = 0.0


@dataclass
class PipelineStage:
    """Descriptor for extensible downstream orchestration stages (Milestone 3+)."""

    name: str
    handler: Callable[[PipelineContext], Any]
    critical: bool = False


class ValidationOrchestrator:
    """
    Single coordinator responsible for sequencing agents, passing upstream
    context downstream, measuring per-stage timings, and handling errors safely.
    """

    def __init__(
        self,
        idea_agent_instance: IdeaAgent | None = None,
        search_agent_instance: SearchAgent | None = None,
        market_agent_instance: MarketAgent | None = None,
        competitor_agent_instance: CompetitorAgent | None = None,
        swot_agent_instance: SWOTAgent | None = None,
        mvp_agent_instance: MVPRecommendationAgent | None = None,
        gtm_agent_instance: GoToMarketStrategyAgent | None = None,
        decision_engine_instance: StrategicDecisionEngine | None = None,
        extra_stages: list[PipelineStage] | None = None,
    ):
        self.idea_agent = idea_agent_instance or idea_agent
        self.search_agent = search_agent_instance or search_agent
        self.market_agent = market_agent_instance or market_agent
        self.competitor_agent = competitor_agent_instance or competitor_agent
        self.swot_agent = swot_agent_instance or swot_agent
        self.mvp_agent = mvp_agent_instance or mvp_agent
        self.gtm_agent = gtm_agent_instance or gtm_agent
        self.decision_engine = decision_engine_instance or decision_engine
        self._extra_stages: list[PipelineStage] = list(extra_stages or [])

    def register_stage(
        self,
        name: str,
        handler: Callable[[PipelineContext], Any],
        critical: bool = False,
    ) -> None:
        """Register an additional downstream stage for extensible multi-agent pipelines."""
        self._extra_stages.append(PipelineStage(name=name, handler=handler, critical=critical))

    @staticmethod
    def _build_consolidated_idea(
        raw_idea: str,
        extracted: dict[str, Any],
        user_overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Combine Original Idea, Idea Agent structured output, and explicit user fields
        into a unified idea context dictionary without awkward title truncation.
        """
        overrides = user_overrides or {}
        extracted_name = str(extracted.get("startup_name", "")).strip()
        explicit_title = overrides.get("title")

        if explicit_title and explicit_title not in ("Startup Idea", ""):
            raw_prefix = raw_idea.split(".")[0].strip()[:60]
            if explicit_title == raw_prefix and extracted_name and extracted_name != "Startup Venture":
                startup_name = extracted_name
            else:
                startup_name = str(explicit_title)
        else:
            startup_name = extracted_name or "Startup Venture"

        if len(startup_name) > 60 and extracted_name:
            startup_name = extracted_name

        explicit_market = overrides.get("target_market")
        industry = (
            str(explicit_market)
            if explicit_market and explicit_market != "Technology & Services"
            else str(extracted.get("industry", "Technology & Services"))
        )
        problem = str(
            overrides.get("problem_statement")
            or extracted.get("problem_statement")
            or extracted.get("problem")
            or "Fragmented workflows and lack of specialized automation."
        )
        solution = str(
            overrides.get("solution")
            or extracted.get("proposed_solution")
            or extracted.get("solution")
            or "Intelligent platform automating workflow execution."
        )
        target_customers = str(
            overrides.get("target_audience")
            or extracted.get("target_customers")
            or extracted.get("target_users")
            or "Target users and institutional teams"
        )
        business_model = str(
            overrides.get("monetization_model")
            or extracted.get("business_model")
            or "Freemium Subscription (SaaS)"
        )
        value_proposition = str(
            extracted.get("value_proposition")
            or "Automated, scalable intelligence for higher productivity."
        )

        result: dict[str, Any] = {
            "original_idea": raw_idea,
            "startup_name": startup_name,
            "industry": industry,
            "problem_statement": problem,
            "proposed_solution": solution,
            "target_customers": target_customers,
            "business_model": business_model,
            "value_proposition": value_proposition,
        }
        raw_keywords = extracted.get("search_keywords")
        if isinstance(raw_keywords, list) and raw_keywords:
            result["search_keywords"] = [str(k).strip() for k in raw_keywords if str(k).strip()][:5]
        return result

    def _execute_stage(
        self,
        stage_name: str,
        operation: Callable[[], Any],
        context: PipelineContext,
        critical: bool = True,
        error_prefix: str = "Agent execution failed",
        default_status_code: int = 500,
    ) -> Any:
        """
        Execute a single pipeline stage with structured start/completion logging,
        latency measurement, and clean error handling.
        """
        logger.info("[Orchestrator] %s Started", stage_name)
        stage_start = time.perf_counter()

        try:
            output = operation()
        except (LLMConfigurationError, TavilyConfigurationError) as exc:
            duration = round(time.perf_counter() - stage_start, 3)
            context.stage_timings[stage_name] = duration
            logger.error("[Orchestrator] %s Failed after %.2fs: %s", stage_name, duration, exc)
            raise OrchestrationError(
                stage=stage_name,
                status_code=400,
                detail=str(exc),
            ) from exc
        except Exception as exc:
            duration = round(time.perf_counter() - stage_start, 3)
            context.stage_timings[stage_name] = duration
            if critical:
                logger.error("[Orchestrator] %s Failed after %.2fs: %s", stage_name, duration, exc)
                raise OrchestrationError(
                    stage=stage_name,
                    status_code=default_status_code,
                    detail=f"{error_prefix}: {exc!s}",
                ) from exc
            logger.warning(
                "[Orchestrator] Non-critical stage '%s' failed after %.2fs (%s); continuing pipeline.",
                stage_name,
                duration,
                exc,
            )
            context.warnings.append(f"{stage_name} failed and was skipped: {exc!s}")
            return None

        duration = round(time.perf_counter() - stage_start, 3)
        context.stage_timings[stage_name] = duration
        logger.info("[Orchestrator] %s Completed (duration=%.2fs)", stage_name, duration)
        return output

    def run(
        self,
        raw_idea: str,
        user_overrides: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Execute the sequential multi-agent validation pipeline:
            Idea Agent -> Search Agent -> Market Agent -> Competitor Agent
            -> SWOT Agent -> MVP Recommendation -> Go-To-Market -> Extensible Stages
        """
        cleaned_idea = (raw_idea or "").strip()
        if not cleaned_idea:
            raise OrchestrationError(
                stage="Input Validation",
                status_code=422,
                detail="Idea text cannot be empty.",
            )

        pipeline_start = time.perf_counter()
        logger.info("[Orchestrator] Pipeline Started")

        context = PipelineContext(
            original_idea=cleaned_idea,
            user_overrides=user_overrides or {},
        )

        # Stage 1: Idea Agent (Original Idea -> Structured Venture Attributes)
        extracted = self._execute_stage(
            stage_name="Idea Agent",
            operation=lambda: self.idea_agent.extract_idea(context.original_idea),
            context=context,
            critical=True,
            error_prefix="LLM idea extraction failed",
            default_status_code=500,
        )
        if not isinstance(extracted, dict):
            raise OrchestrationError(
                stage="Idea Agent",
                status_code=500,
                detail="LLM idea extraction failed: invalid structured response.",
            )

        context.idea_agent_output = extracted
        context.consolidated_idea = self._build_consolidated_idea(
            raw_idea=context.original_idea,
            extracted=extracted,
            user_overrides=context.user_overrides,
        )

        # Stage 2: Search Agent (Original Idea + Idea Agent Output -> Tavily Results)
        search_results = self._execute_stage(
            stage_name="Search Agent",
            operation=lambda: self.search_agent.execute(context.consolidated_idea),
            context=context,
            critical=True,
            error_prefix="Market search failed",
            default_status_code=502,
        )
        context.search_results = search_results if isinstance(search_results, list) else []

        # Stage 3: Market Agent (Original Idea + Idea Agent + Search Results -> Market Analysis)
        market_analysis = self._execute_stage(
            stage_name="Market Agent",
            operation=lambda: self.market_agent.execute(
                context.consolidated_idea,
                context.search_results,
            ),
            context=context,
            critical=True,
            error_prefix="Market analysis failed",
            default_status_code=500,
        )
        context.market_analysis = market_analysis if isinstance(market_analysis, dict) else {}

        # Stage 4: Competitor Agent (Original Idea + Idea + Search + Market -> Competitor Analysis)
        competitor_analysis = self._execute_stage(
            stage_name="Competitor Agent",
            operation=lambda: self.competitor_agent.execute(
                context.consolidated_idea,
                context.search_results,
                market_data=context.market_analysis,
            ),
            context=context,
            critical=True,
            error_prefix="Competitor analysis failed",
            default_status_code=500,
        )
        context.competitor_analysis = (
            competitor_analysis if isinstance(competitor_analysis, dict) else {}
        )

        # Stage 5: SWOT & Risk Analysis Agent (Non-critical: preserves graceful fallback)
        swot_analysis = self._execute_stage(
            stage_name="SWOT Agent",
            operation=lambda: self.swot_agent.execute(
                context.consolidated_idea,
                context.market_analysis,
                context.competitor_analysis,
            ),
            context=context,
            critical=False,
            error_prefix="SWOT analysis failed",
            default_status_code=500,
        )
        context.swot_analysis = swot_analysis if isinstance(swot_analysis, dict) else {}

        # Stage 6: MVP Feature Recommendation Agent (Non-critical: preserves graceful fallback)
        mvp_recommendations = self._execute_stage(
            stage_name="MVP Recommendation",
            operation=lambda: self.mvp_agent.execute(
                context.consolidated_idea,
                market_data=context.market_analysis,
                competitor_data=context.competitor_analysis,
                swot_data=context.swot_analysis,
            ),
            context=context,
            critical=False,
            error_prefix="MVP recommendation failed",
            default_status_code=500,
        )
        if isinstance(mvp_recommendations, MVPRecommendationOutput):
            context.mvp_recommendations = mvp_recommendations
        elif isinstance(mvp_recommendations, dict) and mvp_recommendations:
            context.mvp_recommendations = MVPRecommendationOutput.model_validate(mvp_recommendations)
        else:
            context.mvp_recommendations = None

        # Stage 7: Go-To-Market Strategy Agent (Non-critical: preserves graceful fallback)
        gtm_strategy = self._execute_stage(
            stage_name="Go-To-Market",
            operation=lambda: self.gtm_agent.execute(
                context.consolidated_idea,
                market_data=context.market_analysis,
                competitor_data=context.competitor_analysis,
                swot_data=context.swot_analysis,
                mvp_data=context.mvp_recommendations,
            ),
            context=context,
            critical=False,
            error_prefix="Go-To-Market strategy generation failed",
            default_status_code=500,
        )
        if isinstance(gtm_strategy, GoToMarketStrategyOutput):
            context.gtm_strategy = gtm_strategy
        elif isinstance(gtm_strategy, dict) and gtm_strategy:
            context.gtm_strategy = GoToMarketStrategyOutput.model_validate(gtm_strategy)
        else:
            context.gtm_strategy = None

        # Deterministic Strategic Decision Support & Consistency Audit (zero extra LLM calls)
        try:
            context.strategic_decision = self.decision_engine.synthesize(
                consolidated_idea=context.consolidated_idea,
                search_results=context.search_results,
                market_data=context.market_analysis,
                competitor_data=context.competitor_analysis,
                swot_data=context.swot_analysis,
                mvp_data=context.mvp_recommendations,
                gtm_data=context.gtm_strategy,
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("[Orchestrator] Strategic Decision Engine failed (%s); continuing.", exc)
            context.warnings.append(f"Decision Engine skipped: {exc!s}")
            context.strategic_decision = None

        # Extensible Milestone 3+ downstream stages (when registered)
        for stage in self._extra_stages:
            def _run_extra(target_stage: PipelineStage = stage) -> Any:
                return target_stage.handler(context)

            stage_output = self._execute_stage(
                stage_name=stage.name,
                operation=_run_extra,
                context=context,
                critical=stage.critical,
                error_prefix=f"{stage.name} failed",
                default_status_code=500,
            )
            context.extra_results[stage.name] = stage_output

        context.total_execution_time = round(time.perf_counter() - pipeline_start, 3)
        logger.info(
            "[Orchestrator] Pipeline Completed (total_duration=%.2fs)",
            context.total_execution_time,
        )

        return {
            "status": "completed",
            "original_idea": context.original_idea,
            "idea_analysis": context.consolidated_idea,
            "raw_idea_extraction": context.idea_agent_output,
            "search_results": context.search_results,
            "market_analysis": context.market_analysis,
            "competitor_analysis": context.competitor_analysis,
            "swot_analysis": context.swot_analysis,
            "mvp_recommendations": context.mvp_recommendations,
            "gtm_strategy": context.gtm_strategy,
            "strategic_decision": context.strategic_decision,
            "pipeline_context": context,
            "warnings": context.warnings,
            "extra_results": context.extra_results,
            "stage_timings": context.stage_timings,
            "total_execution_time": context.total_execution_time,
        }


# Singleton orchestrator instance
orchestrator = ValidationOrchestrator()
