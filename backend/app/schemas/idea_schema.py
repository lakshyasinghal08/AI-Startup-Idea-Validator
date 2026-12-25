"""
Idea & Search Schemas
=====================
Purpose:
    Defines Pydantic models for startup idea submissions, validation results,
    SWOT representations, consulting analysis dossiers, and market search queries.

Milestone Notes:
    - Milestone 1: Data transfer schema declarations with type validation and single-input support.
    - Future Milestones: Will be connected to persistent storage and PDF exports.
"""

from typing import Any

from pydantic import BaseModel, Field, model_validator

from app.core.security import sanitize_untrusted_text


class IdeaCreateRequest(BaseModel):
    """
    Schema for incoming startup idea validation requests.
    Supports a single natural language description ('idea') or composite individual fields.
    """
    idea: str | None = Field(
        default=None,
        max_length=5000,
        description="Single natural language startup idea description",
        examples=["I want to build an AI platform that helps students prepare for interviews."],
    )
    title: str | None = Field(
        default=None,
        max_length=200,
        description="Startup Name or working title",
        examples=["EcoRoute Logistics"],
    )
    problem_statement: str | None = Field(
        default=None,
        max_length=5000,
        description="The core problem the startup intends to solve",
        examples=["Freight carriers lose 15% of annual operating budget on suboptimal fuel routing."],
    )
    solution: str | None = Field(
        default=None,
        max_length=5000,
        description="The proposed product or technological solution",
        examples=["AI-powered smart routing system reducing fuel consumption and emissions."],
    )
    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Composite elevator pitch and problem-solution description",
    )
    target_market: str | None = Field(
        default=None,
        max_length=150,
        description="Industry or market vertical",
        examples=["Logistics & Supply Chain"],
    )
    target_audience: str | None = Field(
        default=None,
        max_length=255,
        description="Target customers or buyer personas",
        examples=["Mid-market trucking fleets and dispatchers"],
    )
    monetization_model: str | None = Field(
        default=None,
        max_length=300,
        description="Business and revenue model",
        examples=["B2B SaaS monthly recurring subscription"],
    )
    estimated_budget: str | None = Field(
        default=None,
        max_length=300,
        description="Initial planned budget or capital outlay",
        examples=["$50,000"],
    )
    additional_info: str | None = Field(
        default=None,
        max_length=5000,
        description="Any additional information, traction, or founder context",
    )

    @model_validator(mode="after")
    def sync_fields(self):
        """Sanitize untrusted text inputs and ensure title, description, and target_market are populated."""
        self.idea = sanitize_untrusted_text(self.idea)
        self.title = sanitize_untrusted_text(self.title)
        self.problem_statement = sanitize_untrusted_text(self.problem_statement)
        self.solution = sanitize_untrusted_text(self.solution)
        self.description = sanitize_untrusted_text(self.description)
        self.target_market = sanitize_untrusted_text(self.target_market)
        self.target_audience = sanitize_untrusted_text(self.target_audience)
        self.monetization_model = sanitize_untrusted_text(self.monetization_model)
        self.estimated_budget = sanitize_untrusted_text(self.estimated_budget)
        self.additional_info = sanitize_untrusted_text(self.additional_info)

        raw_text = (self.idea or self.description or "").strip()
        if not raw_text and not self.title and not self.problem_statement:
            raise ValueError("Startup idea description or title must be provided.")

        combined_signal = "".join(
            ch for ch in (raw_text or self.title or self.problem_statement or "") if ch.isalnum()
        )
        if len(combined_signal) < 5:
            raise ValueError(
                "Please provide at least 5 alphanumeric characters describing your startup idea."
            )

        if not self.description:
            if self.idea:
                self.description = self.idea
            else:
                parts = []
                if self.problem_statement:
                    parts.append(f"Problem: {self.problem_statement}")
                if self.solution:
                    parts.append(f"Solution: {self.solution}")
                if self.additional_info:
                    parts.append(f"Notes: {self.additional_info}")
                self.description = " | ".join(parts) if parts else (self.title or "Startup Idea")

        if not self.title:
            candidate = (self.idea or self.description or "Startup Idea").split(".")[0].strip()
            self.title = candidate[:60] if candidate else "Startup Idea"

        if not self.target_market:
            self.target_market = "Technology & Services"

        return self


