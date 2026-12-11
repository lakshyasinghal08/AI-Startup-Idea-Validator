"""
SWOT & Risk Analysis Agent
==========================
Purpose:
    Synthesizes findings from Idea, Market, and Competitor agents via LLM
    reasoning to produce an evidence-grounded 4-quadrant SWOT matrix,
    categorized risk breakdown, severity ratings, and actionable mitigations.
"""

import json
import os
import sys
from typing import Any

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger
from app.prompt import SWOT_RISK_ANALYSIS_PROMPT
from app.services.llm_service import LLMService, llm_service


class SWOTAgent:
    """
    Agent responsible for synthesizing evidence-backed SWOT analysis,
    categorized venture risks, and actionable mitigation strategies.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _clean_unique_list(value: Any, fallback: list[str] | None = None) -> list[str]:
        """Normalize scalar/list input into a deduplicated list of non-empty strings."""
        items: list[str] = []
        if isinstance(value, str) and value.strip():
            items = [value.strip()]
        elif isinstance(value, list):
            for entry in value:
                if isinstance(entry, str) and entry.strip():
                    items.append(entry.strip())
                elif isinstance(entry, dict):
                    text = entry.get("description") or entry.get("risk") or entry.get("summary") or ""
                    if isinstance(text, str) and text.strip():
                        items.append(text.strip())

        seen: set[str] = set()
        deduped: list[str] = []
        for item in items:
            norm = item.lower()
            if norm not in seen:
                seen.add(norm)
                deduped.append(item)

        if not deduped and fallback:
            return list(fallback)
        return deduped

    @staticmethod
    def _summarize_market_context(market_data: dict[str, Any] | None) -> dict[str, Any]:
        """Extract compact, high-signal market context for prompt token efficiency."""
        if not isinstance(market_data, dict) or not market_data:
            return {"status": "Market analysis data not available."}

        return {
            "industry": market_data.get("industry", ""),
            "market_size": market_data.get("market_size", ""),
            "growth_rate": market_data.get("growth_rate") or market_data.get("cagr", ""),
            "tam": market_data.get("tam", ""),
            "sam": market_data.get("sam", ""),
            "som": market_data.get("som", ""),
            "customer_segments": market_data.get("customer_segments", [])[:5],
            "trends": market_data.get("trends", [])[:5],
            "opportunities": market_data.get("opportunities", [])[:5],
            "challenges": market_data.get("challenges", [])[:5],
        }

    @staticmethod
    def _summarize_competitor_context(competitor_data: dict[str, Any] | None) -> dict[str, Any]:
        """Extract compact competitor context for strategic SWOT & risk inference."""
        if not isinstance(competitor_data, dict) or not competitor_data:
            return {"status": "Competitor analysis data not available."}

        direct_summary = []
        for comp in (competitor_data.get("direct_competitors") or [])[:5]:
            if isinstance(comp, dict):
                direct_summary.append({
                    "name": comp.get("name", ""),
                    "offering": comp.get("offering", ""),
                    "pricing": comp.get("pricing", ""),
                    "market_position": comp.get("market_position", ""),
                    "strengths": comp.get("strengths", [])[:3],
                    "weaknesses": comp.get("weaknesses", [])[:3],
                })
            elif isinstance(comp, str):
                direct_summary.append({"name": comp})

        return {
            "direct_competitors": direct_summary,
            "market_gaps": competitor_data.get("market_gaps", [])[:4],
            "market_gap": competitor_data.get("market_gap", ""),
            "competitive_risks": competitor_data.get("risks", [])[:4],
            "defensive_moats": competitor_data.get("defensive_moats", [])[:4],
            "comparison_summary": competitor_data.get("comparison_summary", ""),
        }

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

        idea_context = {
            "startup_name": title,
            "industry": extracted_idea.get("industry", "Technology & Services"),
            "problem_statement": extracted_idea.get("problem_statement") or extracted_idea.get("problem", ""),
            "proposed_solution": extracted_idea.get("proposed_solution") or extracted_idea.get("solution", ""),
            "target_customers": extracted_idea.get("target_customers") or extracted_idea.get("target_users", ""),
            "business_model": extracted_idea.get("business_model", ""),
            "value_proposition": extracted_idea.get("value_proposition", ""),
        }
        market_context = self._summarize_market_context(market_data)
        competitor_context = self._summarize_competitor_context(competitor_data)

        user_prompt = f"""Perform an evidence-grounded SWOT and Risk Analysis for this venture.

STARTUP INFORMATION:
{json.dumps(idea_context, indent=2, ensure_ascii=False)}

MARKET ANALYSIS SUMMARY:
{json.dumps(market_context, indent=2, ensure_ascii=False)}

COMPETITOR ANALYSIS SUMMARY:
{json.dumps(competitor_context, indent=2, ensure_ascii=False)}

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
        )

        if not isinstance(result, dict):
            raise TypeError("SWOT analysis returned an invalid response from LLM.")
        if not result:
            raise ValueError("SWOT analysis response is empty.")

        if not any(k in result for k in ("strengths", "weaknesses", "opportunities", "threats")):
            raise ValueError("SWOT analysis response is missing required SWOT quadrant fields.")

        strengths = self._clean_unique_list(result.get("strengths"))
        weaknesses = self._clean_unique_list(result.get("weaknesses"))
        opportunities = self._clean_unique_list(result.get("opportunities"))
        threats = self._clean_unique_list(result.get("threats"))

        business_risks = self._clean_unique_list(result.get("business_risks"))
        technical_risks = self._clean_unique_list(result.get("technical_risks"))
        market_risks = self._clean_unique_list(result.get("market_risks"))
        regulatory_risks = self._clean_unique_list(result.get("regulatory_risks"))

        risk_severity = result.get("risk_severity") or "Moderate"
        if not isinstance(risk_severity, (str, dict)):
            risk_severity = "Moderate"

        mitigations = self._clean_unique_list(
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


if __name__ == "__main__":
    agent = SWOTAgent()
    print("SWOTAgent initialized cleanly:", agent.__class__.__name__)
