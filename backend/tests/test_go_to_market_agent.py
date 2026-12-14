"""Unit tests for evidence-aware Go-To-Market strategy generation."""

from copy import deepcopy
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from app.agents import GoToMarketAgent
from app.agents.go_to_market_agent import GoToMarketAgent as GoToMarketAgentImplementation
from app.schemas.go_to_market_schema import GoToMarketStrategyOutput

SAMPLE_IDEA = {
    "startup_name": "PrepAI",
    "industry": "EdTech & Career Tech",
    "problem_statement": "College students struggle to get realistic interview practice.",
    "proposed_solution": "An AI mock-interview coach with tailored feedback.",
    "target_customers": "Final-year university students and career centers",
    "business_model": "Freemium subscription with institutional plans",
}

MARKET_URL = "https://research.example.org/career-centers"
MARKET_QUOTE = (
    "University career centers are adopting interview simulators to scale coaching."
)
COMPETITOR_URL = "https://competitor.example.org/product"

MARKET_DATA = {
    "customer_segments": [
        {
            "segment_name": "University career centers",
            "priority": "primary",
            "evidence_status": "evidence_backed",
            "source_url": MARKET_URL,
            "supporting_evidence": MARKET_QUOTE,
        }
    ]
}
COMPETITOR_DATA = {
    "direct_competitors": [
        {
            "name": "Interview Practice Co.",
            "source_urls": [COMPETITOR_URL],
            "pricing": "Not available from current search results.",
        }
    ],
    "market_gaps": ["Scalable personalized feedback"],
}