class SWOTAnalysis(BaseModel):
    """Structured 4-quadrant SWOT matrix representation."""
    strengths: list[str] = Field(default_factory=list, description="Internal strengths")
    weaknesses: list[str] = Field(default_factory=list, description="Internal weaknesses")
    opportunities: list[str] = Field(default_factory=list, description="External opportunities")
    threats: list[str] = Field(default_factory=list, description="External risks & threats")


class ValidationScores(BaseModel):
    """Quantitative scoring indices (0-100 scale)."""
    overall: float = Field(default=0.0, ge=0.0, le=100.0, description="Overall idea score")
    feasibility: float = Field(default=0.0, ge=0.0, le=100.0, description="Technical and business feasibility")
    market_demand: float = Field(default=0.0, ge=0.0, le=100.0, description="Market demand and sizing potential")
    uniqueness: float = Field(default=0.0, ge=0.0, le=100.0, description="Differentiation against existing solutions")


class MVPFeatureItem(BaseModel):
    """Single prioritized MVP feature recommendation with upstream reasoning."""
    name: str
    description: str
    reasoning: str
    priority: str = Field(
        default="Must Have",
        description="Must Have | Should Have | Could Have | Won't Have",
    )
    implementation_effort: str = Field(default="Medium", description="Low | Medium | High")


class MVPTechStackItem(BaseModel):
    """Single recommended technology stack choice with engineering reasoning."""
    layer: str = Field(description="Frontend | Backend | AI / ML | Database | Infrastructure")
    technology: str
    reasoning: str


class MVPDevelopmentPhase(BaseModel):
    """Ordered build phase inside the recommended MVP development priority."""
    phase: str
    focus: str
    reasoning: str


class MVPValidationMetric(BaseModel):
    """Quantifiable KPI used to validate early MVP traction."""
    metric: str
    target: str
    reasoning: str


class MVPSuccessCriterion(BaseModel):
    """Clear go/no-go benchmark determining MVP validation success."""
    criterion: str
    reasoning: str


class MVPRecommendationOutput(BaseModel):
    """Strongly-typed contract for MVP Feature Recommendation Agent."""
    core_value_proposition: str
    must_have_features: list[MVPFeatureItem] = Field(default_factory=list)
    should_have_features: list[MVPFeatureItem] = Field(default_factory=list)
    could_have_features: list[MVPFeatureItem] = Field(default_factory=list)
    wont_have_features: list[MVPFeatureItem] = Field(default_factory=list)
    recommended_development_priority: list[MVPDevelopmentPhase] = Field(default_factory=list)
    suggested_tech_stack: list[MVPTechStackItem] = Field(default_factory=list)
    estimated_mvp_timeline: str = Field(default="6-8 weeks")
    validation_metrics: list[MVPValidationMetric] = Field(default_factory=list)
    success_criteria: list[MVPSuccessCriterion] = Field(default_factory=list)


class GTMStrategyHighlight(BaseModel):
    """Single strategic GTM statement paired with evidence-backed reasoning."""
    statement: str
    reasoning: str


class GTMCustomerProfile(BaseModel):
    """Detailed Ideal Customer Profile (ICP) for initial beachhead outreach."""
    persona_name: str
    demographics_and_role: str
    core_pain_points: list[str] = Field(default_factory=list)
    buying_triggers: list[str] = Field(default_factory=list)
    reasoning: str


class GTMCustomerSegment(BaseModel):
    """Prioritized target customer segment."""
    segment: str
    priority: str = Field(default="Primary", description="Primary | Secondary | Expansion")
    reasoning: str


class GTMPricingStrategy(BaseModel):
    """Early-stage pricing recommendation benchmarked against competitors."""
    model: str
    recommended_tiers: list[str] = Field(default_factory=list)
    reasoning: str


