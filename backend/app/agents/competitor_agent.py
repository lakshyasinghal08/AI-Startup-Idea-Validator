"""
Competitor Intelligence Agent
=============================
Purpose:
    Identifies direct and indirect competitors, compares their strengths
    and weaknesses, and discovers market gaps using Tavily evidence
    and LLM analysis.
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
from app.prompt import COMPETITOR_ANALYSIS_PROMPT
from app.services.llm_service import LLMService, llm_service


class CompetitorAgent:
    """Agent for evidence-based competitor discovery, benchmarking, and moat identification."""

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    def execute(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]] | dict[str, Any] | None = None,
        market_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Analyze competitors using startup information, Tavily evidence,
        and optional upstream MarketAgent findings.
        """
        # Validate startup idea
        if not isinstance(extracted_idea, dict):
            raise TypeError("extracted_idea must be a dictionary.")

        startup_name = extracted_idea.get("startup_name", "Startup")
        industry = extracted_idea.get("industry", "Technology")

        logger.info(
            f"[CompetitorAgent] Analyzing competitors for "
            f"'{startup_name}' in '{industry}'"
        )

        # Normalize dictionary-wrapped search results
        if isinstance(search_snippets, dict):
            for key in ("results", "search_results", "data"):
                if isinstance(search_snippets.get(key), list):
                    search_snippets = search_snippets[key]
                    break
            else:
                # Allow a single search-result dictionary
                if all(
                    key in search_snippets
                    for key in ("title", "url", "content")
                ):
                    search_snippets = [search_snippets]
                else:
                    search_snippets = []

        if search_snippets is None:
            search_snippets = []

        if not isinstance(search_snippets, list):
            raise TypeError(
                "search_snippets must be a list or dictionary."
            )

        # Prepare relevant search evidence
        evidence = []

        for snippet in search_snippets:
            if not isinstance(snippet, dict):
                continue

            title = snippet.get("title", "")
            url = snippet.get("url", "")
            content = snippet.get("content", "")

            if not isinstance(content, str):
                continue

            if title and url and content:
                evidence.append({
                    "title": str(title),
                    "url": str(url),
                    "content": str(content)[:1000],
                    "score": snippet.get("score", 0.0),
                })

        # Keep top 8 most relevant evidence items to preserve token budget while maximizing coverage
        if evidence:
            evidence = sorted(evidence, key=lambda x: x.get("score", 0.0), reverse=True)[:8]

        if not evidence:
            logger.warning(
                "[CompetitorAgent] No search evidence available."
            )

        system_prompt = COMPETITOR_ANALYSIS_PROMPT

        market_context_block = ""
        if isinstance(market_data, dict) and market_data:
            market_summary = {
                "industry": market_data.get("industry", industry),
                "market_size": market_data.get("market_size", ""),
                "growth_rate": market_data.get("growth_rate") or market_data.get("cagr", ""),
                "trends": market_data.get("trends", [])[:5],
                "opportunities": market_data.get("opportunities", [])[:5],
            }
            market_context_block = (
                "\nMARKET ANALYSIS CONTEXT:\n"
                f"{json.dumps(market_summary, indent=2, ensure_ascii=False)}\n"
            )

        user_prompt = f"""Analyze the competitive landscape for this startup using the provided search evidence.

STARTUP INFORMATION:
{json.dumps(extracted_idea, indent=2, ensure_ascii=False)}
{market_context_block}
TAVILY SEARCH EVIDENCE:
{json.dumps(evidence, indent=2, ensure_ascii=False)}

INSTRUCTIONS:
1. Examine all search evidence to identify REAL existing companies and products.
2. Cross-reference competitors, filter out noise or irrelevant articles, and extract:
   - Real company/product name
   - Specific offering and target market
   - Verified strengths and weaknesses from evidence
   - Pricing if mentioned (or 'Not available in sources')
   - Source URL or domain
3. Uncover market gaps and formulate strategic recommendations.
4. NEVER invent or fabricate fictional companies. Only use companies verified in the search evidence.
"""

        result = self.llm_service.generate_structured_json_sync(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
        )

        if not isinstance(result, dict):
            raise TypeError("Competitor analysis returned an invalid response from LLM.")

        # Standardize competitor output structure
        direct_competitors = result.get("direct_competitors") or []
        if not isinstance(direct_competitors, list):
            direct_competitors = []

        indirect_competitors = result.get("indirect_competitors") or []
        if not isinstance(indirect_competitors, list):
            indirect_competitors = []

        competitors_list = result.get("competitors") or []
        if not isinstance(competitors_list, list):
            competitors_list = []

        # If competitors list is populated but direct_competitors is empty, populate direct_competitors
        if not direct_competitors and competitors_list:
            direct_competitors = competitors_list

        strengths = result.get("strengths") or []
        if isinstance(strengths, str):
            strengths = [strengths]

        weaknesses = result.get("weaknesses") or []
        if isinstance(weaknesses, str):
            weaknesses = [weaknesses]

        market_gaps = result.get("market_gaps") or []
        if isinstance(market_gaps, str):
            market_gaps = [market_gaps]
        elif not market_gaps and result.get("market_gap"):
            market_gaps = [str(result["market_gap"])]

        market_gap = result.get("market_gap") or (market_gaps[0] if market_gaps else "")
        recommendation = result.get("recommendation") or ""

        risks = result.get("risks") or result.get("competitive_risks") or []
        if isinstance(risks, str):
            risks = [risks]

        unique_opportunities = (
            result.get("unique_opportunities")
            or result.get("differentiation_opportunities")
            or []
        )
        if isinstance(unique_opportunities, str):
            unique_opportunities = [unique_opportunities]

        comparison_summary = (
            result.get("comparison_summary")
            or f"Competitive benchmarking completed for {startup_name} in {industry}."
        )

        defensive_moats = result.get("defensive_moats") or []
        if isinstance(defensive_moats, str):
            defensive_moats = [defensive_moats]

        standardized_output = {
            "direct_competitors": direct_competitors,
            "indirect_competitors": indirect_competitors,
            "competitors": competitors_list or direct_competitors,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "market_gaps": market_gaps,
            "market_gap": market_gap,
            "recommendation": recommendation,
            "risks": risks,
            "unique_opportunities": unique_opportunities,
            "comparison_summary": comparison_summary,
            "competitive_risks": risks,
            "differentiation_opportunities": unique_opportunities,
            "defensive_moats": defensive_moats,
        }

        logger.info(f"[CompetitorAgent] Analysis completed successfully for '{startup_name}'.")
        return standardized_output


# Singleton instance
competitor_agent = CompetitorAgent()


if __name__ == "__main__":
    sample_idea = {
        "startup_name": "PrepAI",
        "industry": "EdTech",
        "problem_statement": "Students struggle with interview preparation.",
        "proposed_solution": "AI-powered interview preparation platform.",
        "target_customers": "College students and graduates",
    }
    agent = CompetitorAgent()
    print("CompetitorAgent test run:")
    print(agent.execute(sample_idea, []))
