"""
General Helper Functions
========================
Purpose:
    Reusable helper functions for string sanitization, UUID formatting,
    list deduplication, and upstream context summarization across agents.
"""

import re
import uuid
from typing import Any

from pydantic import BaseModel


def sanitize_text(text: str) -> str:
    """
    Cleans raw user input or scraped web content by stripping excess whitespace
    and non-printable characters.
    """
    if not text:
        return ""
    cleaned = re.sub(r"\s+", " ", text)
    return cleaned.strip()


def generate_short_id(prefix: str = "idea") -> str:
    """
    Generates a unique human-readable short identifier.
    Example: 'idea_a1b2c3d4'
    """
    short_uuid = uuid.uuid4().hex[:8]
    return f"{prefix}_{short_uuid}"


def serialize_model(value: Any) -> Any:
    """Convert Pydantic BaseModel instances cleanly into plain dictionaries."""
    if isinstance(value, BaseModel):
        return value.model_dump()
    return value


def clean_unique_strings(
    raw_value: Any,
    max_items: int | None = None,
    fallback: list[str] | None = None,
) -> list[str]:
    """Normalize scalar/list inputs into a case-insensitively deduplicated list of strings."""
    items: list[str] = []
    if isinstance(raw_value, str) and raw_value.strip():
        items = [raw_value.strip()]
    elif isinstance(raw_value, list):
        for entry in raw_value:
            if isinstance(entry, str) and entry.strip():
                items.append(entry.strip())
            elif isinstance(entry, dict):
                text = (
                    entry.get("description")
                    or entry.get("risk")
                    or entry.get("summary")
                    or ""
                )
                if isinstance(text, str) and text.strip():
                    items.append(text.strip())

    seen: set[str] = set()
    deduped: list[str] = []
    for item in items:
        norm = item.lower()
        if norm not in seen:
            seen.add(norm)
            deduped.append(item)
        if max_items is not None and len(deduped) >= max_items:
            break

    if not deduped and fallback:
        return list(fallback)
    return deduped


def summarize_idea_context(
    extracted_idea: dict[str, Any],
    default_title: str = "Startup Venture",
) -> dict[str, str]:
    """Build normalized startup attributes from Idea Agent output."""
    title = str(
        extracted_idea.get("startup_name")
        or extracted_idea.get("title")
        or default_title
    ).strip()
    return {
        "startup_name": title or default_title,
        "industry": str(extracted_idea.get("industry") or "Technology & Services"),
        "problem_statement": str(
            extracted_idea.get("problem_statement")
            or extracted_idea.get("problem")
            or ""
        ),
        "proposed_solution": str(
            extracted_idea.get("proposed_solution")
            or extracted_idea.get("solution")
            or ""
        ),
        "target_customers": str(
            extracted_idea.get("target_customers")
            or extracted_idea.get("target_users")
            or ""
        ),
        "business_model": str(extracted_idea.get("business_model") or ""),
        "value_proposition": str(extracted_idea.get("value_proposition") or ""),
    }


def summarize_market_context(market_data: dict[str, Any] | None) -> dict[str, Any]:
    """Extract compact, high-signal market context for downstream agent prompting."""
    if not isinstance(market_data, dict) or not market_data:
        return {"status": "Market analysis data not available."}

    return {
        "industry": market_data.get("industry", ""),
        "market_size": market_data.get("market_size", ""),
        "growth_rate": market_data.get("growth_rate") or market_data.get("cagr", ""),
        "tam": market_data.get("tam", ""),
        "sam": market_data.get("sam", ""),
        "som": market_data.get("som", ""),
        "customer_segments": (market_data.get("customer_segments") or [])[:5],
        "trends": (market_data.get("trends") or [])[:5],
        "opportunities": (market_data.get("opportunities") or [])[:5],
        "challenges": (market_data.get("challenges") or [])[:5],
    }


def summarize_competitor_context(
    competitor_data: dict[str, Any] | None,
) -> dict[str, Any]:
    """Extract compact competitor context for downstream strategic synthesis."""
    if not isinstance(competitor_data, dict) or not competitor_data:
        return {"status": "Competitor analysis data not available."}

    direct_summary: list[dict[str, Any]] = []
    for comp in (competitor_data.get("direct_competitors") or [])[:5]:
        if isinstance(comp, dict):
            direct_summary.append({
                "name": comp.get("name", ""),
                "offering": comp.get("offering", ""),
                "pricing": comp.get("pricing", ""),
                "market_position": comp.get("market_position", ""),
                "strengths": (comp.get("strengths") or [])[:3],
                "weaknesses": (comp.get("weaknesses") or [])[:3],
            })
        elif isinstance(comp, str) and comp.strip():
            direct_summary.append({"name": comp.strip()})

    return {
        "direct_competitors": direct_summary,
        "market_gaps": (competitor_data.get("market_gaps") or [])[:4],
        "market_gap": competitor_data.get("market_gap", ""),
        "competitive_risks": (competitor_data.get("risks") or [])[:4],
        "unique_opportunities": (competitor_data.get("unique_opportunities") or [])[:4],
        "defensive_moats": (competitor_data.get("defensive_moats") or [])[:4],
        "comparison_summary": competitor_data.get("comparison_summary", ""),
    }


def summarize_swot_context(
    swot_data: BaseModel | dict[str, Any] | None,
) -> dict[str, Any]:
    """Extract compact SWOT quadrants, key risks, and mitigations."""
    raw = serialize_model(swot_data)
    if not isinstance(raw, dict) or not raw:
        return {"status": "SWOT analysis data not available."}

    return {
        "strengths": (raw.get("strengths") or [])[:4],
        "weaknesses": (raw.get("weaknesses") or [])[:4],
        "opportunities": (raw.get("opportunities") or [])[:4],
        "threats": (raw.get("threats") or [])[:4],
        "business_risks": (raw.get("business_risks") or [])[:3],
        "technical_risks": (raw.get("technical_risks") or [])[:3],
        "market_risks": (raw.get("market_risks") or [])[:3],
        "risk_mitigation_recommendations": (
            raw.get("risk_mitigation_recommendations") or []
        )[:4],
        "overall_strategic_summary": raw.get("overall_strategic_summary", ""),
    }