class GTMAcquisitionChannel(BaseModel):
    """Targeted customer acquisition channel with execution tactic and CAC profile."""
    channel: str
    tactic: str
    expected_cac_profile: str = Field(default="Low")
    reasoning: str


class GTMStrategyPillar(BaseModel):
    """Core marketing or sales execution pillar."""
    pillar: str
    description: str
    reasoning: str


class GTMLaunchPhase(BaseModel):
    """Sequenced launch phase with goals and concrete actions."""
    phase: str
    objectives: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    reasoning: str


class GTMFirst100Step(BaseModel):
    """Concrete step in the First 100 Customers playbook."""
    step: str
    target_channel: str
    execution_tactic: str
    reasoning: str


class GTMGrowthMilestone(BaseModel):
    """Post-launch growth horizon milestone."""
    timeframe: str
    milestone: str
    reasoning: str


class GTMKPIItem(BaseModel):
    """Measurable business KPI tracked during launch and growth."""
    kpi: str
    target: str
    reasoning: str


class GTMLaunchRisk(BaseModel):
    """GTM-specific launch risk with mitigation plan and rationale."""
    risk: str
    mitigation: str
    reasoning: str


class GTMSuccessMetric(BaseModel):
    """Empirical go/no-go metric defining launch success."""
    metric: str
    threshold: str
    reasoning: str


class PrioritizedDecisionItem(BaseModel):
    """Single ranked strategic decision connecting evidence to execution priority."""
    rank: int = Field(ge=1)
    priority: str = Field(default="P1 High", description="P0 Critical | P1 High | P2 Medium")
    recommendation: str
    evidence: str
    reasoning: str
    business_impact: str
    risk: str
    confidence: str = Field(default="Moderate", description="High | Moderate | Low")
    implementation_order: int = Field(default=1, ge=1)
    technical_complexity: str = Field(default="Medium", description="Low | Medium | High")
    expected_roi: str = Field(default="High")
    time_to_build: str = Field(default="2-4 weeks")


class BusinessScorecardItem(BaseModel):
    """Qualitative strategic dimension rating backed by concrete explanation."""
    dimension: str
    rating: str = Field(description="High | Moderate-High | Moderate | Low-Moderate | Low")
    tier_level: int = Field(default=3, ge=1, le=5)
    explanation: str


class ConsistencyIssue(BaseModel):
    """Detected cross-agent contradiction and its resolution note."""
    area: str
    severity: str = Field(default="Moderate", description="High | Moderate | Low")
    conflict_description: str
    resolution: str


class ConsistencyReport(BaseModel):
    """Cross-agent consistency audit verifying alignment across pipeline stages."""
    is_consistent: bool = True
    conflicts_detected: int = 0
    issues: list[ConsistencyIssue] = Field(default_factory=list)
    summary: str = Field(default="All pipeline stages align cleanly.")


class InvestorIntelligence(BaseModel):
    """VC and institutional investor diligence assessment grounded in evidence."""
    investment_readiness: str
    competitive_moat: str
    scalability: str
    defensibility: str
    market_timing: str
    founder_execution_risk: str
    monetization_potential: str
    capital_efficiency: str
    growth_potential: str
    funding_attractiveness: str


class FounderPlaybookBrief(BaseModel):
    """Practical, capital-efficient founder execution playbook."""
    first_customer: str
    fastest_validation: str
    lowest_cost_mvp: str
    early_traction: str
    early_revenue: str
    execution_roadmap: str
    biggest_startup_risks: list[str] = Field(default_factory=list)
    highest_leverage_actions: list[str] = Field(default_factory=list)
    decision_tradeoffs: list[str] = Field(default_factory=list)