VALID_RESPONSE = {
    "executive_summary": "Start with career centers seeking scalable interview practice.",
    "product_positioning_statement": (
        "For career centers supporting final-year students, PrepAI provides "
        "repeatable AI interview practice and individualized feedback."
    ),
    "target_market_positioning": (
        "Position first as a career-center coaching extender, then test direct "
        "student adoption."
    ),
    "key_product_differentiators": ["Practice available without scheduling a coach"],
    "customer_pain_points_addressed": ["Limited access to repeated practice"],
    "competitive_differentiation": (
        "Emphasize scalable, tailored practice rather than claiming unverified "
        "competitor shortcomings."
    ),
    "unique_value_proposition": (
        "Help students practice interviews repeatedly and receive tailored feedback."
    ),
    "pricing_strategy": {
        "recommended_model": "Freemium individual access with institution-paid plans",
        "freemium_or_subscription": (
            "Use a free entry experience and test paid recurring access for "
            "students and career-center cohorts."
        ),
        "tiers": [
            {
                "tier_name": "Starter",
                "target_segment": "Individual students",
                "price_guidance": "Free, limited practice to demonstrate product value",
                "included_value": "Core interview practice",
                "validation_method": "Compare conversion after interviews with student users",
            },
            {
                "tier_name": "Career Center",
                "target_segment": "University career centers",
                "price_guidance": "Institutional pilot followed by negotiated recurring access",
                "included_value": "Cohort access and aggregate program insights",
                "validation_method": "Offer a paid pilot and interview budget owners",
            },
        ],
        "pricing_justification": (
            "The two buyer groups have different purchasing paths; test value "
            "and packaging before setting price points."
        ),
        "willingness_to_pay_considerations": [
            "Interview student users and career-center budget owners separately."
        ],
        "risks_and_assumptions": [
            "Institutional procurement timing and student payment intent are unvalidated."
        ],
    },
    "marketing_channels": [
        {
            "channel": "Career-center partnerships",
            "priority": "high",
            "suitability": "The idea includes university career centers as a target segment.",
            "target_segment": "University career centers",
            "usage": "Offer a small pilot for one interview-preparation workshop.",
            "expected_benefit": "Direct access to a concentrated student cohort.",
            "limitations": ["Requires institutional coordination and approval."],
        },
        {
            "channel": "Student communities",
            "priority": "medium",
            "suitability": "Students can try an individual practice workflow.",
            "target_segment": "Final-year students",
            "usage": "Run opt-in practice sessions through relevant campus groups.",
            "expected_benefit": "Fast product feedback from intended users.",
            "limitations": ["Participation may not indicate payment intent."],
        },
    ],
    "customer_acquisition_strategy": [
        {
            "approach": "Career-center pilot",
            "target_segment": "Career-center program leads",
            "actions": ["Demonstrate the workflow", "Agree on a focused pilot cohort"],
            "rationale": "Tests institutional value and student usage together.",
            "resource_level": "low",
        }
    ],
    "early_adoption_strategies": [
        {
            "recommendation": "Recruit students preparing for upcoming interviews.",
            "rationale": "They can assess the core practice workflow in context.",
            "target_segment": "Final-year students",
            "priority": "high",
        }
    ],
    "customer_engagement_approaches": [
        {
            "recommendation": "Invite users to complete a second practice session.",
            "rationale": "Repeat usage helps test feedback utility.",
            "target_segment": "Pilot students",
            "priority": "medium",
        }
    ],
    "referral_and_word_of_mouth": [
        {
            "recommendation": "Ask satisfied pilot users to invite a peer to practice.",
            "rationale": "Peer invitations fit a student-led practice flow.",
            "target_segment": "Pilot students",
            "priority": "medium",
        }
    ],
    "partnership_opportunities": [
        {
            "recommendation": "Co-design a workshop with a university career center.",
            "rationale": "Tests the institutional use case and reaches target students.",
            "target_segment": "Career centers and students",
            "priority": "high",
        }
    ],
    "customer_retention_suggestions": [
        {
            "recommendation": "Show progress between practice sessions.",
            "rationale": "Visible improvement may encourage repeat preparation.",
            "target_segment": "Student users",
            "priority": "medium",
        }
    ],
    "first_customer_plan": [
        {
            "phase": "Discovery",
            "timeframe": "Weeks 1-2",
            "objective": "Validate workflow and recruit pilot participants.",
            "actions": ["Contact career-center leads", "Interview students preparing for interviews"],
            "success_signals": ["Qualified pilot interest", "Repeated pain points"],
        },
        {
            "phase": "Pilot",
            "timeframe": "Weeks 3-6",
            "objective": "Test whether the product helps students practice.",
            "actions": ["Run a small campus pilot", "Collect feedback after each session"],
            "success_signals": ["Students complete repeat sessions", "Documented product feedback"],
        },
    ],
    "primary_early_adopter_segments": [
        "Final-year students actively preparing for interviews",
        "University career centers seeking scalable practice",
    ],
    "where_to_find_first_customers": [
        "University career-center programs",
        "Student career and interview-preparation groups",
    ],
    "outreach_strategies": [
        {
            "recommendation": "Request a short discovery call with a career-center program lead.",
            "rationale": "Tests whether the proposed workflow fits an existing program.",
            "target_segment": "Career-center program leads",
            "priority": "high",
        }
    ],
    "pilot_testing_opportunities": [
        "Run an opt-in pilot through one university career center."
    ],
    "early_feedback_methods": [
        "Ask students to rate feedback usefulness after a practice session.",
        "Interview career-center staff about workflow fit.",
    ],
    "initial_conversion_strategy": (
        "Convert pilot interest to a paid institutional test only after agreeing "
        "on outcomes and confirming budget-owner willingness."
    ),
    "implementation_roadmap": [
        {
            "phase": "Validate",
            "timeframe": "Weeks 1-2",
            "objective": "Confirm the beachhead buyer and top practice need.",
            "actions": ["Conduct focused student and staff interviews"],
            "success_signals": ["Repeated problem statements and pilot interest"],
        },
        {
            "phase": "Test",
            "timeframe": "Weeks 3-6",
            "objective": "Run a small pilot and evaluate repeat use.",
            "actions": ["Launch the pilot", "Review feedback and usage"],
            "success_signals": ["Observed repeat usage and actionable feedback"],
        },
    ],
    "risks_and_assumptions": [
        {
            "category": "assumption",
            "statement": "Career centers may value a scalable practice tool.",
            "mitigation_or_validation": "Validate through discovery and a bounded pilot.",
        },
        {
            "category": "information_gap",
            "statement": "No verified willingness-to-pay information was supplied.",
            "mitigation_or_validation": "Test a paid pilot with the budget owner.",
        },
    ],
    "supporting_evidence": [
        {
            "source": "market_analysis",
            "finding": "Career centers are adopting interview simulators to scale coaching.",
            "evidence_status": "evidence_backed",
            "source_url": MARKET_URL,
            "supporting_quote": MARKET_QUOTE,
            "strategic_use": "Supports testing career centers as an initial segment.",
        },
        {
            "source": "competitor_analysis",
            "finding": "A named direct competitor was included in the upstream analysis.",
            "evidence_status": "upstream_agent_finding",
            "source_url": COMPETITOR_URL,
            "supporting_quote": None,
            "strategic_use": "Informs a recommendation to differentiate by use case.",
        },
    ],
}


