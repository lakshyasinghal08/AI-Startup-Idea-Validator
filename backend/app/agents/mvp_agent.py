"""
MVP Feature Recommendation Agent
================================
Purpose:
    Synthesizes upstream Idea, Market, Competitor, and SWOT findings via LLM
    reasoning to produce a lean, strongly-typed MoSCoW MVP feature roadmap,
    development priority sequence, pragmatic tech stack, timeline estimate,
    validation metrics, and go/no-go success criteria.
"""

import json
import os
import sys
import time
from typing import Any

from pydantic import BaseModel

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger
from app.prompt import MVP_RECOMMENDATION_PROMPT
from app.schemas.idea_schema import (
    MVPDevelopmentPhase,
    MVPFeatureItem,
    MVPRecommendationOutput,
    MVPSuccessCriterion,
    MVPTechStackItem,
    MVPValidationMetric,
)
from app.services.llm_service import LLMService, llm_service


class MVPRecommendationAgent:
    """
    Agent responsible for generating a pragmatic, validation-focused MVP roadmap
    grounded in Idea, Market, Competitor, and SWOT intelligence.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _summarize_market_context(market_data: dict[str, Any] | None) -> dict[str, Any]:
        """Extract compact, high-signal market context for prompt efficiency."""
        if not isinstance(market_data, dict) or not market_data:
            return {"status": "Market analysis data not available."}

        return {
            "industry": market_data.get("industry", ""),
            "market_size": market_data.get("market_size", ""),
            "growth_rate": market_data.get("growth_rate") or market_data.get("cagr", ""),
            "customer_segments": (market_data.get("customer_segments") or [])[:5],
            "trends": (market_data.get("trends") or [])[:5],
            "opportunities": (market_data.get("opportunities") or [])[:5],
            "challenges": (market_data.get("challenges") or [])[:5],
        }

    @staticmethod
    def _summarize_competitor_context(competitor_data: dict[str, Any] | None) -> dict[str, Any]:
        """Extract key competitor gaps, strengths, and pricing benchmarks."""
        if not isinstance(competitor_data, dict) or not competitor_data:
            return {"status": "Competitor analysis data not available."}

        competitors_summary: list[dict[str, Any]] = []
        for comp in (competitor_data.get("direct_competitors") or [])[:5]:
            if isinstance(comp, dict):
                competitors_summary.append({
                    "name": comp.get("name", ""),
                    "offering": comp.get("offering", ""),
                    "pricing": comp.get("pricing", ""),
                    "strengths": (comp.get("strengths") or [])[:3],
                    "weaknesses": (comp.get("weaknesses") or [])[:3],
                })
            elif isinstance(comp, str) and comp.strip():
                competitors_summary.append({"name": comp.strip()})

        return {
            "direct_competitors": competitors_summary,
            "market_gaps": (competitor_data.get("market_gaps") or [])[:5],
            "market_gap": competitor_data.get("market_gap", ""),
            "unique_opportunities": (competitor_data.get("unique_opportunities") or [])[:4],
            "defensive_moats": (competitor_data.get("defensive_moats") or [])[:4],
            "comparison_summary": competitor_data.get("comparison_summary", ""),
        }

    @staticmethod
    def _summarize_swot_context(swot_data: BaseModel | dict[str, Any] | None) -> dict[str, Any]:
        """Extract compact SWOT quadrants, key risks, and mitigations."""
        if isinstance(swot_data, BaseModel):
            swot_dict = swot_data.model_dump()
        elif isinstance(swot_data, dict):
            swot_dict = swot_data
        else:
            return {"status": "SWOT analysis data not available."}

        if not swot_dict:
            return {"status": "SWOT analysis data not available."}

        return {
            "strengths": (swot_dict.get("strengths") or [])[:4],
            "weaknesses": (swot_dict.get("weaknesses") or [])[:4],
            "opportunities": (swot_dict.get("opportunities") or [])[:4],
            "threats": (swot_dict.get("threats") or [])[:4],
            "technical_risks": (swot_dict.get("technical_risks") or [])[:3],
            "business_risks": (swot_dict.get("business_risks") or [])[:3],
            "risk_mitigation_recommendations": (
                swot_dict.get("risk_mitigation_recommendations") or []
            )[:4],
            "overall_strategic_summary": swot_dict.get("overall_strategic_summary", ""),
        }

    @staticmethod
    def _normalize_feature_bucket(
        raw_items: Any,
        default_priority: str,
        seen_names: set[str],
    ) -> list[MVPFeatureItem]:
        """Parse and deduplicate a MoSCoW feature bucket into strongly-typed items."""
        if not isinstance(raw_items, list):
            return []

        items: list[MVPFeatureItem] = []
        for entry in raw_items:
            if isinstance(entry, MVPFeatureItem):
                name = entry.name.strip()
                norm = name.lower()
                if not name or norm in seen_names:
                    continue
                seen_names.add(norm)
                items.append(
                    MVPFeatureItem(
                        name=name,
                        description=entry.description.strip() or name,
                        reasoning=entry.reasoning.strip()
                        or f"Addresses core validation objectives for {default_priority} scope.",
                        priority=default_priority,
                        implementation_effort=entry.implementation_effort.strip() or "Medium",
                    )
                )
            elif isinstance(entry, dict):
                name = str(entry.get("name") or entry.get("feature") or "").strip()
                norm = name.lower()
                if not name or norm in seen_names:
                    continue
                seen_names.add(norm)
                description = str(
                    entry.get("description") or entry.get("user_value") or name
                ).strip()
                reasoning = str(
                    entry.get("reasoning")
                    or entry.get("rationale")
                    or entry.get("user_value")
                    or f"Targeted for {default_priority} validation scope."
                ).strip()
                effort = str(entry.get("implementation_effort") or entry.get("effort") or "Medium").strip()
                items.append(
                    MVPFeatureItem(
                        name=name,
                        description=description,
                        reasoning=reasoning,
                        priority=default_priority,
                        implementation_effort=effort,
                    )
                )
            elif isinstance(entry, str) and entry.strip():
                name = entry.strip()
                norm = name.lower()
                if norm in seen_names:
                    continue
                seen_names.add(norm)
                items.append(
                    MVPFeatureItem(
                        name=name,
                        description=name,
                        reasoning=f"Prioritized in {default_priority} scope based on venture validation needs.",
                        priority=default_priority,
                        implementation_effort="Medium",
                    )
                )

        return items

    @staticmethod
    def _normalize_phases(raw_phases: Any) -> list[MVPDevelopmentPhase]:
        """Normalize development priority steps into deduplicated Pydantic models."""
        if not isinstance(raw_phases, list):
            return []

        seen: set[str] = set()
        phases: list[MVPDevelopmentPhase] = []
        for idx, entry in enumerate(raw_phases, start=1):
            if isinstance(entry, MVPDevelopmentPhase):
                key = entry.phase.strip().lower()
                if key and key not in seen:
                    seen.add(key)
                    phases.append(entry)
            elif isinstance(entry, dict):
                phase = str(entry.get("phase") or entry.get("step") or f"Phase {idx}").strip()
                focus = str(entry.get("focus") or entry.get("deliverable") or "").strip()
                reasoning = str(entry.get("reasoning") or entry.get("rationale") or "").strip()
                key = f"{phase.lower()}::{focus.lower()}"
                if (phase or focus) and key not in seen:
                    seen.add(key)
                    phases.append(
                        MVPDevelopmentPhase(
                            phase=phase,
                            focus=focus or phase,
                            reasoning=reasoning or "Sequenced to validate core demand with minimal rework.",
                        )
                    )
            elif isinstance(entry, str) and entry.strip():
                text = entry.strip()
                key = text.lower()
                if key not in seen:
                    seen.add(key)
                    phases.append(
                        MVPDevelopmentPhase(
                            phase=f"Phase {idx}",
                            focus=text,
                            reasoning="Ordered to test highest-priority product assumption first.",
                        )
                    )
        return phases

    @staticmethod
    def _normalize_tech_stack(raw_stack: Any) -> list[MVPTechStackItem]:
        """Normalize suggested tech stack recommendations without duplicates."""
        if not isinstance(raw_stack, list):
            return []

        seen: set[str] = set()
        stack: list[MVPTechStackItem] = []
        for entry in raw_stack:
            if isinstance(entry, MVPTechStackItem):
                key = entry.technology.strip().lower()
                if key and key not in seen:
                    seen.add(key)
                    stack.append(entry)
            elif isinstance(entry, dict):
                layer = str(entry.get("layer") or entry.get("category") or "Core Stack").strip()
                technology = str(entry.get("technology") or entry.get("name") or "").strip()
                reasoning = str(entry.get("reasoning") or entry.get("rationale") or "").strip()
                key = technology.lower()
                if technology and key not in seen:
                    seen.add(key)
                    stack.append(
                        MVPTechStackItem(
                            layer=layer,
                            technology=technology,
                            reasoning=reasoning or "Selected for rapid MVP iteration and low operational overhead.",
                        )
                    )
            elif isinstance(entry, str) and entry.strip():
                tech = entry.strip()
                key = tech.lower()
                if key not in seen:
                    seen.add(key)
                    stack.append(
                        MVPTechStackItem(
                            layer="Application",
                            technology=tech,
                            reasoning="Pragmatic, proven component enabling rapid MVP validation.",
                        )
                    )
        return stack

    @staticmethod
    def _normalize_metrics(raw_metrics: Any) -> list[MVPValidationMetric]:
        """Normalize validation metrics into strongly-typed models."""
        if not isinstance(raw_metrics, list):
            return []

        seen: set[str] = set()
        metrics: list[MVPValidationMetric] = []
        for entry in raw_metrics:
            if isinstance(entry, MVPValidationMetric):
                key = entry.metric.strip().lower()
                if key and key not in seen:
                    seen.add(key)
                    metrics.append(entry)
            elif isinstance(entry, dict):
                metric = str(entry.get("metric") or entry.get("name") or "").strip()
                target = str(entry.get("target") or entry.get("benchmark") or "Track baseline vs cohort target").strip()
                reasoning = str(entry.get("reasoning") or entry.get("rationale") or "").strip()
                key = metric.lower()
                if metric and key not in seen:
                    seen.add(key)
                    metrics.append(
                        MVPValidationMetric(
                            metric=metric,
                            target=target,
                            reasoning=reasoning or "Measures real user engagement with the MVP core value loop.",
                        )
                    )
            elif isinstance(entry, str) and entry.strip():
                metric = entry.strip()
                key = metric.lower()
                if key not in seen:
                    seen.add(key)
                    metrics.append(
                        MVPValidationMetric(
                            metric=metric,
                            target="Establish baseline within initial pilot cohort",
                            reasoning="Directly tracks adoption and recurring utility during MVP validation.",
                        )
                    )
        return metrics

    @staticmethod
    def _normalize_success_criteria(raw_criteria: Any) -> list[MVPSuccessCriterion]:
        """Normalize go/no-go success criteria into deduplicated Pydantic models."""
        if not isinstance(raw_criteria, list):
            return []

        seen: set[str] = set()
        criteria: list[MVPSuccessCriterion] = []
        for entry in raw_criteria:
            if isinstance(entry, MVPSuccessCriterion):
                key = entry.criterion.strip().lower()
                if key and key not in seen:
                    seen.add(key)
                    criteria.append(entry)
            elif isinstance(entry, dict):
                criterion = str(entry.get("criterion") or entry.get("benchmark") or "").strip()
                reasoning = str(entry.get("reasoning") or entry.get("rationale") or "").strip()
                key = criterion.lower()
                if criterion and key not in seen:
                    seen.add(key)
                    criteria.append(
                        MVPSuccessCriterion(
                            criterion=criterion,
                            reasoning=reasoning or "Validates product-market pull before committing post-MVP scale spend.",
                        )
                    )
            elif isinstance(entry, str) and entry.strip():
                criterion = entry.strip()
                key = criterion.lower()
                if key not in seen:
                    seen.add(key)
                    criteria.append(
                        MVPSuccessCriterion(
                            criterion=criterion,
                            reasoning="Provides clear empirical go/no-go threshold after initial pilot.",
                        )
                    )
        return criteria

    def execute(
        self,
        extracted_idea: dict[str, Any],
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: BaseModel | dict[str, Any] | None = None,
    ) -> MVPRecommendationOutput:
        """
        Synthesize an evidence-grounded, strongly-typed MVP recommendation roadmap.
        """
        if not isinstance(extracted_idea, dict):
            raise TypeError("extracted_idea must be a dictionary.")
        if not extracted_idea:
            raise ValueError("extracted_idea must be a non-empty dictionary.")

        title = (
            extracted_idea.get("startup_name")
            or extracted_idea.get("title")
            or "Startup Venture"
        )
        start_time = time.perf_counter()
        logger.info("[MVPAgent] Started for '%s'", title)

        idea_context = {
            "startup_name": title,
            "industry": extracted_idea.get("industry", "Technology & Services"),
            "problem_statement": (
                extracted_idea.get("problem_statement")
                or extracted_idea.get("problem")
                or ""
            ),
            "proposed_solution": (
                extracted_idea.get("proposed_solution")
                or extracted_idea.get("solution")
                or ""
            ),
            "target_customers": (
                extracted_idea.get("target_customers")
                or extracted_idea.get("target_users")
                or ""
            ),
            "business_model": extracted_idea.get("business_model", ""),
            "value_proposition": extracted_idea.get("value_proposition", ""),
        }
        market_context = self._summarize_market_context(market_data)
        competitor_context = self._summarize_competitor_context(competitor_data)
        swot_context = self._summarize_swot_context(swot_data)

        user_prompt = f"""Design a lean, validation-first MVP Feature Recommendation roadmap for this startup.