class ExecutiveDecisionSummary(BaseModel):
    """Executive decision memo synthesizing whether and how the startup should proceed."""
    verdict: str = Field(default="Proceed with Caution", description="Proceed | Proceed with Caution | Pivot / Refine Scope")
    verdict_confidence: str = Field(default="Moderate")
    should_proceed_rationale: str
    top_opportunities: list[str] = Field(default_factory=list)
    top_risks: list[str] = Field(default_factory=list)
    top_three_priorities: list[str] = Field(default_factory=list)
    immediate_next_actions: list[str] = Field(default_factory=list)
    recommended_first_milestone: str
    critical_assumptions_to_validate: list[str] = Field(default_factory=list)


class StrategicDecisionBrief(BaseModel):
    """Complete Strategic Decision Support output synthesized across all pipeline stages."""
    executive_decision: ExecutiveDecisionSummary
    prioritized_decisions: list[PrioritizedDecisionItem] = Field(default_factory=list)
    business_scorecard: list[BusinessScorecardItem] = Field(default_factory=list)
    investor_intelligence: InvestorIntelligence
    founder_intelligence: FounderPlaybookBrief
    consistency_report: ConsistencyReport = Field(default_factory=ConsistencyReport)


class GoToMarketStrategyOutput(BaseModel):
    """Strongly-typed contract for Go-To-Market Strategy Agent (16 launch components)."""
    executive_gtm_summary: GTMStrategyHighlight
    ideal_customer_profile: GTMCustomerProfile
    beachhead_market: GTMStrategyHighlight
    customer_segments: list[GTMCustomerSegment] = Field(default_factory=list)
    positioning_statement: GTMStrategyHighlight
    unique_selling_proposition: GTMStrategyHighlight
    pricing_strategy: GTMPricingStrategy
    customer_acquisition_channels: list[GTMAcquisitionChannel] = Field(default_factory=list)
    marketing_strategy: list[GTMStrategyPillar] = Field(default_factory=list)
    sales_strategy: list[GTMStrategyPillar] = Field(default_factory=list)
    launch_plan: list[GTMLaunchPhase] = Field(default_factory=list)
    first_100_customers_strategy: list[GTMFirst100Step] = Field(default_factory=list)
    growth_roadmap: list[GTMGrowthMilestone] = Field(default_factory=list)
    key_business_kpis: list[GTMKPIItem] = Field(default_factory=list)
    risks_during_launch: list[GTMLaunchRisk] = Field(default_factory=list)
    success_metrics: list[GTMSuccessMetric] = Field(default_factory=list)


