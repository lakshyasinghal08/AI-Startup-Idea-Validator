"""Manual smoke test script for LLMService completion and structured JSON generation.

Run manually with real API credentials configured in `.env`:
    python backend/tests/manual/test_llm_manual.py
"""

import asyncio
import os
import sys

# Ensure backend directory is in sys.path regardless of invocation working directory
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.services.llm_service import LLMService


async def main() -> None:
    """Execute manual completion and structured JSON checks against the configured provider."""
    llm = LLMService()

    # Test normal text generation
    response = await llm.generate_completion(
        system_prompt="You are a startup mentor.",
        user_prompt="Evaluate this idea in 3 sentences: AI platform for local farmers.",
    )

    print("\nTEXT RESPONSE:")
    print(response)

    # Test JSON generation
    json_response = await llm.generate_structured_json(
        system_prompt="You are a startup idea evaluator.",
        user_prompt=(
            "Evaluate an AI platform for local farmers. "
            "Return JSON with idea_summary, feasibility_score, "
            "strengths, and weaknesses."
        ),
    )

    print("\nJSON RESPONSE:")
    print(json_response)


if __name__ == "__main__":
    asyncio.run(main())