STARTUP INFORMATION:
{json.dumps(idea_context, indent=2, ensure_ascii=False)}

MARKET ANALYSIS SUMMARY:
{json.dumps(market_context, indent=2, ensure_ascii=False)}

COMPETITOR ANALYSIS SUMMARY:
{json.dumps(competitor_context, indent=2, ensure_ascii=False)}

SWOT & RISK SUMMARY:
{json.dumps(swot_context, indent=2, ensure_ascii=False)}

REQUIREMENTS:
- Recommend only the minimum features required to validate core customer demand and differentiation.
- Every recommendation must cite upstream customer problems, market opportunities, competitor gaps, or SWOT findings in its reasoning.
- Exclude premature enterprise bloat and list those exclusions cleanly under wont_have_features.
- Avoid duplicates across MoSCoW feature buckets and keep tech stack and timeline realistic for a lean MVP build.
"""

        logger.info("[MVPAgent] Generating recommendations for '%s'", title)
        result = self.llm_service.generate_structured_json_sync(
            system_prompt=MVP_RECOMMENDATION_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
        )

        if not isinstance(result, dict):
            raise TypeError("MVP recommendation returned an invalid response from LLM.")
        if not result:
            raise ValueError("MVP recommendation response is empty.")

        core_value = str(
            result.get("core_value_proposition")
            or result.get("core_value_loop")
            or ""
        ).strip()
        raw_must = result.get("must_have_features")
        if not core_value and not raw_must:
            raise ValueError("MVP recommendation response is missing core value proposition and must-have features.")

        seen_features: set[str] = set()
        must_have = self._normalize_feature_bucket(raw_must, "Must Have", seen_features)
        should_have = self._normalize_feature_bucket(
            result.get("should_have_features"),
            "Should Have",
            seen_features,
        )
        could_have = self._normalize_feature_bucket(
            result.get("could_have_features"),
            "Could Have",
            seen_features,
        )
        wont_have = self._normalize_feature_bucket(
            result.get("wont_have_features") or result.get("deferred_features"),
            "Won't Have",
            seen_features,
        )

        if not core_value:
            core_value = str(idea_context.get("value_proposition") or idea_context.get("proposed_solution") or title)

        timeline = str(result.get("estimated_mvp_timeline") or "").strip()
        if not timeline:
            weeks = result.get("estimated_mvp_timeline_weeks")
            timeline = f"{weeks} weeks" if isinstance(weeks, int) and weeks > 0 else "6-8 weeks"

        output = MVPRecommendationOutput(
            core_value_proposition=core_value,
            must_have_features=must_have,
            should_have_features=should_have,
            could_have_features=could_have,
            wont_have_features=wont_have,
            recommended_development_priority=self._normalize_phases(
                result.get("recommended_development_priority")
            ),
            suggested_tech_stack=self._normalize_tech_stack(
                result.get("suggested_tech_stack") or result.get("recommended_tech_stack")
            ),
            estimated_mvp_timeline=timeline,
            validation_metrics=self._normalize_metrics(result.get("validation_metrics")),
            success_criteria=self._normalize_success_criteria(result.get("success_criteria")),
        )

        duration = round(time.perf_counter() - start_time, 3)
        logger.info("[MVPAgent] Completed for '%s' (duration=%.2fs)", title, duration)
        return output


# Singleton instance
mvp_agent = MVPRecommendationAgent()


if __name__ == "__main__":
    agent = MVPRecommendationAgent()
    print("MVPRecommendationAgent initialized cleanly:", agent.__class__.__name__)
