"""Unit tests for evidence-grounded MarketAgent analysis."""

from unittest.mock import MagicMock

import pytest
from app.agents.market_agent import (
    UNAVAILABLE_CAGR,
    UNAVAILABLE_EVIDENCE,
    UNAVAILABLE_GROWTH,
    UNAVAILABLE_SIZING,
    MarketAgent,
)

SAMPLE_IDEA = {
    "startup_name": "PrepAI",
    "industry": "EdTech",
    "problem_statement": "Students struggle with technical interview preparation.",
    "proposed_solution": "AI-powered mock interview and feedback platform.",
    "target_customers": "College students and recent graduates",
}

SIZING_URL = "https://www.oecd.org"
SEGMENT_URL = "https://www.census.gov"
SIZING_QUOTE = (
    "The report lists TAM at $8.5 billion worldwide in 2024; SAM at $2.1 billion "
    "in North America in 2024; SOM at $140 million for early-career users in "
    "2024; and a CAGR of 15.8% from 2024 to 2030."
)
SEGMENT_QUOTE = (
    "Final-year CS students report difficulties with technical interview practice, "
    "while university career centers report a need to scale coaching."
)
TREND_QUOTE = (
    "University career centers are adopting AI interview simulators to scale coaching."
)

SAMPLE_SNIPPETS = [
    {
        "title": "Market sizing evidence",
        "url": SIZING_URL,
        "content": SIZING_QUOTE,
        "score": 0.94,
    },
    {
        "title": "Customer segment evidence",
        "url": SEGMENT_URL,
        "content": f"{SEGMENT_QUOTE} {TREND_QUOTE}",
        "score": 0.84,
    },
]


def _metric(value: str, url: str = SIZING_URL) -> dict[str, str]:
    return {
        "value": value,
        "source_url": url,
        "evidence_quote": SIZING_QUOTE,
    }


def _segment(
    name: str,
    priority: str,
    url: str = SEGMENT_URL,
) -> dict[str, object]:
    return {
        "segment_name": name,
        "priority": priority,
        "customer_characteristics": [name],
        "main_problems": ["Technical interview practice difficulties"],
        "customer_needs": ["Scalable interview coaching"],
        "buying_motivation": ["Improve interview preparation"],
        "adoption_barriers": ["Not stated in the supplied evidence"],
        "source_url": url,
        "supporting_evidence": SEGMENT_QUOTE,
    }


def _mock_llm(response: object) -> MagicMock:
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = response
    return mock_llm


