"""
Market Opportunity & Customer Segmentation Agent
================================================
Purpose:
    Evaluates market dynamics, addressable market sizing (TAM/SAM/SOM),
    compound annual growth rates (CAGR), industry trends, customer segmentation,
    and demand indicators using verified Tavily search evidence and LLM reasoning.
"""

import json
import re
from typing import Any

from app.core.logging import logger
from app.prompt import MARKET_ANALYSIS_PROMPT
from app.services.llm_service import LLMService, llm_service
from app.utils.helpers import clean_unique_strings
from app.utils.validation import (
    select_diverse_evidence,
    strip_generic_ai_phrases,
    transform_tavily_evidence,
)


class MarketAgent:
    """
    Agent evaluating market opportunities, customer personas, and sizing metrics
    grounded in Tavily search findings.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _parse_demand_score(raw_score: Any, default: float = 82.0) -> float:
        """Safely coerce LLM market_demand_score into a clamped 0-100 float."""
        if isinstance(raw_score, (int, float)) and not isinstance(raw_score, bool):
            return max(0.0, min(100.0, round(float(raw_score), 1)))
        if isinstance(raw_score, str):
            match = re.search(r"-?\d+(?:\.\d+)?", raw_score)
            if match:
                try:
                    return max(0.0, min(100.0, round(float(match.group(0)), 1)))
                except ValueError:
                    pass
        return default

    @staticmethod
    def _normalize_list(raw_value: Any, fallback: list[str] | None = None) -> list[str]:
        """Coerce scalars, strings, or indicator dicts into deduplicated clean strings."""
        if isinstance(raw_value, list):
            normalized_items: list[str] = []
            for item in raw_value:
                if isinstance(item, str) and item.strip():
                    normalized_items.append(item.strip())
                elif isinstance(item, dict):
                    text = (
                        item.get("description")
                        or item.get("indicator")
                        or item.get("trend")
                        or item.get("name")
                        or item.get("summary")
                        or ""
                    )
                    if isinstance(text, str) and text.strip():
                        normalized_items.append(text.strip())
            return clean_unique_strings(normalized_items, fallback=fallback)
        return clean_unique_strings(raw_value, fallback=fallback)

    def execute(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]] | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Synthesizes market sizing, trends, and customer segmentation using
        industry context, Tavily search findings, and LLM reasoning.
        """
        if not isinstance(extracted_idea, dict):
            raise TypeError("extracted_idea must be a dictionary.")
        if not extracted_idea:
            raise ValueError("extracted_idea must be a non-empty dictionary.")

        startup_name = (
            extracted_idea.get("startup_name")
            or extracted_idea.get("title")
            or "Startup Venture"
        )
        industry = (
            extracted_idea.get("industry")
            or extracted_idea.get("target_market")
            or "Technology & Services"
        )
        problem = (
            extracted_idea.get("problem")
            or extracted_idea.get("problem_statement")
            or ""
        )
        solution = (
            extracted_idea.get("solution")
            or extracted_idea.get("proposed_solution")
            or ""
        )
        target_users = (
            extracted_idea.get("target_users")
            or extracted_idea.get("target_customers")
            or extracted_idea.get("target_audience")
            or "Target customers"
        )

        logger.info(
            f"[MarketAgent] Analyzing market sizing, trends, and segments for "
            f"'{startup_name}' in '{industry}'"
        )

        # Unpack snippets if wrapped in a dict
        raw_snippets: list[Any] = []
        if isinstance(search_snippets, dict):
            raw_snippets = search_snippets.get("search_results", [])
        elif isinstance(search_snippets, list):
            raw_snippets = search_snippets

        # Prepare diverse multi-domain search evidence while preserving token budget
        evidence, source_urls = select_diverse_evidence(
            raw_snippets,
            max_items=8,
            max_per_domain=2,
            content_limit=750,
        )

        if not evidence:
            logger.warning("[MarketAgent] No search evidence available for market analysis.")

        system_prompt = MARKET_ANALYSIS_PROMPT

        interpreted_signals = transform_tavily_evidence(
            raw_snippets,
            industry=industry,
            problem_hint=problem or solution,
            max_items=5,
        )

        startup_context = {
            "startup_name": startup_name,
            "industry": industry,
            "problem": problem,
            "solution": solution,
            "target_audience": target_users,
        }
        if extracted_idea.get("original_idea"):
            startup_context["original_idea"] = str(extracted_idea["original_idea"])

        user_prompt = f"""Analyze the market opportunity and customer segmentation using consulting synthesis.

STARTUP INFORMATION:
{json.dumps(startup_context, separators=(",", ":"), ensure_ascii=False)}

INTERPRETED MARKET SIGNALS (Finding -> Interpretation -> Business Meaning -> Recommendation -> Evidence -> Confidence):
{json.dumps(interpreted_signals, separators=(",", ":"), ensure_ascii=False)}

TAVILY EVIDENCE REFERENCES:
{json.dumps(evidence, separators=(",", ":"), ensure_ascii=False)}

INSTRUCTIONS:
- Explain WHY demand exists, WHY timing matters, and WHY customers will buy — never copy raw search sentences verbatim.
- Cite only verified sizing/CAGR from evidence; if unavailable, state "Quantitative sizing data not available in sources" honestly.
"""

        result = self.llm_service.generate_structured_json_sync(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=2600,
        )

        if not isinstance(result, dict):
            raise TypeError("Market analysis returned an invalid response from LLM.")
        if not result:
            raise ValueError("Market analysis response is empty.")

        # Validate that core market fields exist in the LLM response
        if not any(k in result for k in ("market_size", "tam", "trends", "market_trends")):
            raise ValueError(
                "Market analysis response is missing required market sizing or trend fields."
            )

        # Standardize output keys
        m_industry = result.get("industry") or industry
        market_size = result.get("market_size") or "Market scale not specified in sources"
        growth_rate = (
            result.get("growth_rate")
            or result.get("cagr")
            or "Growth rate not available in sources"
        )
        customer_segments = self._normalize_list(
            result.get("customer_segments") or result.get("target_segments"),
            fallback=[str(target_users)],
        )
        trends = self._normalize_list(result.get("trends") or result.get("market_trends"))
        opportunities = self._normalize_list(result.get("opportunities"))
        challenges = self._normalize_list(result.get("challenges") or result.get("market_risks"))

        target_audience = result.get("target_audience") or target_users
        demand_indicators = self._normalize_list(result.get("demand_indicators"))

        tam = result.get("tam") or (
            market_size.get("tam") if isinstance(market_size, dict) else market_size
        )
        sam = result.get("sam") or (
            market_size.get("sam")
            if isinstance(market_size, dict)
            else "Serviceable available segment not specified"
        )
        som = result.get("som") or (
            market_size.get("som")
            if isinstance(market_size, dict)
            else "Serviceable obtainable beachhead not specified"
        )
        cagr = result.get("cagr") or (
            market_size.get("cagr") if isinstance(market_size, dict) else growth_rate
        )

        demand_drivers_text = (
            "; ".join(demand_indicators)
            if demand_indicators
            else f"Demand in {m_industry} driven by emerging market needs and transition to automated solutions."
        )

        entry_barriers = self._normalize_list(result.get("entry_barriers"))
        competition_level = str(result.get("competition_level") or "Moderate").strip()
        market_maturity = str(result.get("market_maturity") or "Growing").strip()

        standardized_output = {
            "industry": m_industry,
            "market_size": strip_generic_ai_phrases(market_size),
            "growth_rate": strip_generic_ai_phrases(growth_rate),
            "competition_level": competition_level,
            "market_maturity": market_maturity,
            "customer_segments": customer_segments,
            "target_segments": self._normalize_list(
                result.get("target_segments"), fallback=customer_segments
            ),
            "target_audience": target_audience,
            "trends": [strip_generic_ai_phrases(t) for t in trends if strip_generic_ai_phrases(t)],
            "opportunities": [strip_generic_ai_phrases(o) for o in opportunities if strip_generic_ai_phrases(o)],
            "challenges": [strip_generic_ai_phrases(c) for c in challenges if strip_generic_ai_phrases(c)],
            "entry_barriers": entry_barriers,
            "demand_indicators": demand_indicators,
            "interpreted_signals": interpreted_signals,
            "source_urls": result.get("source_urls") or source_urls,
            # Backwards compatibility for Milestone 1:
            "tam": tam,
            "sam": sam,
            "som": som,
            "cagr": cagr,
            "demand_drivers": strip_generic_ai_phrases(demand_drivers_text),
            "market_demand_score": self._parse_demand_score(result.get("market_demand_score"), 82.0),
        }

        logger.info(f"[MarketAgent] Analysis completed successfully for '{startup_name}'.")
        return standardized_output


# Singleton instance
market_agent = MarketAgent()


if __name__ == "__main__":
    agent = MarketAgent()
    sample_idea = {
        "startup_name": "PrepAI",
        "industry": "EdTech",
        "problem": "Students lack automated feedback on mock interviews.",
        "solution": "AI-powered real-time mock interview simulator.",
        "target_users": "College students and engineering graduates",
    }
    print("MarketAgent test run:")
    print(agent.execute(sample_idea, []))
