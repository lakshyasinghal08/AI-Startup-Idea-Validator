"""
Market Opportunity & Customer Segmentation Agent
================================================
Purpose:
    Evaluates market sizing, industry growth, customer segments, trends, demand,
    opportunities, and challenges using supplied Tavily evidence.
"""

import json
import math
import os
import re
import sys
from typing import Any
from urllib.parse import urlsplit, urlunsplit

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))

if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger
from app.prompt import MARKET_ANALYSIS_PROMPT
from app.services.llm_service import LLMService, llm_service

UNAVAILABLE_SIZING = "Quantitative sizing data not available in sources"
UNAVAILABLE_GROWTH = "Growth rate not available in sources"
UNAVAILABLE_CAGR = "CAGR not available in sources"
UNAVAILABLE_EVIDENCE = "Not available in supplied market evidence"
_NUMBER_PATTERN = re.compile(r"(?<![\d.])\d+(?:[.,]\d+)*(?![\d.])")


class MarketAgent:
    """
    Agent evaluating market opportunity and segments from idea context and
    verified Tavily snippets.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _normalize_url(value: Any) -> str | None:
        if not isinstance(value, str) or not value.strip() or any(
            character.isspace() for character in value
        ):
            return None

        try:
            parsed = urlsplit(value.strip())
            hostname = parsed.hostname
            port = parsed.port
        except ValueError:
            return None

        if (
            parsed.scheme.lower() not in {"http", "https"}
            or not hostname
            or parsed.username
            or parsed.password
            or hostname.lower() == "localhost"
            or hostname.lower().endswith((".example", ".invalid", ".test"))
        ):
            return None

        netloc = hostname.lower()
        if port is not None:
            netloc = f"{netloc}:{port}"
        normalized = urlunsplit(
            (
                parsed.scheme.lower(),
                netloc,
                parsed.path.rstrip("/") or "/",
                parsed.query,
                "",
            )
        )
        return normalized

    @classmethod
    def _prepare_evidence(
        cls,
        search_snippets: list[dict[str, Any]] | dict[str, Any] | None,
    ) -> list[dict[str, Any]]:
        raw_snippets: Any = search_snippets
        if isinstance(search_snippets, dict):
            raw_snippets = search_snippets.get(
                "search_results", search_snippets.get("results", [])
            )
        if not isinstance(raw_snippets, list):
            return []

        unique_evidence: dict[str, dict[str, Any]] = {}
        for snippet in raw_snippets:
            if not isinstance(snippet, dict):
                continue

            title = snippet.get("title")
            url = snippet.get("url")
            content = snippet.get("content")
            normalized_url = cls._normalize_url(url)
            if (
                not isinstance(title, str)
                or not title.strip()
                or not isinstance(url, str)
                or not normalized_url
                or not isinstance(content, str)
                or len(content.strip()) < 30
            ):
                continue

            raw_score = snippet.get("score")
            try:
                score = (
                    float(raw_score)
                    if isinstance(raw_score, (int, float))
                    and not isinstance(raw_score, bool)
                    else 0.0
                )
            except (OverflowError, ValueError):
                score = 0.0
            if not math.isfinite(score):
                score = 0.0
            if isinstance(raw_score, (int, float)) and score < 0.1:
                continue

            item = {
                "title": title.strip(),
                "url": url.strip(),
                "content": content.strip()[:2000],
                "score": min(max(score, 0.0), 1.0),
            }
            existing = unique_evidence.get(normalized_url)
            if existing is None or item["score"] > existing["score"]:
                unique_evidence[normalized_url] = item

        evidence = sorted(
            unique_evidence.values(),
            key=lambda item: item["score"],
            reverse=True,
        )
        return evidence[:6]

    @staticmethod
    def _records(value: Any) -> list[dict[str, Any]]:
        if isinstance(value, dict):
            return [value]
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        return []

    @staticmethod
    def _text(value: Any) -> str:
        return value.strip() if isinstance(value, str) else ""

    @classmethod
    def _text_items(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            values = [value]
        elif isinstance(value, list):
            values = value
        else:
            return []
        return [
            item.strip()
            for item in values
            if isinstance(item, str) and item.strip()
        ]

    @staticmethod
    def _numbers_are_supported(claim: str, support: str) -> bool:
        claim_numbers = _NUMBER_PATTERN.findall(claim)
        support_numbers = _NUMBER_PATTERN.findall(support)
        return all(number in support_numbers for number in claim_numbers)

    @classmethod
    def _verified_quote(
        cls,
        source_url: Any,
        quote: Any,
        evidence_by_url: dict[str, dict[str, Any]],
    ) -> tuple[str, str] | None:
        if not isinstance(source_url, str) or not isinstance(quote, str):
            return None
        evidence = evidence_by_url.get(source_url)
        quote = quote.strip()
        if not evidence or not quote:
            return None
        source_text = f"{evidence['title']}\n{evidence['content']}"
        if quote not in source_text:
            return None
        return source_url, quote

    @classmethod
    def _verified_metric(
        cls,
        value: Any,
        evidence_by_url: dict[str, dict[str, Any]],
    ) -> dict[str, Any] | None:
        if not isinstance(value, dict):
            return None
        metric_value = cls._text(value.get("value"))
        verified_quote = cls._verified_quote(
            value.get("source_url"),
            value.get("evidence_quote"),
            evidence_by_url,
        )
        if (
            not metric_value
            or not verified_quote
            or metric_value not in verified_quote[1]
            or not _NUMBER_PATTERN.search(metric_value)
        ):
            return None

        source_url, quote = verified_quote
        metric: dict[str, Any] = {
            "value": metric_value,
            "source_url": source_url,
            "supporting_evidence": quote,
        }
        for field in ("geography", "currency", "time_period", "assumptions"):
            field_value = cls._text(value.get(field))
            metric[field] = (
                field_value
                if field_value and field_value.casefold() in quote.casefold()
                else None
            )
        return metric

    @classmethod
    def _verified_findings(
        cls,
        values: Any,
        evidence_by_url: dict[str, dict[str, Any]],
        *,
        name_fields: tuple[str, ...],
        output_name_key: str,
        explanation_fields: tuple[str, ...],
        idea_context: str,
        include_relevance: bool = False,
        include_category: bool = False,
    ) -> list[dict[str, Any]]:
        findings: list[dict[str, Any]] = []
        for value in cls._records(values):
            name = next(
                (cls._text(value.get(field)) for field in name_fields if cls._text(value.get(field))),
                "",
            )
            explanation = next(
                (
                    cls._text(value.get(field))
                    for field in explanation_fields
                    if cls._text(value.get(field))
                ),
                "",
            )
            if not name or not explanation:
                continue

            verified_quote = cls._verified_quote(
                value.get("source_url"),
                value.get("supporting_evidence", value.get("evidence_quote")),
                evidence_by_url,
            )
            if verified_quote:
                source_url, quote = verified_quote
                supporting_text = f"{quote} {idea_context}"
                if not all(
                    cls._numbers_are_supported(claim, supporting_text)
                    for claim in (name, explanation)
                ):
                    continue
                finding = {
                    output_name_key: name,
                    "explanation": explanation,
                    "supporting_evidence": quote,
                    "source_url": source_url,
                    "evidence_status": "evidence_backed",
                }
            else:
                basis = cls._text(value.get("inference_basis"))
                if (
                    value.get("classification") != "analytical_inference"
                    or not basis
                    or basis not in idea_context
                    or not cls._numbers_are_supported(f"{name} {explanation}", basis)
                ):
                    continue
                finding = {
                    output_name_key: name,
                    "explanation": explanation,
                    "supporting_evidence": None,
                    "source_url": None,
                    "inference_basis": basis,
                    "evidence_status": "analytical_inference",
                }

            if include_relevance:
                relevance = cls._text(value.get("relevance"))
                support = finding.get("supporting_evidence") or finding.get("inference_basis", "")
                if relevance and cls._numbers_are_supported(relevance, f"{support} {idea_context}"):
                    finding["relevance"] = relevance
                else:
                    finding["relevance"] = UNAVAILABLE_EVIDENCE
            if include_category:
                category = cls._text(value.get("category"))
                finding["category"] = (
                    category
                    if category
                    in {
                        "customer_demand",
                        "emerging_need",
                        "demand_driver",
                        "adoption_signal",
                    }
                    else "unspecified"
                )
            findings.append(finding)
        return findings

    @classmethod
    def _customer_segments(
        cls,
        values: Any,
        evidence_by_url: dict[str, dict[str, Any]],
        target_users: str,
        problem: str,
        solution: str,
        idea_context: str,
    ) -> list[dict[str, Any]]:
        segments: list[dict[str, Any]] = []
        for value in cls._records(values):
            name = cls._text(value.get("segment_name") or value.get("name"))
            priority = cls._text(value.get("priority") or value.get("type")).lower()
            if not name or priority not in {"primary", "secondary"}:
                continue

            verified_quote = cls._verified_quote(
                value.get("source_url"),
                value.get("supporting_evidence", value.get("evidence_quote")),
                evidence_by_url,
            )
            if not verified_quote:
                continue

            source_url, quote = verified_quote
            support_text = f"{quote} {idea_context}"
            segment_fields = {
                "customer_characteristics": cls._text_items(
                    value.get("customer_characteristics")
                    or value.get("characteristics")
                ),
                "main_problems": cls._text_items(
                    value.get("main_problems") or value.get("pain_points")
                ),
                "customer_needs": cls._text_items(
                    value.get("customer_needs") or value.get("needs")
                ),
                "buying_motivation": cls._text_items(value.get("buying_motivation")),
                "adoption_barriers": cls._text_items(
                    value.get("adoption_barriers") or value.get("barriers")
                ),
            }
            if any(
                not cls._numbers_are_supported(item, support_text)
                for items in segment_fields.values()
                for item in items
            ):
                continue
            for field, items in segment_fields.items():
                if not items:
                    segment_fields[field] = [UNAVAILABLE_EVIDENCE]

            inference_basis = cls._text(value.get("inference_basis"))
            is_explicit = name.casefold() in quote.casefold()
            if not is_explicit and (
                not inference_basis or inference_basis not in idea_context
            ):
                continue

            field_evidence_status = {}
            for field, items in segment_fields.items():
                if items == [UNAVAILABLE_EVIDENCE]:
                    field_evidence_status[field] = "unavailable"
                elif all(item.casefold() in quote.casefold() for item in items):
                    field_evidence_status[field] = "evidence_backed"
                elif all(item.casefold() in idea_context.casefold() for item in items):
                    field_evidence_status[field] = "idea_context_only"
                else:
                    field_evidence_status[field] = "analytical_inference"

            segment: dict[str, Any] = {
                "segment_name": name,
                "priority": priority,
                **segment_fields,
                "field_evidence_status": field_evidence_status,
                "supporting_evidence": quote,
                "source_url": source_url,
                "evidence_status": (
                    "evidence_backed" if is_explicit else "analytical_inference"
                ),
            }
            if not is_explicit:
                segment["inference_basis"] = inference_basis
            segments.append(segment)

        if segments:
            return segments

        # Preserve the idea's stated audience without presenting it as market research.
        return [
            {
                "segment_name": target_users,
                "priority": "primary",
                "customer_characteristics": [target_users],
                "main_problems": [problem] if problem else [UNAVAILABLE_EVIDENCE],
                "customer_needs": [solution] if solution else [UNAVAILABLE_EVIDENCE],
                "buying_motivation": [UNAVAILABLE_EVIDENCE],
                "adoption_barriers": [UNAVAILABLE_EVIDENCE],
                "field_evidence_status": {
                    "customer_characteristics": "idea_context_only",
                    "main_problems": "idea_context_only" if problem else "unavailable",
                    "customer_needs": "idea_context_only" if solution else "unavailable",
                    "buying_motivation": "unavailable",
                    "adoption_barriers": "unavailable",
                },
                "supporting_evidence": None,
                "source_url": None,
                "evidence_status": "idea_context_only",
            }
        ]

    def execute(
        self,
        extracted_idea: dict[str, Any],
        search_snippets: list[dict[str, Any]] | dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Analyze market evidence while preserving the existing MarketAgent
        interface and standardized output keys.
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
            "[MarketAgent] Analyzing market opportunity for '%s' in '%s'",
            startup_name,
            industry,
        )

        evidence = self._prepare_evidence(search_snippets)
        evidence_by_url = {item["url"]: item for item in evidence}
        source_urls = [item["url"] for item in evidence]
        if not evidence:
            logger.warning("[MarketAgent] No reliable search evidence available.")

        startup_context: dict[str, Any] = {
            "startup_name": startup_name,
            "industry": industry,
            "problem": problem,
            "solution": solution,
            "target_audience": target_users,
        }
        if extracted_idea.get("original_idea"):
            startup_context["original_idea"] = str(extracted_idea["original_idea"])
        idea_context = "\n".join(
            str(value) for value in startup_context.values() if value
        )

        user_prompt = f"""Analyze the market opportunity and customer segmentation for this startup.

