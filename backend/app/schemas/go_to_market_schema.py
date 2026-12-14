"""Structured output models for Go-To-Market strategy recommendations."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class GoToMarketModel(BaseModel):
    """Base model that rejects malformed or unexpected agent output fields."""

    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class StrategyRecommendation(GoToMarketModel):
    recommendation: str = Field(..., description="Specific action tailored to the startup")
    rationale: str = Field(..., description="Why this action fits the startup and available context")
    target_segment: str = Field(..., description="Customer segment this action serves")
    priority: Literal["high", "medium", "low"]


class PricingTier(GoToMarketModel):
    tier_name: str
    target_segment: str
    price_guidance: str = Field(
        ...,
        description="Qualitative price or packaging guidance; not an invented price point",
    )
    included_value: str
    validation_method: str = Field(
        ...,
        description="How to validate willingness to pay before setting a price",
    )


class PricingStrategy(GoToMarketModel):
    recommended_model: str
    freemium_or_subscription: str
    tiers: list[PricingTier]
    pricing_justification: str
    willingness_to_pay_considerations: list[str]
    risks_and_assumptions: list[str]


class MarketingChannel(GoToMarketModel):
    channel: str
    priority: Literal["high", "medium", "low"]
    suitability: str
    target_segment: str
    usage: str
    expected_benefit: str
    limitations: list[str]


class AcquisitionApproach(GoToMarketModel):
    approach: str
    target_segment: str
    actions: list[str]
    rationale: str
    resource_level: Literal["low", "medium", "high"]


class RoadmapPhase(GoToMarketModel):
    phase: str
    timeframe: str
    objective: str
    actions: list[str]
    success_signals: list[str]


class RiskOrAssumption(GoToMarketModel):
    category: Literal["risk", "assumption", "information_gap"]
    statement: str
    mitigation_or_validation: str


class SupportingEvidence(GoToMarketModel):
    source: Literal[
        "market_analysis",
        "competitor_analysis",
        "startup_idea",
        "swot_analysis",
        "mvp_recommendations",
    ]
    finding: str
    evidence_status: Literal[
        "evidence_backed",
        "upstream_agent_finding",
        "idea_context",
        "limitation",
    ]
    source_url: str | None
    supporting_quote: str | None
    strategic_use: str


class GoToMarketStrategyOutput(GoToMarketModel):
    """Complete, validated response produced by the Go-To-Market Strategy Agent."""

    executive_summary: str
    product_positioning_statement: str
    target_market_positioning: str
    key_product_differentiators: list[str]
    customer_pain_points_addressed: list[str]
    competitive_differentiation: str
    unique_value_proposition: str
    pricing_strategy: PricingStrategy
    marketing_channels: list[MarketingChannel]
    customer_acquisition_strategy: list[AcquisitionApproach]
    early_adoption_strategies: list[StrategyRecommendation]
    customer_engagement_approaches: list[StrategyRecommendation]
    referral_and_word_of_mouth: list[StrategyRecommendation]
    partnership_opportunities: list[StrategyRecommendation]
    customer_retention_suggestions: list[StrategyRecommendation]
    first_customer_plan: list[RoadmapPhase]
    primary_early_adopter_segments: list[str]
    where_to_find_first_customers: list[str]
    outreach_strategies: list[StrategyRecommendation]
    pilot_testing_opportunities: list[str]
    early_feedback_methods: list[str]
    initial_conversion_strategy: str
    implementation_roadmap: list[RoadmapPhase]
    risks_and_assumptions: list[RiskOrAssumption]
    supporting_evidence: list[SupportingEvidence]
