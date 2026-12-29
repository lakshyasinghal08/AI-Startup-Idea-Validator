"""
Prompt Specialization & 6-Step Tavily Transformation Verification Suite
====================================================================
Verifies:
- Minimal shared GLOBAL_CORE_RULES layer (no monolithic shared role across agents)
- All 10+ specialized prompts present with distinct personas and all 11 required spec headers
- Strict domain boundary isolation (e.g., Decision Engine forbids live research)
- IdeaAgent.evaluate() and LLMService.synthesize_consulting_report() use centralized specialized prompts
- transform_tavily_evidence emits 6-step Finding -> Interpretation -> Business Meaning -> Recommendation -> Evidence -> Confidence
"""

from unittest.mock import MagicMock

from app.agents.idea_agent import IdeaAgent
from app.prompt import (
    AGENT_PROMPT_REGISTRY,
    COMPETITOR_ANALYSIS_PROMPT,
    CONVERSATIONAL_ADVISOR_PROMPT,
    DECISION_ENGINE_PROMPT,
    GLOBAL_CORE_RULES,
    GTM_STRATEGY_PROMPT,
    IDEA_ANALYSIS_PROMPT,
    IDEA_EVALUATION_PROMPT,
    MARKET_ANALYSIS_PROMPT,
    MASTER_SYSTEM_ROLE,
    MVP_RECOMMENDATION_PROMPT,
    REPORT_GENERATION_PROMPT,
    SEARCH_AGENT_PROMPT,
    SWOT_RISK_ANALYSIS_PROMPT,
)
from app.services.llm_service import LLMService
from app.utils.validation import transform_tavily_evidence

REQUIRED_SPEC_HEADERS = [
    "Purpose:",
    "Responsibilities:",
    "Inputs:",
    "Expected Outputs:",
    "Reasoning Framework:",
    "Evidence Rules:",
    "Business Rules:",
    "Failure Handling:",
    "Confidence Rules:",
    "Formatting Rules:",
    "Tone of Voice:",
]


def test_minimal_global_rules_and_all_dedicated_agent_prompts_exist():
    """Verify minimal shared guardrails plus 10+ dedicated specialized agent prompts."""
    assert MASTER_SYSTEM_ROLE == GLOBAL_CORE_RULES
    assert len(GLOBAL_CORE_RULES.splitlines()) <= 10
    assert "Never hallucinate" in GLOBAL_CORE_RULES
    assert "Never fabricate data" in GLOBAL_CORE_RULES
    assert "Evidence -> Analysis -> Reasoning -> Recommendation -> Risk -> Confidence" in GLOBAL_CORE_RULES

    expected_keys = {
        "idea_analysis",
        "idea_evaluation",
        "search_agent",
        "market_analysis",
        "competitor_analysis",
        "swot_analysis",
        "mvp_recommendation",
        "gtm_strategy",
        "decision_engine",
        "report_generation",
        "conversational_advisor",
    }
    assert set(AGENT_PROMPT_REGISTRY.keys()) == expected_keys

    seen_personas: set[str] = set()
    for name, entry in AGENT_PROMPT_REGISTRY.items():
        prompt_text = entry["prompt"]
        persona = entry["persona"]
        assert persona not in seen_personas, f"Duplicate persona across agents: {persona}"
        seen_personas.add(persona)
        for header in REQUIRED_SPEC_HEADERS:
            assert header in prompt_text, f"Prompt '{name}' missing spec header '{header}'"


def test_agent_prompts_enforce_exclusive_domain_boundaries():
    """Verify each specialized prompt isolates its own domain and excludes neighboring scopes."""
    assert "without evaluating profitability" in IDEA_ANALYSIS_PROMPT
    assert "prior to live web research" in IDEA_EVALUATION_PROMPT
    assert "Never evaluate SWOT, MVP features, or GTM channels" in SEARCH_AGENT_PROMPT
    assert "Focus strictly on markets, demand, trends, TAM/SAM" in MARKET_ANALYSIS_PROMPT
    assert "Focus strictly on competitive landscape, differentiation" in COMPETITOR_ANALYSIS_PROMPT
    assert "Only produce SWOT reasoning, categorized risks" in SWOT_RISK_ANALYSIS_PROMPT
    assert "Focus strictly on v1 engineering scope" in MVP_RECOMMENDATION_PROMPT
    assert "Focus strictly on buyer acquisition" in GTM_STRATEGY_PROMPT
    assert "Never perform new market research or call web search" in DECISION_ENGINE_PROMPT
    assert "What should the founder do next?" in REPORT_GENERATION_PROMPT
    assert "CACHE-ONLY EVIDENCE" in CONVERSATIONAL_ADVISOR_PROMPT


def test_tavily_six_step_intelligence_structure():
    """Verify transform_tavily_evidence emits Finding -> Interpretation -> Business Meaning -> Recommendation -> Evidence -> Confidence."""
    results = transform_tavily_evidence(
        [
            {
                "title": "Clinic Intake Benchmark Report",
                "url": "https://clinictech.org/pricing",
                "content": "Independent clinics spend $199/mo on digital intake software.",
            },
            {
                "title": "Outpatient Growth Forecast",
                "url": "https://healthmarket.io/cagr",
                "content": "Outpatient triage software grows at 15% CAGR globally.",
            },
        ],
        industry="Healthcare SaaS",
        problem_hint="Pre-visit symptom intake automation",
    )
    assert len(results) == 2
    for item in results:
        for key in ("finding", "interpretation", "business_meaning", "recommendation", "evidence", "confidence"):
            assert key in item and str(item[key]).strip()
        assert item["confidence"] == "Moderate"


def test_idea_evaluate_and_llm_report_use_centralized_prompts():
    """Verify IdeaAgent.evaluate and LLMService.synthesize_consulting_report inject centralized prompts."""
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = {
        "problem_solution_fit": "Solves weekly manual clinic intake bottleneck.",
        "feasibility_score": 82,
        "uniqueness_score": 78,
        "problem_clarity_score": 86,
        "market_potential_score": 84,
        "solution_defensibility_score": 74,
        "strengths": ["Fast onboarding"],
        "weaknesses": ["Unvalidated $149/mo willingness-to-pay"],
        "recommendations": ["Interview 10 clinic managers before coding"],
    }
    agent = IdeaAgent(service=mock_llm)
    agent.evaluate({"startup_name": "ClinicTriage AI", "problem": "Paper intake"})
    called_sys = mock_llm.generate_structured_json_sync.call_args.kwargs["system_prompt"]
    assert called_sys == IDEA_EVALUATION_PROMPT

    svc = LLMService(provider="groq")
    svc.groq_key = "gsk_test_dummy_key_123456"
    svc.generate_structured_json_sync = MagicMock(return_value={"executive_summary": "Ready"})  # type: ignore[method-assign]
    svc.synthesize_consulting_report({"startup_name": "ClinicTriage AI"}, [])
    assert svc.generate_structured_json_sync.call_args.args[0] == REPORT_GENERATION_PROMPT
