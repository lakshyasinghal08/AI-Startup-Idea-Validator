"""
Go-To-Market (GTM) Strategy Agent
=================================
Purpose:
    Synthesizes upstream Idea, Market, Competitor, SWOT, and MVP findings via
    LLM reasoning into a practical, early-stage 16-section Go-To-Market launch
    strategy using strongly-typed Pydantic models.
"""

import json
import time
from collections.abc import Callable
from typing import Any, TypeVar

from pydantic import BaseModel

from app.core.logging import logger
from app.prompt import GTM_STRATEGY_PROMPT
from app.schemas.idea_schema import (
    GoToMarketStrategyOutput,
    GTMAcquisitionChannel,
    GTMCustomerProfile,
    GTMCustomerSegment,
    GTMFirst100Step,
    GTMGrowthMilestone,
    GTMKPIItem,
    GTMLaunchPhase,
    GTMLaunchRisk,
    GTMPricingStrategy,
    GTMStrategyHighlight,
    GTMStrategyPillar,
    GTMSuccessMetric,
)
from app.services.llm_service import LLMService, llm_service
from app.utils.helpers import (
    clean_unique_strings,
    serialize_model,
    summarize_competitor_context,
    summarize_idea_context,
    summarize_market_context,
    summarize_swot_context,
)
from app.utils.validation import contains_template_placeholder

TModel = TypeVar("TModel", bound=BaseModel)


