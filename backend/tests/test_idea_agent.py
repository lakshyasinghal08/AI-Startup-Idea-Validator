"""Unit and manual verification tests for IdeaAgent."""

import asyncio
import os
import sys
from unittest.mock import MagicMock

import pytest

# Ensure backend directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, ".."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.agents.idea_agent import IdeaAgent

MOCK_EXTRACTED_IDEA = {
    "startup_name": "AgriSense AI",
    "industry": "AgriTech",
    "problem_statement": "Small farmers lack real-time crop disease diagnosis and yield forecasts.",
    "proposed_solution": "Mobile AI assistant providing crop recommendations and price insights.",
    "target_customers": "Small and medium-scale farmers in India",
    "business_model": "Freemium B2C Subscription",
    "value_proposition": "Actionable crop intelligence directly on low-bandwidth smartphones.",
}

MOCK_EVALUATION = {
    "problem_solution_fit": "Strong alignment with recurring crop management pain points.",
    "feasibility_score": 82,
    "uniqueness_score": 78,
    "problem_clarity_score": 86,
    "market_potential_score": 88,
    "solution_defensibility_score": 76,
    "strengths": ["Clear rural mobile utility", "High market urgency"],
    "weaknesses": ["Requires vernacular localization"],
    "recommendations": ["Pilot with regional agricultural cooperatives"],
}


def test_extract_idea_returns_structured_dict():
    mock_llm = MagicMock()
    mock_llm.extract_startup_details.return_value = MOCK_EXTRACTED_IDEA

    agent = IdeaAgent(service=mock_llm)
    result = agent.extract_idea("AI platform helping local farmers choose crops and predict yields.")

    assert result["startup_name"] == "AgriSense AI"
    assert result["industry"] == "AgriTech"
    mock_llm.extract_startup_details.assert_called_once()


def test_extract_idea_invalid_response_raises_type_error():
    mock_llm = MagicMock()
    mock_llm.extract_startup_details.return_value = "invalid-non-dict"

    agent = IdeaAgent(service=mock_llm)
    with pytest.raises(TypeError, match="invalid response"):
        agent.extract_idea("AI platform for farmers")


def test_evaluate_returns_scores_and_feedback():
    mock_llm = MagicMock()
    mock_llm.generate_structured_json_sync.return_value = MOCK_EVALUATION

    agent = IdeaAgent(service=mock_llm)
    result = agent.evaluate(MOCK_EXTRACTED_IDEA)

    assert result["feasibility_score"] == 82.0
    assert result["market_potential_score"] == 88.0
    assert "strengths" in result
    assert "weaknesses" in result
    assert "recommendations" in result


def test_execute_sync_merges_explicit_user_fields():
    mock_llm = MagicMock()
    mock_llm.extract_startup_details.return_value = MOCK_EXTRACTED_IDEA
    mock_llm.generate_structured_json_sync.return_value = MOCK_EVALUATION

    agent = IdeaAgent(service=mock_llm)
    result = agent.execute_sync(
        {
            "title": "AI Platform for Local Farmers",
            "description": "An AI platform helping farmers detect crop diseases and predict yields.",
            "target_market": "AgriTech India",
        }
    )

    assert result["title"] == "AI Platform for Local Farmers"
    assert result["industry"] == "AgriTech India"
    assert result["feasibility_score"] == 82.0


async def main() -> None:
    """Manual live execution runner preserved from original standalone script."""
    agent = IdeaAgent()

    idea_data = {
        "title": "AI Platform for Local Farmers",
        "description": (
            "An AI platform that helps farmers choose crops, "
            "detect crop diseases, predict yields, and understand market prices."
        ),
        "target_market": "Small and medium-scale farmers in India",
    }

    result = await agent.execute(idea_data)

    print("\n===== IDEA VALIDATION RESULT =====")
    for key, value in result.items():
        print(f"\n{key}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
