"""
Go-To-Market Strategy Agent
==========================
Purpose:
    Turns an extracted startup idea and optional upstream market, competitor,
    SWOT, and MVP findings into validated, actionable launch recommendations.

Integration:
    Call ``execute(extracted_idea, market_data, competitor_data, swot_data,
    mvp_data)`` after upstream analyses. Optional findings may be omitted.
    The method returns a dictionary matching ``GoToMarketStrategyOutput``.
"""

import json
import os
import sys
from collections.abc import Iterator
from typing import Any

from pydantic import ValidationError

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))

if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger
from app.prompt import GO_TO_MARKET_STRATEGY_PROMPT
from app.schemas.go_to_market_schema import GoToMarketStrategyOutput
from app.services.llm_service import LLMService, llm_service


class GoToMarketAgent:
    """Generate an evidence-aware go-to-market strategy for one startup idea."""

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _records(value: Any) -> Iterator[dict[str, Any]]:
        if isinstance(value, dict):
            yield value
            for nested in value.values():
                if isinstance(nested, (dict, list)):
                    yield from GoToMarketAgent._records(nested)
        elif isinstance(value, list):
            for item in value:
                yield from GoToMarketAgent._records(item)

    @classmethod
    def _market_citations(
        cls, market_data: dict[str, Any]
    ) -> set[tuple[str, str]]:
        """Return citations from verified findings or sourced market metrics."""
        citations: set[tuple[str, str]] = set()
        source_urls = market_data.get("source_urls", [])
        if not isinstance(source_urls, list):
            source_urls = []
        supplied_source_urls = {
            url for url in source_urls if isinstance(url, str)
        }
        for record in cls._records(market_data):
            source_url = record.get("source_url")
            quote = record.get("supporting_evidence") or record.get("evidence_quote")
            if (
                isinstance(source_url, str)
                and source_url.strip()
                and isinstance(quote, str)
                and quote.strip()
                and (
                    record.get("evidence_status") == "evidence_backed"
                    or source_url in supplied_source_urls
                )
            ):
                citations.add((source_url.strip(), quote.strip()))
        return citations

    @classmethod
    def _competitor_source_urls(cls, competitor_data: dict[str, Any]) -> set[str]:
        """Collect source URLs supplied by the upstream competitor analysis."""
        source_urls: set[str] = set()
        for record in cls._records(competitor_data):
            for key in ("source", "source_url"):
                value = record.get(key)
                if isinstance(value, str) and value.startswith(("https://", "http://")):
                    source_urls.add(value)
            values = record.get("source_urls", [])
            if isinstance(values, str):
                values = [values]
            if not isinstance(values, list):
                continue
            for value in values:
                if isinstance(value, str) and value.startswith(("https://", "http://")):
                    source_urls.add(value)
        return source_urls

    @classmethod
    def _validate_citations(
        cls,
        output: GoToMarketStrategyOutput,
        market_data: dict[str, Any],
        competitor_data: dict[str, Any],
    ) -> None:
        """Reject citations that were not supplied by the corresponding agents."""
        market_citations = cls._market_citations(market_data)
        competitor_urls = cls._competitor_source_urls(competitor_data)

        for item in output.supporting_evidence:
            if item.evidence_status == "evidence_backed":
                if (
                    item.source != "market_analysis"
                    or item.source_url is None
                    or item.supporting_quote is None
                    or (item.source_url, item.supporting_quote) not in market_citations
                ):
                    raise ValueError(
                        "Go-To-Market output cited market evidence not present "
                        "in the supplied MarketAgent findings."
                    )
            elif item.source_url is not None:
                allowed_urls = (
                    competitor_urls
                    if item.source == "competitor_analysis"
                    else {url for url, _ in market_citations}
                )
                if item.source_url not in allowed_urls:
                    raise ValueError(
                        "Go-To-Market output cited a source URL not present "
                        "in the corresponding upstream agent findings."
                    )

    @classmethod
    def _validate_missing_context(
        cls,
        output: GoToMarketStrategyOutput,
        market_data: dict[str, Any],
        competitor_data: dict[str, Any],
    ) -> None:
        """Require an explicit limitation when an upstream analysis is absent."""
        missing_sources = []
        if not cls._market_citations(market_data):
            missing_sources.append("market_analysis")
        if not any(bool(value) for value in competitor_data.values()):
            missing_sources.append("competitor_analysis")

        for source in missing_sources:
            has_limitation = any(
                item.source == source
                and item.evidence_status == "limitation"
                and item.source_url is None
                and item.supporting_quote is None
                for item in output.supporting_evidence
            )
            if not has_limitation:
                raise ValueError(
                    "Go-To-Market output must identify the missing "
                    f"{source} information in supporting_evidence."
                )

    def execute(
        self,
        extracted_idea: dict[str, Any],
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
        swot_data: dict[str, Any] | None = None,
        mvp_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Generate launch recommendations from the extracted idea and available
        upstream analyses. Missing upstream findings are disclosed in the
        prompt and output limitations rather than filled with invented facts.
        """
        if not isinstance(extracted_idea, dict):
            raise TypeError("extracted_idea must be a dictionary.")
        if not extracted_idea:
            raise ValueError("extracted_idea must be a non-empty dictionary.")

        optional_context = {
            "market_data": market_data,
            "competitor_data": competitor_data,
            "swot_data": swot_data,
            "mvp_data": mvp_data,
        }
        for name, value in optional_context.items():
            if value is not None and not isinstance(value, dict):
                raise TypeError(f"{name} must be a dictionary or None.")

        market_data = market_data or {}
        competitor_data = competitor_data or {}
        swot_data = swot_data or {}
        mvp_data = mvp_data or {}

        startup_name = (
            extracted_idea.get("startup_name")
            or extracted_idea.get("title")
            or "Startup Venture"
        )
        logger.info(
            "[GoToMarketAgent] Developing strategy for '%s'",
            startup_name,
        )

        user_prompt = f"""Develop a startup-specific go-to-market strategy using only the supplied context.

REQUIRED OUTPUT JSON SCHEMA:
{json.dumps(GoToMarketStrategyOutput.model_json_schema(), indent=2, ensure_ascii=False)}

EXTRACTED STARTUP IDEA:
{json.dumps(extracted_idea, indent=2, ensure_ascii=False)}

MARKET ANALYSIS OUTPUT (may be empty):
{json.dumps(market_data, indent=2, ensure_ascii=False)}

COMPETITOR ANALYSIS OUTPUT (may be empty):
{json.dumps(competitor_data, indent=2, ensure_ascii=False)}

OPTIONAL SWOT OUTPUT (may be empty):
{json.dumps(swot_data, indent=2, ensure_ascii=False)}

OPTIONAL MVP RECOMMENDATIONS (may be empty):
{json.dumps(mvp_data, indent=2, ensure_ascii=False)}

Return every required field in the requested JSON schema. Tailor channels,
acquisition tactics, customer segments, and first-customer actions to the
specific product and buyer in the idea. Rank channels by expected fit and
resource efficiency. Include a practical phased plan with a timeframe, concrete
actions, and observable success signals.

For pricing, recommend a model and qualitative tier/packaging structure. Do not
invent actual prices or claim willingness to pay; propose validation methods
such as paid pilots or buyer interviews. Treat competitor pricing as factual
only when explicitly present in the supplied competitor output, and label it
as an upstream-agent finding (not independently verified) in
supporting_evidence. Do not treat it as customer willingness-to-pay evidence.

Distinguish source-backed findings, upstream-agent findings, idea-context
inferences, strategic recommendations, and information gaps. For
evidence_backed supporting_evidence, copy the exact quote and URL from a
MarketAgent finding marked evidence_backed or a verified market_metrics entry
with a URL present in source_urls. For competitor_analysis findings, do not
upgrade an upstream claim into verified market evidence; cite only a URL
supplied by that agent. Never invent statistics, customer behavior, competitor
facts, market demand, pricing, or customer willingness to pay. When an upstream
analysis is absent or inconclusive, state the limitation and base
recommendations only on the supplied startup idea.
"""

        result = self.llm_service.generate_structured_json_sync(
            system_prompt=GO_TO_MARKET_STRATEGY_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
        )
        if not isinstance(result, dict):
            raise TypeError(
                "Go-To-Market strategy returned an invalid response from LLM."
            )

        try:
            validated = GoToMarketStrategyOutput.model_validate(result)
        except ValidationError as exc:
            raise ValueError(
                "Go-To-Market strategy returned an invalid structured response: "
                f"{exc}"
            ) from exc

        self._validate_citations(validated, market_data, competitor_data)
        self._validate_missing_context(validated, market_data, competitor_data)
        logger.info(
            "[GoToMarketAgent] Strategy completed successfully for '%s'.",
            startup_name,
        )
        return validated.model_dump()


# Singleton instance
go_to_market_agent = GoToMarketAgent()