class GoToMarketStrategyAgent:
    """
    Agent responsible for converting completed validation intelligence into an
    actionable, capital-efficient early-stage Go-To-Market launch playbook.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @classmethod
    def _build_upstream_context(
        cls,
        market_data: dict[str, Any] | None,
        competitor_data: dict[str, Any] | None,
        swot_data: BaseModel | dict[str, Any] | None,
        mvp_data: BaseModel | dict[str, Any] | None,
    ) -> dict[str, dict[str, Any]]:
        """Assemble compact, token-efficient upstream stage summaries."""
        mvp = serialize_model(mvp_data)
        mvp_dict = mvp if isinstance(mvp, dict) else {}

        mvp_features = []
        for feat in (mvp_dict.get("must_have_features") or [])[:4]:
            if isinstance(feat, dict):
                mvp_features.append({
                    "name": str(feat.get("name", ""))[:80],
                    "description": str(feat.get("description", ""))[:110],
                    "reasoning": str(feat.get("reasoning", ""))[:90],
                })
            elif isinstance(feat, str) and feat.strip():
                mvp_features.append({"name": feat.strip()[:80]})

        return {
            "market": summarize_market_context(market_data),
            "competitors": summarize_competitor_context(competitor_data),
            "swot": summarize_swot_context(swot_data),
            "mvp": (
                {
                    "core_value_proposition": str(
                        mvp_dict.get("core_value_proposition")
                        or mvp_dict.get("core_value_loop", "")
                    )[:180],
                    "must_have_features": mvp_features,
                    "estimated_mvp_timeline": str(mvp_dict.get("estimated_mvp_timeline", ""))[:80],
                    "validation_metrics": (mvp_dict.get("validation_metrics") or [])[:3],
                }
                if mvp_dict
                else {"status": "MVP recommendation data not available."}
            ),
        }

    @staticmethod
    def _normalize_highlight(
        raw_value: Any,
        fallback_statement: str,
        default_reasoning: str,
    ) -> GTMStrategyHighlight:
        """Coerce string or dict highlight into GTMStrategyHighlight with reasoning."""
        if isinstance(raw_value, GTMStrategyHighlight):
            return raw_value
        if isinstance(raw_value, dict):
            statement = str(
                raw_value.get("statement")
                or raw_value.get("summary")
                or raw_value.get("description")
                or fallback_statement
            ).strip()
            reasoning = str(raw_value.get("reasoning") or default_reasoning).strip()
            if contains_template_placeholder(statement):
                statement = fallback_statement
            return GTMStrategyHighlight(
                statement=statement or fallback_statement,
                reasoning=reasoning or default_reasoning,
            )
        if isinstance(raw_value, str) and raw_value.strip():
            cleaned = raw_value.strip()
            if contains_template_placeholder(cleaned):
                cleaned = fallback_statement
            return GTMStrategyHighlight(
                statement=cleaned,
                reasoning=default_reasoning,
            )
        return GTMStrategyHighlight(statement=fallback_statement, reasoning=default_reasoning)

    @classmethod
    def _normalize_icp(
        cls,
        raw_icp: Any,
        default_audience: str,
    ) -> GTMCustomerProfile:
        """Coerce raw ICP payload into strongly-typed GTMCustomerProfile."""
        if isinstance(raw_icp, GTMCustomerProfile):
            return raw_icp
        if isinstance(raw_icp, dict):
            persona = str(raw_icp.get("persona_name") or default_audience or "Early Adopter").strip()
            demographics = str(
                raw_icp.get("demographics_and_role") or default_audience or "Early-stage target buyers"
            ).strip()
            reasoning = str(
                raw_icp.get("reasoning")
                or "Selected for acute problem urgency and short sales/adoption cycle."
            ).strip()
            return GTMCustomerProfile(
                persona_name=persona,
                demographics_and_role=demographics,
                core_pain_points=clean_unique_strings(raw_icp.get("core_pain_points"), max_items=5),
                buying_triggers=clean_unique_strings(raw_icp.get("buying_triggers"), max_items=5),
                reasoning=reasoning,
            )
        if isinstance(raw_icp, str) and raw_icp.strip():
            return GTMCustomerProfile(
                persona_name=raw_icp.strip(),
                demographics_and_role=default_audience or raw_icp.strip(),
                core_pain_points=[],
                buying_triggers=[],
                reasoning="Derived from upstream customer profile analysis.",
            )
        return GTMCustomerProfile(
            persona_name=default_audience or "Early Adopter Persona",
            demographics_and_role=default_audience or "Target beachhead buyers",
            reasoning="Aligned with target customer attributes from Idea Agent.",
        )

    @classmethod
    def _normalize_pricing(
        cls,
        raw_pricing: Any,
        default_model: str,
    ) -> GTMPricingStrategy:
        """Coerce raw pricing payload into strongly-typed GTMPricingStrategy."""
        if isinstance(raw_pricing, GTMPricingStrategy):
            return raw_pricing
        if isinstance(raw_pricing, dict):
            model = str(raw_pricing.get("model") or default_model or "Freemium / Tiered SaaS").strip()
            tiers = clean_unique_strings(raw_pricing.get("recommended_tiers"), max_items=5)
            reasoning = str(
                raw_pricing.get("reasoning")
                or "Designed to maximize early pilot conversion while protecting unit margins."
            ).strip()
            return GTMPricingStrategy(model=model, recommended_tiers=tiers, reasoning=reasoning)
        if isinstance(raw_pricing, str) and raw_pricing.strip():
            return GTMPricingStrategy(
                model=raw_pricing.strip(),
                recommended_tiers=[],
                reasoning="Calibrated to upstream business model and target audience budget.",
            )
        return GTMPricingStrategy(
            model=default_model or "Freemium + Paid Pilot",
            recommended_tiers=[],
            reasoning="Structured for capital-efficient early adopter onboarding.",
        )

    @staticmethod
    def _normalize_model_list(
        raw_items: Any,
        model_cls: type[TModel],
        key_attr: str,
        dict_normalizer: Callable[[dict[str, Any]], dict[str, Any]],
        str_factory: Callable[[str], TModel],
    ) -> list[TModel]:
        """Parse, coerce, and deduplicate a list of typed GTM Pydantic models."""
        if not isinstance(raw_items, list):
            return []

        seen: set[str] = set()
        results: list[TModel] = []
        for entry in raw_items:
            if isinstance(entry, model_cls):
                model_obj = entry
            elif isinstance(entry, dict):
                normalized_dict = dict_normalizer(entry)
                if not str(normalized_dict.get(key_attr, "")).strip():
                    continue
                model_obj = model_cls.model_validate(normalized_dict)
            elif isinstance(entry, str) and entry.strip():
                model_obj = str_factory(entry.strip())
            else:
                continue

            dedup_key = str(getattr(model_obj, key_attr, "")).strip().lower()
            if dedup_key and dedup_key not in seen:
                seen.add(dedup_key)
                results.append(model_obj)
        return results

    @classmethod
    def _build_gtm_output(
        cls,
        raw_result: dict[str, Any],
        idea_context: dict[str, str],
    ) -> GoToMarketStrategyOutput:
        """Normalize raw LLM dictionary into validated GoToMarketStrategyOutput."""
        title = idea_context["startup_name"]
        target_customers = idea_context["target_customers"] or "Target early adopters"
        default_reason = "Grounded in upstream market sizing, competitor positioning, and MVP scope."

        return GoToMarketStrategyOutput(
            executive_gtm_summary=cls._normalize_highlight(
                raw_result.get("executive_gtm_summary"),
                fallback_statement=f"Launch {title} with a focused founder-led beachhead rollout.",
                default_reasoning=default_reason,
            ),
            ideal_customer_profile=cls._normalize_icp(
                raw_result.get("ideal_customer_profile"),
                default_audience=target_customers,
            ),
            beachhead_market=cls._normalize_highlight(
                raw_result.get("beachhead_market") or raw_result.get("beachhead_segment"),
                fallback_statement=target_customers,
                default_reasoning="Selected as the highest-urgency wedge for rapid initial validation.",
            ),
            customer_segments=cls._normalize_model_list(
                raw_result.get("customer_segments"),
                GTMCustomerSegment,
                "segment",
                lambda d: {
                    "segment": str(d.get("segment") or d.get("name") or "").strip(),
                    "priority": str(d.get("priority") or "Primary").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMCustomerSegment(segment=s, priority="Primary", reasoning=default_reason),
            ),
            positioning_statement=cls._normalize_highlight(
                raw_result.get("positioning_statement"),
                fallback_statement=idea_context["value_proposition"] or idea_context["proposed_solution"] or title,
                default_reasoning="Differentiates directly against incumbent pricing and feature gaps.",
            ),
            unique_selling_proposition=cls._normalize_highlight(
                raw_result.get("unique_selling_proposition"),
                fallback_statement=idea_context["value_proposition"] or title,
                default_reasoning="Anchors messaging on differentiated MVP core capabilities.",
            ),
            pricing_strategy=cls._normalize_pricing(
                raw_result.get("pricing_strategy"),
                default_model=idea_context["business_model"],
            ),
            customer_acquisition_channels=cls._normalize_model_list(
                raw_result.get("customer_acquisition_channels") or raw_result.get("acquisition_channels"),
                GTMAcquisitionChannel,
                "channel",
                lambda d: {
                    "channel": str(d.get("channel") or d.get("name") or "").strip(),
                    "tactic": str(d.get("tactic") or d.get("strategy") or "Direct targeted outreach").strip(),
                    "expected_cac_profile": str(d.get("expected_cac_profile") or "Low").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMAcquisitionChannel(
                    channel=s,
                    tactic="Founder-led direct community and partner outreach",
                    reasoning=default_reason,
                ),
            ),
            marketing_strategy=cls._normalize_model_list(
                raw_result.get("marketing_strategy"),
                GTMStrategyPillar,
                "pillar",
                lambda d: {
                    "pillar": str(d.get("pillar") or d.get("title") or "").strip(),
                    "description": str(d.get("description") or d.get("tactic") or "").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMStrategyPillar(pillar=s, description=s, reasoning=default_reason),
            ),
            sales_strategy=cls._normalize_model_list(
                raw_result.get("sales_strategy"),
                GTMStrategyPillar,
                "pillar",
                lambda d: {
                    "pillar": str(d.get("pillar") or d.get("title") or "").strip(),
                    "description": str(d.get("description") or d.get("tactic") or "").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMStrategyPillar(pillar=s, description=s, reasoning=default_reason),
            ),
            launch_plan=cls._normalize_model_list(
                raw_result.get("launch_plan") or raw_result.get("launch_phases"),
                GTMLaunchPhase,
                "phase",
                lambda d: {
                    "phase": str(d.get("phase") or d.get("name") or "").strip(),
                    "objectives": clean_unique_strings(d.get("objectives"), max_items=5),
                    "actions": clean_unique_strings(d.get("actions"), max_items=5),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMLaunchPhase(phase=s, objectives=[s], actions=[], reasoning=default_reason),
            ),
            first_100_customers_strategy=cls._normalize_model_list(
                raw_result.get("first_100_customers_strategy"),
                GTMFirst100Step,
                "step",
                lambda d: {
                    "step": str(d.get("step") or d.get("title") or "").strip(),
                    "target_channel": str(d.get("target_channel") or d.get("channel") or "Direct Outreach").strip(),
                    "execution_tactic": str(d.get("execution_tactic") or d.get("tactic") or "").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMFirst100Step(
                    step=s,
                    target_channel="Beachhead Community",
                    execution_tactic=s,
                    reasoning=default_reason,
                ),
            ),
            growth_roadmap=cls._normalize_model_list(
                raw_result.get("growth_roadmap"),
                GTMGrowthMilestone,
                "timeframe",
                lambda d: {
                    "timeframe": str(d.get("timeframe") or d.get("phase") or "").strip(),
                    "milestone": str(d.get("milestone") or d.get("goal") or "").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMGrowthMilestone(timeframe="Post-Launch", milestone=s, reasoning=default_reason),
            ),
            key_business_kpis=cls._normalize_model_list(
                raw_result.get("key_business_kpis") or raw_result.get("key_kpis"),
                GTMKPIItem,
                "kpi",
                lambda d: {
                    "kpi": str(d.get("kpi") or d.get("metric") or d.get("name") or "").strip(),
                    "target": str(d.get("target") or "Track baseline vs cohort target").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMKPIItem(kpi=s, target="Establish pilot baseline", reasoning=default_reason),
            ),
            risks_during_launch=cls._normalize_model_list(
                raw_result.get("risks_during_launch"),
                GTMLaunchRisk,
                "risk",
                lambda d: {
                    "risk": str(d.get("risk") or d.get("description") or "").strip(),
                    "mitigation": str(d.get("mitigation") or "Execute controlled cohort pilot").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMLaunchRisk(
                    risk=s,
                    mitigation="Validate incrementally with early design-partner feedback.",
                    reasoning=default_reason,
                ),
            ),
            success_metrics=cls._normalize_model_list(
                raw_result.get("success_metrics"),
                GTMSuccessMetric,
                "metric",
                lambda d: {
                    "metric": str(d.get("metric") or d.get("name") or "").strip(),
                    "threshold": str(d.get("threshold") or d.get("target") or "Positive cohort retention").strip(),
                    "reasoning": str(d.get("reasoning") or default_reason).strip(),
                },
                lambda s: GTMSuccessMetric(
                    metric=s,
                    threshold="Validated across initial beta cohort",
                    reasoning=default_reason,
                ),
            ),
        )

    def execute(
        self,
        extracted_idea: dict[str, Any],
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: BaseModel | dict[str, Any] | None = None,
        mvp_data: BaseModel | dict[str, Any] | None = None,
    ) -> GoToMarketStrategyOutput:
        """
        Synthesize an early-stage, evidence-grounded 16-section Go-To-Market strategy.
        """
        if not isinstance(extracted_idea, dict):
            raise TypeError("extracted_idea must be a dictionary.")
        if not extracted_idea:
            raise ValueError("extracted_idea must be a non-empty dictionary.")

        title = str(
            extracted_idea.get("startup_name")
            or extracted_idea.get("title")
            or "Startup Venture"
        ).strip()
        start_time = time.perf_counter()
        logger.info("[GTMAgent] Started for '%s'", title)

        idea_context = summarize_idea_context(extracted_idea, default_title=title)
        upstream = self._build_upstream_context(
            market_data=market_data,
            competitor_data=competitor_data,
            swot_data=swot_data,
            mvp_data=mvp_data,
        )

        user_prompt = f"""Build an actionable, capital-efficient Go-To-Market (GTM) Strategy for this startup.

