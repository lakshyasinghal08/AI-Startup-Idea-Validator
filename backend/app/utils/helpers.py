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
                    or entry.get("step")
                    or entry.get("action")
                    or entry.get("question")
                    or entry.get("title")
                    or entry.get("name")
                    or entry.get("text")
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


def _trim_text(value: Any, limit: int = 160) -> str:
    """Convert value to a compact stripped string bounded cleanly by `limit`."""
    if value is None:
        return ""
    text = sanitize_text(str(value))
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def _trim_list(values: Any, max_items: int, item_limit: int = 140) -> list[str]:
    """Return bounded list of concise non-empty strings."""
    if not isinstance(values, list):
        return []
    cleaned: list[str] = []
    for entry in values:
        text = _trim_text(entry, limit=item_limit) if isinstance(entry, str) else ""
        if text:
            cleaned.append(text)
        if len(cleaned) >= max_items:
            break
    return cleaned


def _compact_swot_entries(entries: Any, max_items: int = 3) -> list[Any]:
    """Compact SWOT items (dicts or strings) while preserving point, severity, and reasoning."""
    if not isinstance(entries, list):
        return []
    compacted: list[Any] = []
    for item in entries[:max_items]:
        if isinstance(item, dict):
            compacted.append({
                "point": _trim_text(item.get("point") or item.get("summary") or "", 110),
                "severity": str(item.get("severity") or ""),
                "reasoning": _trim_text(item.get("reasoning") or "", 110),
            })
        elif isinstance(item, str) and item.strip():
            compacted.append(_trim_text(item, 130))
    return compacted


def _compact_risk_entries(entries: Any, max_items: int = 2) -> list[Any]:
    """Compact structured risk entries for downstream prompt efficiency."""
    if not isinstance(entries, list):
        return []
    compacted: list[Any] = []
    for item in entries[:max_items]:
        if isinstance(item, dict):
            compacted.append({
                "description": _trim_text(
                    item.get("description") or item.get("risk") or item.get("point") or "",
                    110,
                ),
                "severity": str(item.get("severity") or ""),
            })
        elif isinstance(item, str) and item.strip():
            compacted.append(_trim_text(item, 120))
    return compacted


def summarize_market_context(market_data: dict[str, Any] | None) -> dict[str, Any]:
    """Extract compact, high-signal market context for downstream agent prompting."""
    if not isinstance(market_data, dict) or not market_data:
        return {"status": "Market analysis data not available."}

    summary = {
        "industry": _trim_text(market_data.get("industry", ""), 100),
        "market_size": _trim_text(market_data.get("market_size", ""), 160),
        "growth_rate": _trim_text(market_data.get("growth_rate") or market_data.get("cagr", ""), 120),
        "tam": _trim_text(market_data.get("tam", ""), 120),
        "sam": _trim_text(market_data.get("sam", ""), 120),
        "som": _trim_text(market_data.get("som", ""), 120),
        "customer_segments": _trim_list(market_data.get("customer_segments"), 3, 120),
        "trends": _trim_list(market_data.get("trends"), 3, 130),
        "opportunities": _trim_list(market_data.get("opportunities"), 3, 130),
        "challenges": _trim_list(market_data.get("challenges"), 3, 130),
        "demand_drivers": _trim_text(market_data.get("demand_drivers", ""), 180),
    }
    if market_data.get("market_demand_score") is not None:
        summary["market_demand_score"] = market_data.get("market_demand_score")
    return summary


def summarize_competitor_context(
    competitor_data: dict[str, Any] | None,
) -> dict[str, Any]:
    """Extract compact competitor context for downstream strategic synthesis."""
    if not isinstance(competitor_data, dict) or not competitor_data:
        return {"status": "Competitor analysis data not available."}

    direct_summary: list[dict[str, Any]] = []
    for comp in (competitor_data.get("direct_competitors") or [])[:4]:
        if isinstance(comp, dict):
            direct_summary.append({
                "name": _trim_text(comp.get("name", ""), 80),
                "offering": _trim_text(comp.get("offering", ""), 120),
                "pricing": _trim_text(comp.get("pricing", ""), 90),
                "market_position": _trim_text(comp.get("market_position", ""), 100),
                "strengths": _trim_list(comp.get("strengths"), 2, 110),
                "weaknesses": _trim_list(comp.get("weaknesses"), 2, 110),
            })
        elif isinstance(comp, str) and comp.strip():
            direct_summary.append({"name": _trim_text(comp, 80)})

    return {
        "direct_competitors": direct_summary,
        "indirect_competitors": _trim_list(competitor_data.get("indirect_competitors"), 3, 120),
        "market_gaps": _trim_list(competitor_data.get("market_gaps"), 3, 120),
        "market_gap": _trim_text(competitor_data.get("market_gap", ""), 160),
        "competitive_risks": _trim_list(competitor_data.get("risks"), 3, 120),
        "unique_opportunities": _trim_list(competitor_data.get("unique_opportunities"), 3, 120),
        "defensive_moats": _trim_list(competitor_data.get("defensive_moats"), 3, 120),
        "recommendation": _trim_text(competitor_data.get("recommendation", ""), 160),
        "comparison_summary": _trim_text(competitor_data.get("comparison_summary", ""), 200),
    }


def summarize_swot_context(
    swot_data: BaseModel | dict[str, Any] | None,
) -> dict[str, Any]:
    """Extract compact SWOT quadrants, key risks, and mitigations."""
    raw = serialize_model(swot_data)
    if not isinstance(raw, dict) or not raw:
        return {"status": "SWOT analysis data not available."}

    business_risks = _compact_risk_entries(raw.get("business_risks"), 2)
    technical_risks = _compact_risk_entries(raw.get("technical_risks"), 2)
    market_risks = _compact_risk_entries(raw.get("market_risks"), 2)
    regulatory_risks = _compact_risk_entries(raw.get("regulatory_risks"), 2)
    if not (business_risks or technical_risks or market_risks or regulatory_risks) and raw.get("risks"):
        business_risks = _compact_risk_entries(raw.get("risks"), 4)

    summary: dict[str, Any] = {
        "strengths": _compact_swot_entries(raw.get("strengths"), 3),
        "weaknesses": _compact_swot_entries(raw.get("weaknesses"), 3),
        "opportunities": _compact_swot_entries(raw.get("opportunities"), 3),
        "threats": _compact_swot_entries(raw.get("threats"), 3),
        "business_risks": business_risks,
        "technical_risks": technical_risks,
        "market_risks": market_risks,
        "regulatory_risks": regulatory_risks,
        "risk_mitigation_recommendations": _trim_list(
            raw.get("risk_mitigation_recommendations"), 3, 130
        ),
        "overall_strategic_summary": _trim_text(raw.get("overall_strategic_summary", ""), 200),
    }
    if raw.get("risk_severity"):
        summary["risk_severity"] = raw.get("risk_severity")
    return summary
