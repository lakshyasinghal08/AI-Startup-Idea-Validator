
from app.agents.swot_agent import SWOTAgent

def test_swot_agent_returns_all_four_categories():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={
            "startup_name": "PrepAI",
            "industry": "Education",
            "target_customers": "College Students",
            "business_model": "Freemium",
        },
        market_data={},
        competitor_data={},
    )

    assert set(result.keys()) == {
        "strengths",
        "weaknesses",
        "opportunities",
        "threats",
    }

def test_swot_agent_returns_three_points_per_category():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={"startup_name": "PrepAI"},
        market_data={},
        competitor_data={},
    )

    for category in ["strengths", "weaknesses", "opportunities", "threats"]:
        assert len(result[category]) == 3

def test_swot_agent_uses_startup_details():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={
            "startup_name": "PrepAI",
            "industry": "Education",
            "target_customers": "College Students",
            "business_model": "Freemium",
        },
        market_data={},
        competitor_data={},
    )

    assert any("College Students" in point for point in result["strengths"])
    assert any("Freemium" in point for point in result["strengths"])
    assert any("Education" in point for point in result["opportunities"])

def test_swot_agent_uses_default_values():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={},
        market_data={},
        competitor_data={},
    )

    assert any("Target users" in point for point in result["strengths"])
    assert any("SaaS Subscription" in point for point in result["strengths"])
    assert any("Technology" in point for point in result["opportunities"])

def test_swot_agent_handles_empty_market_and_competitor_data():
    agent = SWOTAgent()

    result = agent.execute(
        extracted_idea={"startup_name": "Test Startup"},
        market_data={},
        competitor_data={},
    )

    assert isinstance(result, dict)
    assert all(isinstance(points, list) for points in result.values())

def test_swot_agent_accepts_custom_service():
    class DummyLLMService:
        pass

    service = DummyLLMService()
    agent = SWOTAgent(service=service)

    assert agent.llm_service is service