def test_market_agent_extracts_tam_sam_and_som_with_evidence_metadata():
    response = {
        "tam": _metric("$8.5 billion worldwide in 2024"),
        "sam": _metric("$2.1 billion in North America in 2024"),
        "som": _metric("$140 million for early-career users in 2024"),
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["tam"] == "$8.5 billion worldwide in 2024"
    assert result["sam"] == "$2.1 billion in North America in 2024"
    assert result["som"] == "$140 million for early-career users in 2024"
    assert result["market_metrics"]["tam"]["supporting_evidence"] == SIZING_QUOTE
    assert result["market_metrics"]["tam"]["source_url"] == SIZING_URL


def test_market_agent_extracts_cagr_growth_rate_and_period_from_evidence():
    response = {
        "cagr": _metric("15.8% from 2024 to 2030"),
        "growth_rate": _metric("15.8% from 2024 to 2030"),
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["cagr"] == "15.8% from 2024 to 2030"
    assert result["growth_rate"] == "15.8% from 2024 to 2030"
    assert result["market_metrics"]["cagr"]["supporting_evidence"] == SIZING_QUOTE


def test_market_agent_distinguishes_primary_and_secondary_segments():
    response = {
        "customer_segments": [
            _segment("Final-year CS students", "primary"),
            _segment("University career centers", "secondary"),
        ]
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert [segment["priority"] for segment in result["customer_segments"]] == [
        "primary",
        "secondary",
    ]
    assert result["customer_segments"][0]["segment_name"] == "Final-year CS students"
    assert result["customer_segments"][1]["segment_name"] == "University career centers"
    assert result["customer_segments"][0]["main_problems"]
    assert result["customer_segments"][0]["customer_needs"]
    assert result["customer_segments"][0]["buying_motivation"]
    assert result["customer_segments"][0]["adoption_barriers"]


def test_market_agent_accepts_only_evidence_backed_trends():
    response = {
        "trends": [
            {
                "trend_name": "AI interview simulator adoption",
                "explanation": "University career centers are adopting AI interview simulators.",
                "source_url": SEGMENT_URL,
                "supporting_evidence": TREND_QUOTE,
                "relevance": "The trend involves interview simulators for career preparation.",
            },
            {
                "trend_name": "Unverified trend",
                "explanation": "A claim with no supporting quote.",
                "source_url": SEGMENT_URL,
                "supporting_evidence": "A fabricated quote not in the supplied snippet.",
                "relevance": "Unverified.",
            },
        ]
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert len(result["trends"]) == 1
    assert result["trends"][0]["trend_name"] == "AI interview simulator adoption"
    assert result["trends"][0]["supporting_evidence"] == TREND_QUOTE
    assert result["trends"][0]["source_url"] == SEGMENT_URL
    assert result["trends"][0]["evidence_status"] == "evidence_backed"


def test_market_agent_marks_unsupported_quantitative_data_unavailable():
    response = {
        "tam": _metric("$99 trillion in 2025"),
        "sam": "A model-generated estimate",
        "som": None,
        "cagr": _metric("45% growth by 2099"),
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["tam"] == UNAVAILABLE_SIZING
    assert result["sam"] == UNAVAILABLE_SIZING
    assert result["som"] == UNAVAILABLE_SIZING
    assert result["cagr"] == UNAVAILABLE_CAGR
    assert result["growth_rate"] == UNAVAILABLE_GROWTH
    assert result["market_size"] == UNAVAILABLE_SIZING


def test_market_agent_reports_missing_quantitative_fields_as_unavailable():
    result = MarketAgent(service=_mock_llm({"industry": "EdTech"})).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["tam"] == UNAVAILABLE_SIZING
    assert result["sam"] == UNAVAILABLE_SIZING
    assert result["som"] == UNAVAILABLE_SIZING
    assert result["cagr"] == UNAVAILABLE_CAGR


def test_market_agent_handles_empty_search_results_without_inventing_findings():
    result = MarketAgent(service=_mock_llm({})).execute(SAMPLE_IDEA, [])

    assert result["source_urls"] == []
    assert result["tam"] == UNAVAILABLE_SIZING
    assert result["cagr"] == UNAVAILABLE_CAGR
    assert result["trends"] == []
    assert result["demand_indicators"] == []
    assert result["opportunities"] == []
    assert result["challenges"] == []
    assert result["demand_drivers"] == UNAVAILABLE_EVIDENCE
    assert result["customer_segments"][0]["evidence_status"] == "idea_context_only"


def test_market_agent_safely_filters_malformed_and_low_quality_snippets():
    snippets = [
        "not-a-dictionary",
        {"title": "Missing URL", "content": "This content is long enough to be considered."},
        {"title": "Invalid URL", "url": "javascript:alert(1)", "content": SIZING_QUOTE},
        {"title": "Too short", "url": SIZING_URL, "content": "Tiny"},
        {
            "title": "Low relevance",
            "url": "https://www.federalreserve.gov",
            "content": "A sufficiently long but low relevance search snippet.",
            "score": 0.01,
        },
        {
            "title": "Good result",
            "url": SIZING_URL,
            "content": SIZING_QUOTE,
            "score": "invalid",
        },
    ]

    mock_llm = _mock_llm({})
    result = MarketAgent(service=mock_llm).execute(SAMPLE_IDEA, snippets)

    assert result["source_urls"] == [SIZING_URL]
    prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Good result" in prompt
    assert "Too short" not in prompt
    assert "Low relevance" not in prompt


def test_market_agent_deduplicates_source_urls_and_keeps_best_scored_snippet():
    snippets = [
        {
            "title": "Lower score duplicate",
            "url": f"{SIZING_URL}/",
            "content": "A sufficiently long duplicate snippet with lower relevance.",
            "score": 0.4,
        },
        {
            "title": "Higher score duplicate",
            "url": SIZING_URL,
            "content": SIZING_QUOTE,
            "score": 0.9,
        },
    ]
    mock_llm = _mock_llm({})

    result = MarketAgent(service=mock_llm).execute(SAMPLE_IDEA, snippets)

    assert result["source_urls"] == [SIZING_URL]
    prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Higher score duplicate" in prompt
    assert "Lower score duplicate" not in prompt


@pytest.mark.parametrize("response", [None, "not-json", []])
def test_market_agent_rejects_non_dictionary_llm_responses(response):
    with pytest.raises(TypeError, match="invalid response"):
        MarketAgent(service=_mock_llm(response)).execute(SAMPLE_IDEA, SAMPLE_SNIPPETS)


def test_market_agent_handles_missing_and_malformed_llm_fields_gracefully():
    response = {
        "trends": "not-a-list-or-object",
        "customer_segments": [None, {"segment_name": "", "priority": "primary"}],
        "demand_indicators": {"name": 17},
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["tam"] == UNAVAILABLE_SIZING
    assert result["trends"] == []
    assert result["demand_indicators"] == []
    assert result["customer_segments"][0]["evidence_status"] == "idea_context_only"


def test_market_agent_rejects_unsupported_source_urls_from_llm():
    fabricated_url = "https://market-data.invalid/report"
    response = {
        "tam": {
            "value": "$8.5 billion worldwide in 2024",
            "source_url": fabricated_url,
            "evidence_quote": SIZING_QUOTE,
        },
        "trends": [
            {
                "trend_name": "A claimed trend",
                "explanation": "The market is adopting this approach.",
                "source_url": fabricated_url,
                "supporting_evidence": TREND_QUOTE,
                "relevance": "Relevant to the startup.",
            }
        ],
        "source_urls": [fabricated_url],
    }

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["tam"] == UNAVAILABLE_SIZING
    assert result["trends"] == []
    assert fabricated_url not in result["source_urls"]


def test_market_agent_does_not_use_llm_or_hardcoded_market_demand_score():
    response = {"market_demand_score": 85.0}

    result = MarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA, SAMPLE_SNIPPETS
    )

    assert result["market_demand_score"] is None


def test_report_agent_handles_unscored_market_demand():
    from app.agents.report_agent import ReportAgent

    trend = {
        "trend_name": "AI interview simulator adoption",
        "explanation": "University career centers are adopting AI interview simulators.",
        "supporting_evidence": TREND_QUOTE,
        "source_url": SEGMENT_URL,
        "evidence_status": "evidence_backed",
        "relevance": "Relevant to the startup idea.",
    }
    report = ReportAgent().compile_report(
        SAMPLE_IDEA,
        market_data={
            "market_demand_score": None,
            "tam": UNAVAILABLE_SIZING,
            "trends": [trend],
        },
    )

    assert report["scores"]["market_demand"] is None
    assert report["scores"]["overall"] > 0
    assert report["market_analysis"]["tam"] == UNAVAILABLE_SIZING
    assert report["market_analysis"]["trends"] == [trend]
    assert SEGMENT_URL in report["market_trends"][0]
    assert TREND_QUOTE in report["market_trends"][0]


def test_market_agent_propagates_llm_service_errors():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.side_effect = RuntimeError("LLM unavailable")

    with pytest.raises(RuntimeError, match="LLM unavailable"):
        MarketAgent(service=mock_llm).execute(SAMPLE_IDEA, SAMPLE_SNIPPETS)


def test_market_agent_preserves_standardized_output_keys_and_wrapped_results():
    mock_llm = _mock_llm({})
    result = MarketAgent(service=mock_llm).execute(
        SAMPLE_IDEA, {"search_results": SAMPLE_SNIPPETS}
    )

    required_keys = {
        "industry",
        "market_size",
        "growth_rate",
        "customer_segments",
        "target_segments",
        "target_audience",
        "trends",
        "opportunities",
        "challenges",
        "demand_indicators",
        "source_urls",
        "tam",
        "sam",
        "som",
        "cagr",
        "demand_drivers",
        "market_demand_score",
    }
    assert required_keys.issubset(result)
    assert result["industry"] == "EdTech"
    assert result["target_audience"] == "College students and recent graduates"
    assert len(result["source_urls"]) == 2
    user_prompt = mock_llm.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "PrepAI" in user_prompt
    assert SIZING_URL in user_prompt


def test_market_agent_validates_idea_input():
    agent = MarketAgent(service=_mock_llm({}))

    with pytest.raises(TypeError, match="dictionary"):
        agent.execute("not-a-dictionary", SAMPLE_SNIPPETS)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="non-empty dictionary"):
        agent.execute({}, SAMPLE_SNIPPETS)