class IdeaValidationResponse(BaseModel):
    """
    Schema for completed idea validation consulting dossier returned to frontend.
    Formatted similar to top-tier strategy consulting briefs (McKinsey, BCG, Deloitte).
    Contains all 16 consulting sections with full backward compatibility.
    """
    id: str = Field(..., description="Unique validation ID")
    title: str = Field(..., description="Startup idea title")
    status: str = Field(default="completed", description="Analysis execution state")
    scores: ValidationScores = Field(default_factory=ValidationScores)

    # 16 Primary Consulting Report Sections
    executive_summary: str | None = Field(default="", description="1. Executive Summary")
    startup_overview: str | None = Field(default="", description="2. Startup Overview")
    problem_statement: str | None = Field(default="", description="3. Problem Statement")
    proposed_solution: str | None = Field(default="", description="4. Proposed Solution")
    target_customers: str | None = Field(default="", description="5. Target Customers")
    industry: str | None = Field(default="", description="6. Industry")
    business_model: str | None = Field(default="", description="7. Business Model")
    market_research: str | None = Field(default="", description="8. Market Research")
    market_trends: list[str] = Field(default_factory=list, description="9. Market Trends")
    competitor_analysis: dict[str, Any] = Field(default_factory=dict, description="10. Competitor Analysis")
    swot_analysis: SWOTAnalysis = Field(default_factory=SWOTAnalysis, description="11. SWOT Analysis")
    opportunities: list[str] = Field(default_factory=list, description="12. Opportunities")
    risks: list[str] = Field(default_factory=list, description="13. Risks")
    recommendations: list[str] = Field(default_factory=list, description="14. Recommendations")
    overall_validation_score: float = Field(default=0.0, description="15. Overall Validation Score")
    final_conclusion: str = Field(default="", description="16. Final Conclusion")

    # Supporting & Backward-Compatibility Fields
    idea_overview: str | None = Field(default="", description="Alias for Startup Overview")
    market_analysis: dict[str, Any] = Field(default_factory=dict, description="Market Analysis")
    problem_solution_fit: str = Field(
        default="",
        description="Evaluation of customer pain alignment and solution defensibility",
    )
    market_potential: dict[str, Any] = Field(
        default_factory=dict,
        description="Market sizing, TAM/SAM/SOM breakdown, and growth CAGR",
    )
    competitors: list[str] = Field(
        default_factory=list,
        description="Identified competitor names",
    )
    swot: SWOTAnalysis = Field(default_factory=SWOTAnalysis)
    business_opportunities: list[str] = Field(default_factory=list, description="Alias for Opportunities")
    business_risks: list[str] = Field(default_factory=list, description="Alias for Risks")
    potential_risks: list[str] = Field(default_factory=list, description="Alias for Risks")
    growth_opportunities: list[str] = Field(default_factory=list, description="Alias for Opportunities")
    summary: str = Field(default="", description="Executive synthesis of the evaluation")
    market_sizing: dict[str, str] = Field(
        default_factory=dict,
        description="Legacy TAM, SAM, SOM mapping",
    )
    mvp_recommendations: MVPRecommendationOutput | None = Field(
        default=None,
        description="Optional Milestone 3 lean MVP feature roadmap",
    )
    gtm_strategy: GoToMarketStrategyOutput | None = Field(
        default=None,
        description="Optional Milestone 3 Go-To-Market launch strategy",
    )
    advisor_context: dict[str, Any] | None = Field(
        default=None,
        description="Optional cached dossier context used for Conversational Advisor follow-up chat",
    )
    strategic_decision: StrategicDecisionBrief | None = Field(
        default=None,
        description="Optional Strategic Decision Support brief, scorecard, and consistency audit",
    )


class MarketSearchRequest(BaseModel):
    """
    Schema for manual or automated market intelligence web searches.
    """
    query: str = Field(
        ...,
        min_length=3,
        max_length=300,
        description="Keywords or industry query to search for",
    )
    max_results: int = Field(default=5, ge=1, le=10)


class MarketSearchResultItem(BaseModel):
    """Individual web search snippet retrieved."""
    title: str
    url: str
    content: str
    score: float = 0.0


class MarketSearchResponse(BaseModel):
    """Consolidated market search results."""
    query: str
    total_results: int
    results: list[MarketSearchResultItem] = Field(default_factory=list)


# ==============================================================================
# Standardized Agent Output Schemas (Milestone 2 Architecture)
# ==============================================================================

class IdeaAgentOutput(BaseModel):
    """Standardized output schema for Idea Agent."""
    industry: str
    problem: str
    solution: str
    target_users: str
    business_model: str
    startup_name: str | None = None
    value_proposition: str | None = None


class SearchAgentOutput(BaseModel):
    """Standardized output schema for Search Agent."""
    search_results: list[dict[str, Any]] = Field(default_factory=list)
    sources: list[dict[str, str]] = Field(default_factory=list)
    urls: list[str] = Field(default_factory=list)


class MarketAgentOutput(BaseModel):
    """Standardized output schema for Market Agent."""
    industry: str
    market_size: str
    growth_rate: str
    customer_segments: list[str] = Field(default_factory=list)
    trends: list[str] = Field(default_factory=list)
    opportunities: list[str] = Field(default_factory=list)
    challenges: list[str] = Field(default_factory=list)
    target_audience: str | None = None
    demand_indicators: list[str] = Field(default_factory=list)


class CompetitorDetail(BaseModel):
    """Structured details for a single competitor."""
    name: str
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    features: list[str] = Field(default_factory=list)
    pricing: str | None = "Not available in sources"
    source_urls: list[str] = Field(default_factory=list)