STARTUP INFORMATION:
{json.dumps(startup_context, indent=2, ensure_ascii=False)}

TAVILY SEARCH EVIDENCE (the only source of factual market claims):
{json.dumps(evidence, indent=2, ensure_ascii=False)}

Return the required structured JSON. Cite a supplied URL and an exact supporting
quote for each evidence-backed finding. Use only the idea context for labeled
analytical inferences. When evidence is insufficient, return empty finding lists
or unavailable quantitative metrics; do not fill gaps with general market beliefs.
"""

        result = self.llm_service.generate_structured_json_sync(
            system_prompt=MARKET_ANALYSIS_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
        )
        if not isinstance(result, dict):
            raise TypeError("Market analysis returned an invalid response from LLM.")

        metric_outputs = {
            key: self._verified_metric(result.get(key), evidence_by_url)
            for key in ("tam", "sam", "som", "cagr", "growth_rate")
        }
        tam = metric_outputs["tam"]
        sam = metric_outputs["sam"]
        som = metric_outputs["som"]
        cagr = metric_outputs["cagr"]
        growth = metric_outputs["growth_rate"] or cagr

        market_metrics: dict[str, dict[str, Any]] = {}
        for key, metric in metric_outputs.items():
            if metric:
                market_metrics[key] = metric

        if market_metrics:
            market_size = "; ".join(
                f"{key.upper()}: {metric['value']}"
                for key, metric in (
                    ("tam", tam),
                    ("sam", sam),
                    ("som", som),
                )
                if metric
            )
            market_size = market_size or UNAVAILABLE_SIZING
        else:
            market_size = UNAVAILABLE_SIZING

        trends = self._verified_findings(
            result.get("trends", result.get("market_trends")),
            evidence_by_url,
            name_fields=("trend_name", "name"),
            output_name_key="trend_name",
            explanation_fields=("explanation", "description"),
            idea_context=idea_context,
            include_relevance=True,
        )
        demand_indicators = self._verified_findings(
            result.get("demand_indicators"),
            evidence_by_url,
            name_fields=("indicator_name", "name"),
            output_name_key="indicator_name",
            explanation_fields=("explanation", "description"),
            idea_context=idea_context,
            include_category=True,
        )
        opportunities = self._verified_findings(
            result.get("opportunities"),
            evidence_by_url,
            name_fields=("opportunity_name", "name"),
            output_name_key="opportunity_name",
            explanation_fields=("explanation", "description"),
            idea_context=idea_context,
        )
        challenges = self._verified_findings(
            result.get("challenges", result.get("market_risks")),
            evidence_by_url,
            name_fields=("challenge_name", "name"),
            output_name_key="challenge_name",
            explanation_fields=("explanation", "description"),
            idea_context=idea_context,
        )
        customer_segments = self._customer_segments(
            result.get("customer_segments", result.get("target_segments")),
            evidence_by_url,
            str(target_users),
            str(problem),
            str(solution),
            idea_context,
        )

        demand_drivers = [
            finding["explanation"]
            for finding in demand_indicators
            if finding["category"] == "demand_driver"
        ]

        standardized_output = {
            "industry": str(industry),
            "market_size": market_size,
            "growth_rate": growth["value"] if growth else UNAVAILABLE_GROWTH,
            "customer_segments": customer_segments,
            "target_segments": customer_segments,
            "target_audience": str(target_users),
            "trends": trends,
            "opportunities": opportunities,
            "challenges": challenges,
            "demand_indicators": demand_indicators,
            "source_urls": source_urls,
            "tam": tam["value"] if tam else UNAVAILABLE_SIZING,
            "sam": sam["value"] if sam else UNAVAILABLE_SIZING,
            "som": som["value"] if som else UNAVAILABLE_SIZING,
            "cagr": cagr["value"] if cagr else UNAVAILABLE_CAGR,
            "demand_drivers": (
                "; ".join(demand_drivers) if demand_drivers else UNAVAILABLE_EVIDENCE
            ),
            "market_demand_score": None,
            "market_metrics": market_metrics,
        }

        logger.info(
            "[MarketAgent] Analysis completed successfully for '%s'.",
            startup_name,
        )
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
