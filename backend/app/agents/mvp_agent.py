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
import re
import time
from typing import Any, ClassVar

from pydantic import BaseModel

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
from app.utils.helpers import (
    summarize_competitor_context,
    summarize_idea_context,
    summarize_market_context,
    summarize_swot_context,
)


class MVPRecommendationAgent:
    """
    Agent responsible for generating a pragmatic, validation-focused MVP roadmap
    grounded in Idea, Market, Competitor, and SWOT intelligence.
    """

    MAX_MUST_HAVE_FEATURES: ClassVar[int] = 5

    _EFFORT_ALIASES: ClassVar[dict[str, str]] = {
        "low": "Low",
        "easy": "Low",
        "quick": "Low",
        "small": "Low",
        "medium": "Medium",
        "moderate": "Medium",
        "normal": "Medium",
        "high": "High",
        "hard": "High",
        "complex": "High",
        "large": "High",
    }

    _EFFORT_RANK: ClassVar[dict[str, int]] = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
    }

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @classmethod
    def _normalize_effort(cls, raw_effort: Any) -> str:
        """Normalize raw LLM effort labels into canonical Low / Medium / High tiers."""
        cleaned = str(raw_effort or "").strip()
        if not cleaned:
            return "Medium"
        return cls._EFFORT_ALIASES.get(cleaned.lower(), "Medium")

    @classmethod
    def _normalize_feature_bucket(
        cls,
        raw_items: Any,
        default_priority: str,
        seen_names: set[str],
    ) -> list[MVPFeatureItem]:
        """Parse, deduplicate, and priority-sort a MoSCoW feature bucket."""
        if not isinstance(raw_items, list):
            return []

        items: list[MVPFeatureItem] = []
        for entry in raw_items:
            if isinstance(entry, MVPFeatureItem):
                name = entry.name.strip()
                norm = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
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
                        implementation_effort=cls._normalize_effort(entry.implementation_effort),
                    )
                )
            elif isinstance(entry, dict):
                name = str(entry.get("name") or entry.get("feature") or "").strip()
                norm = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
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
                effort = cls._normalize_effort(
                    entry.get("implementation_effort") or entry.get("effort")
                )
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
                norm = re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()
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

        items.sort(key=lambda item: cls._EFFORT_RANK.get(item.implementation_effort, 2))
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

        idea_context = summarize_idea_context(extracted_idea, default_title=title)
        market_context = summarize_market_context(market_data)
        competitor_context = summarize_competitor_context(competitor_data)
        swot_context = summarize_swot_context(swot_data)

        user_prompt = f"""Design a lean, validation-first MVP Feature Recommendation roadmap for this startup.

STARTUP INFORMATION:
{json.dumps(idea_context, separators=(",", ":"), ensure_ascii=False)}

MARKET ANALYSIS SUMMARY:
{json.dumps(market_context, separators=(",", ":"), ensure_ascii=False)}

COMPETITOR ANALYSIS SUMMARY:
{json.dumps(competitor_context, separators=(",", ":"), ensure_ascii=False)}

SWOT & RISK SUMMARY:
{json.dumps(swot_context, separators=(",", ":"), ensure_ascii=False)}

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
            max_tokens=4096,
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

        if not must_have:
            raise ValueError("MVP recommendation response must include at least one Must Have feature.")

        if len(must_have) > self.MAX_MUST_HAVE_FEATURES:
            overflow = must_have[self.MAX_MUST_HAVE_FEATURES :]
            must_have = must_have[: self.MAX_MUST_HAVE_FEATURES]
            demoted = [
                MVPFeatureItem(
                    name=item.name,
                    description=item.description,
                    reasoning=f"{item.reasoning} (Demoted from Must Have to keep v1 MVP scope lean.)",
                    priority="Should Have",
                    implementation_effort=item.implementation_effort,
                )
                for item in overflow
            ]
            should_have = demoted + should_have
            should_have.sort(key=lambda item: self._EFFORT_RANK.get(item.implementation_effort, 2))
            logger.warning(
                "[MVPAgent] Capped must_have_features at %d; demoted %d overflow item(s) to Should Have.",
                self.MAX_MUST_HAVE_FEATURES,
                len(demoted),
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