class CompetitorAgentOutput(BaseModel):
    """Standardized output schema for Competitor Agent."""
    direct_competitors: list[CompetitorDetail | dict[str, Any]] = Field(default_factory=list)
    indirect_competitors: list[CompetitorDetail | dict[str, Any]] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    market_gaps: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    unique_opportunities: list[str] = Field(default_factory=list)
    comparison_summary: str | None = None


# ==============================================================================
# Milestone 3 Preparation Contracts (Output Schemas for Planned Agents)
# ==============================================================================

class SWOTRiskOutput(BaseModel):
    """Contract for SWOT & Risk Analysis Agent."""
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    opportunities: list[str] = Field(default_factory=list)
    threats: list[str] = Field(default_factory=list)
    business_risks: list[str] = Field(default_factory=list)
    technical_risks: list[str] = Field(default_factory=list)
    market_risks: list[str] = Field(default_factory=list)
    regulatory_risks: list[str] = Field(default_factory=list)
    risk_severity: dict[str, str] | str = Field(default="Moderate")
    risk_mitigation_recommendations: list[str] = Field(default_factory=list)
    overall_strategic_summary: str = Field(default="")


class AdvisorChatRequest(BaseModel):
    """Request schema for Conversational Advisor follow-up questions."""
    session_id: str = Field(..., min_length=1, max_length=120, description="Validation session or report ID")
    message: str = Field(..., min_length=1, max_length=2000, description="Founder follow-up question")
    report_context: dict[str, Any] | None = Field(
        default=None,
        description="Optional fallback report snapshot if session cache expired after restart",
    )

    @model_validator(mode="after")
    def strip_inputs(self):
        self.session_id = sanitize_untrusted_text(self.session_id) or ""
        self.message = sanitize_untrusted_text(self.message) or ""
        if not self.session_id:
            raise ValueError("session_id cannot be empty.")
        if not self.message:
            raise ValueError("message cannot be empty.")
        return self


class ConversationalAdvisorOutput(BaseModel):
    """Contract for Milestone 3 Conversational Advisor follow-up turns."""
    success: bool = Field(default=True)
    answer: str
    referenced_sections: list[str] = Field(default_factory=list)
    actionable_next_steps: list[str] = Field(default_factory=list)
    follow_up_questions: list[str] = Field(default_factory=list)
    follow_up_prompts: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def sync_follow_ups(self):
        if self.follow_up_questions and not self.follow_up_prompts:
            self.follow_up_prompts = list(self.follow_up_questions)
        elif self.follow_up_prompts and not self.follow_up_questions:
            self.follow_up_questions = list(self.follow_up_prompts)
        return self


class ReportFeedbackRequest(BaseModel):
    """Structured optional founder feedback submitted on a validation report."""
    report_id: str = Field(..., min_length=1, max_length=120, description="Validation report ID")
    helpful: bool = Field(..., description="Whether the report helped decision making")
    rating: int | None = Field(default=None, ge=1, le=5, description="Optional 1-5 quality rating")
    inaccurate_sections: list[str] = Field(
        default_factory=list,
        description="Optional report sections flagged as inaccurate or unclear",
    )
    comment: str = Field(
        default="",
        max_length=1500,
        description="Optional qualitative improvement suggestion",
    )

    @model_validator(mode="after")
    def normalize_feedback(self):
        self.report_id = sanitize_untrusted_text(self.report_id) or ""
        if not self.report_id:
            raise ValueError("report_id cannot be empty.")
        self.comment = sanitize_untrusted_text(self.comment) or ""
        self.inaccurate_sections = [
            s.strip() for s in self.inaccurate_sections if isinstance(s, str) and s.strip()
        ][:14]
        return self


class ReportFeedbackResponse(BaseModel):
    """Acknowledgment payload returned after storing report feedback."""
    success: bool = True
    feedback_id: str
    report_id: str
    helpful: bool
    recorded_at: str
    message: str = "Feedback recorded. Thank you for helping improve validation accuracy."