STARTUP INFORMATION:
{json.dumps(idea_context, separators=(",", ":"), ensure_ascii=False)}

MARKET ANALYSIS SUMMARY:
{json.dumps(upstream["market"], separators=(",", ":"), ensure_ascii=False)}

COMPETITOR ANALYSIS SUMMARY:
{json.dumps(upstream["competitors"], separators=(",", ":"), ensure_ascii=False)}

SWOT & RISK SUMMARY:
{json.dumps(upstream["swot"], separators=(",", ":"), ensure_ascii=False)}

MVP RECOMMENDATION SUMMARY:
{json.dumps(upstream["mvp"], separators=(",", ":"), ensure_ascii=False)}

REQUIREMENTS:
- Ground every recommendation in the upstream Market, Competitor, SWOT, and MVP evidence.
- Tailor pricing, channels, first 100 customers plan, and launch KPIs strictly for early-stage startup execution.
- Include explicit reasoning across all 16 output sections without generic marketing fluff or duplicates.
"""

        logger.info("[GTMAgent] Generating Go-To-Market Strategy for '%s'", title)
        result = self.llm_service.generate_structured_json_sync(
            system_prompt=GTM_STRATEGY_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=4096,
        )

        if not isinstance(result, dict):
            raise TypeError("GTM strategy returned an invalid response from LLM.")
        if not result:
            raise ValueError("GTM strategy response is empty.")

        required_signals = (
            "executive_gtm_summary",
            "ideal_customer_profile",
            "beachhead_market",
            "positioning_statement",
        )
        if not any(key in result for key in required_signals):
            raise ValueError("GTM strategy response is missing core strategic GTM fields.")

        output = self._build_gtm_output(result, idea_context)
        duration = round(time.perf_counter() - start_time, 3)
        logger.info("[GTMAgent] Completed for '%s' (duration=%.2fs)", title, duration)
        return output


# Singleton instance
gtm_agent = GoToMarketStrategyAgent()
