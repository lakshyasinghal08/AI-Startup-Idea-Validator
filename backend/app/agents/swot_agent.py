"""
SWOT & Risk Analysis Agent
==========================
Purpose:
    Synthesizes findings from Idea, Market, and Competitor agents via LLM
    reasoning to produce an evidence-grounded 4-quadrant SWOT matrix,
    categorized risk breakdown, severity ratings, and actionable mitigations.
"""

import json
from typing import Any

from app.core.logging import logger
from app.prompt import SWOT_RISK_ANALYSIS_PROMPT
from app.services.llm_service import LLMService, llm_service
from app.utils.helpers import (
    clean_unique_strings,
    summarize_competitor_context,
    summarize_idea_context,
    summarize_market_context,
)
from app.utils.validation import deduplicate_across_buckets


class SWOTAgent:
    """
    Agent responsible for synthesizing evidence-backed SWOT analysis,
    categorized venture risks, and actionable mitigation strategies.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    def execute(
        self,
        extracted_idea: dict[str, Any],
        market_data: dict[str, Any] | None = None,
        competitor_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Synthesize an evidence-grounded SWOT matrix and categorized risk profile.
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
        logger.info("[SWOTAgent] Generating SWOT Analysis for '%s'", title)

        idea_context = summarize_idea_context(extracted_idea, default_title=title)
        market_context = summarize_market_context(market_data)
        competitor_context = summarize_competitor_context(competitor_data)

        user_prompt = f"""Perform an evidence-grounded SWOT and Risk Analysis for this venture.

STARTUP INFORMATION:
{json.dumps(idea_context, separators=(",", ":"), ensure_ascii=False)}

MARKET ANALYSIS SUMMARY:
{json.dumps(market_context, separators=(",", ":"), ensure_ascii=False)}

COMPETITOR ANALYSIS SUMMARY:
{json.dumps(competitor_context, separators=(",", ":"), ensure_ascii=False)}

REQUIREMENTS:
- Justify every strength and weakness against the startup idea, market findings, and competitors.
- Infer internal weaknesses from competitive disadvantages rather than repeating company descriptions.
- Provide distinct business, technical, market, and applicable regulatory risks without repeating bullets.
- Supply concrete, actionable risk mitigation recommendations and an overall strategic summary.
"""

        result = self.llm_service.generate_structured_json_sync(
            system_prompt=SWOT_RISK_ANALYSIS_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=2000,
        )

        if not isinstance(result, dict):
            raise TypeError("SWOT analysis returned an invalid response from LLM.")
        if not result:
            raise ValueError("SWOT analysis response is empty.")

        if not any(k in result for k in ("strengths", "weaknesses", "opportunities", "threats")):
            raise ValueError("SWOT analysis response is missing required SWOT quadrant fields.")

        strengths = clean_unique_strings(result.get("strengths"))
        weaknesses = clean_unique_strings(result.get("weaknesses"))
        opportunities = clean_unique_strings(result.get("opportunities"))
        threats = clean_unique_strings(result.get("threats"))

        occupied_quadrants: set[str] = set()
        strengths = deduplicate_across_buckets(strengths, occupied_quadrants)
        weaknesses = deduplicate_across_buckets(weaknesses, occupied_quadrants)
        opportunities = deduplicate_across_buckets(opportunities, occupied_quadrants)
        threats = deduplicate_across_buckets(threats, occupied_quadrants)

        occupied_risks = set(occupied_quadrants)
        business_risks = deduplicate_across_buckets(
            clean_unique_strings(result.get("business_risks")), occupied_risks
        )
        technical_risks = deduplicate_across_buckets(
            clean_unique_strings(result.get("technical_risks")), occupied_risks
        )
        market_risks = deduplicate_across_buckets(
            clean_unique_strings(result.get("market_risks")), occupied_risks
        )
        regulatory_risks = deduplicate_across_buckets(
            clean_unique_strings(result.get("regulatory_risks")), occupied_risks
        )

        risk_severity = result.get("risk_severity") or "Moderate"
        if not isinstance(risk_severity, (str, dict)):
            risk_severity = "Moderate"

        mitigations = clean_unique_strings(
            result.get("risk_mitigation_recommendations") or result.get("mitigation_strategies")
        )
        strategic_summary = str(result.get("overall_strategic_summary") or "").strip()

        standardized_output: dict[str, Any] = {
            "strengths": strengths,
            "weaknesses": weaknesses,
            "opportunities": opportunities,
            "threats": threats,
            "business_risks": business_risks,
            "technical_risks": technical_risks,
            "market_risks": market_risks,
            "regulatory_risks": regulatory_risks,
            "risk_severity": risk_severity,
            "risk_mitigation_recommendations": mitigations,
            "overall_strategic_summary": strategic_summary,
        }

        logger.info("[SWOTAgent] SWOT Generated Successfully for '%s'", title)
        return standardized_output


# Singleton instance
swot_agent = SWOTAgent()