def _mock_llm(response: object) -> MagicMock:
    service = MagicMock()
    service.generate_structured_json_sync.return_value = response
    return service


def test_agent_generates_strategy_from_idea_and_previous_agent_outputs():
    service = _mock_llm(deepcopy(VALID_RESPONSE))
    result = GoToMarketAgent(service=service).execute(
        SAMPLE_IDEA,
        market_data=MARKET_DATA,
        competitor_data=COMPETITOR_DATA,
    )

    assert result["executive_summary"].startswith("Start with career centers")
    prompt = service.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "PrepAI" in prompt
    assert "University career centers" in prompt
    assert "Interview Practice Co." in prompt
    assert '"product_positioning_statement"' in prompt


def test_product_positioning_and_uvp_are_present_and_startup_specific():
    result = GoToMarketAgent(service=_mock_llm(deepcopy(VALID_RESPONSE))).execute(
        SAMPLE_IDEA, MARKET_DATA, COMPETITOR_DATA
    )

    assert "career centers" in result["product_positioning_statement"].lower()
    assert "students" in result["unique_value_proposition"].lower()
    assert result["key_product_differentiators"]
    assert result["customer_pain_points_addressed"]


def test_pricing_recommendations_have_validation_and_no_claimed_wtp():
    result = GoToMarketAgent(service=_mock_llm(deepcopy(VALID_RESPONSE))).execute(
        SAMPLE_IDEA, MARKET_DATA, COMPETITOR_DATA
    )

    pricing = result["pricing_strategy"]
    assert pricing["recommended_model"]
    assert pricing["tiers"]
    assert all(tier["validation_method"] for tier in pricing["tiers"])
    assert pricing["willingness_to_pay_considerations"]
    assert pricing["risks_and_assumptions"]


def test_marketing_channels_include_fit_segment_use_benefit_and_limitations():
    result = GoToMarketAgent(service=_mock_llm(deepcopy(VALID_RESPONSE))).execute(
        SAMPLE_IDEA, MARKET_DATA, COMPETITOR_DATA
    )

    assert result["marketing_channels"]
    for channel in result["marketing_channels"]:
        assert channel["priority"] in {"high", "medium", "low"}
        assert channel["suitability"]
        assert channel["target_segment"]
        assert channel["usage"]
        assert channel["expected_benefit"]
        assert channel["limitations"]


def test_first_customer_plan_is_phased_and_includes_outreach_and_feedback():
    result = GoToMarketAgent(service=_mock_llm(deepcopy(VALID_RESPONSE))).execute(
        SAMPLE_IDEA, MARKET_DATA, COMPETITOR_DATA
    )

    assert result["primary_early_adopter_segments"]
    assert result["where_to_find_first_customers"]
    assert result["outreach_strategies"]
    assert result["pilot_testing_opportunities"]
    assert result["early_feedback_methods"]
    assert result["initial_conversion_strategy"]
    assert all(phase["actions"] and phase["success_signals"] for phase in result["first_customer_plan"])


@pytest.mark.parametrize(
    ("market_data", "competitor_data", "missing_section"),
    [
        (None, COMPETITOR_DATA, "MARKET ANALYSIS OUTPUT (may be empty):\n{}"),
        (MARKET_DATA, None, "COMPETITOR ANALYSIS OUTPUT (may be empty):\n{}"),
    ],
)
def test_missing_upstream_analysis_is_explicitly_supported(
    market_data, competitor_data, missing_section
):
    response = deepcopy(VALID_RESPONSE)
    if market_data is None:
        response["supporting_evidence"] = [
            item
            for item in response["supporting_evidence"]
            if item["source"] != "market_analysis"
        ]
    if competitor_data is None:
        response["supporting_evidence"] = [
            item
            for item in response["supporting_evidence"]
            if item["source"] != "competitor_analysis"
        ]
    missing_source = (
        "market_analysis" if market_data is None else "competitor_analysis"
    )
    response["supporting_evidence"].append(
        {
            "source": missing_source,
            "finding": f"No {missing_source.replace('_', ' ')} evidence was supplied.",
            "evidence_status": "limitation",
            "source_url": None,
            "supporting_quote": None,
            "strategic_use": "Validate this information before scaling the recommendation.",
        }
    )
    service = _mock_llm(response)
    result = GoToMarketAgent(service=service).execute(
        SAMPLE_IDEA,
        market_data=market_data,
        competitor_data=competitor_data,
    )

    prompt = service.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert missing_section in prompt
    assert "analysis is absent or inconclusive" in prompt
    assert any(
        item["source"] == missing_source and item["evidence_status"] == "limitation"
        for item in result["supporting_evidence"]
    )


@pytest.mark.parametrize(
    ("idea", "market_data", "error", "message"),
    [
        ("not-a-dictionary", None, TypeError, "must be a dictionary"),
        ({}, None, ValueError, "non-empty dictionary"),
        (
            SAMPLE_IDEA,
            [],
            TypeError,
            "market_data must be a dictionary or None",
        ),
    ],
)
def test_agent_rejects_empty_or_malformed_input(idea, market_data, error, message):
    service = _mock_llm(deepcopy(VALID_RESPONSE))
    agent = GoToMarketAgent(service=service)

    with pytest.raises(error, match=message):
        agent.execute(idea, market_data=market_data)
    service.generate_structured_json_sync.assert_not_called()


@pytest.mark.parametrize("response", [None, "not-json", []])
def test_agent_rejects_non_dictionary_llm_response(response):
    with pytest.raises(TypeError, match="invalid response"):
        GoToMarketAgent(service=_mock_llm(response)).execute(SAMPLE_IDEA)


def test_agent_rejects_incomplete_structured_llm_response():
    with pytest.raises(ValueError, match="invalid structured response"):
        GoToMarketAgent(service=_mock_llm({"executive_summary": "Incomplete"})).execute(
            SAMPLE_IDEA
        )


def test_agent_rejects_untrusted_market_citation():
    response = deepcopy(VALID_RESPONSE)
    response["supporting_evidence"][0]["supporting_quote"] = "Invented market claim."

    with pytest.raises(ValueError, match="cited market evidence not present"):
        GoToMarketAgent(service=_mock_llm(response)).execute(
            SAMPLE_IDEA,
            market_data=MARKET_DATA,
            competitor_data=COMPETITOR_DATA,
        )


def test_agent_accepts_verified_market_metric_citation():
    response = deepcopy(VALID_RESPONSE)
    market_data = {
        "source_urls": [MARKET_URL],
        "market_metrics": {
            "tam": {
                "value": "A verified metric",
                "source_url": MARKET_URL,
                "supporting_evidence": MARKET_QUOTE,
            }
        },
    }

    result = GoToMarketAgent(service=_mock_llm(response)).execute(
        SAMPLE_IDEA,
        market_data=market_data,
        competitor_data=COMPETITOR_DATA,
    )

    assert result["supporting_evidence"][0]["source_url"] == MARKET_URL


def test_agent_propagates_llm_service_failure():
    service = MagicMock()
    service.generate_structured_json_sync.side_effect = RuntimeError("LLM unavailable")

    with pytest.raises(RuntimeError, match="LLM unavailable"):
        GoToMarketAgent(service=service).execute(SAMPLE_IDEA)


def test_output_validates_and_agent_matches_existing_architecture():
    service = _mock_llm(deepcopy(VALID_RESPONSE))
    agent = GoToMarketAgent(service=service)

    assert isinstance(agent, GoToMarketAgentImplementation)
    assert isinstance(agent, GoToMarketAgent)
    assert isinstance(
        agent.execute(
            SAMPLE_IDEA,
            MARKET_DATA,
            COMPETITOR_DATA,
            swot_data={"strengths": ["Targeted interview practice"]},
            mvp_data={"features": ["Practice simulation", "Feedback summary"]},
        ),
        dict,
    )
    prompt = service.generate_structured_json_sync.call_args.kwargs["user_prompt"]
    assert "Targeted interview practice" in prompt
    assert "Feedback summary" in prompt
    validated = GoToMarketStrategyOutput.model_validate(VALID_RESPONSE)
    assert validated.model_dump() == VALID_RESPONSE

    malformed = deepcopy(VALID_RESPONSE)
    malformed["marketing_channels"][0]["priority"] = "urgent"
    with pytest.raises(ValidationError):
        GoToMarketStrategyOutput.model_validate(malformed)
