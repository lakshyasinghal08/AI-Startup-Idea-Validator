"""
Conversational Advisor Agent
============================
Purpose:
    Answers founder follow-up questions grounded strictly in the cached
    validation context (Startup Idea, Market, Competitor, SWOT, MVP, and GTM)
    plus prior conversation turns. Never re-runs upstream research agents.
"""

import json
import os
import sys
import time
from typing import Any

# Ensure backend root directory is in sys.path
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_dir = os.path.abspath(os.path.join(_current_dir, "../.."))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from app.core.logging import logger
from app.prompt import CONVERSATIONAL_ADVISOR_PROMPT
from app.schemas.idea_schema import ConversationalAdvisorOutput
from app.services.llm_service import LLMService, llm_service


class AdvisorAgent:
    """
    Agent responsible for conversational Q&A over a completed startup
    validation dossier without re-triggering web search or analysis stages.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

    @staticmethod
    def _clean_unique_list(raw_items: Any, max_items: int = 6) -> list[str]:
        """Normalize scalar/list outputs into deduplicated non-empty strings."""
        if isinstance(raw_items, str) and raw_items.strip():
            candidates = [raw_items.strip()]
        elif isinstance(raw_items, list):
            candidates = [str(item).strip() for item in raw_items if str(item).strip()]
        else:
            candidates = []

        seen: set[str] = set()
        cleaned: list[str] = []
        for item in candidates:
            norm = item.lower()
            if norm not in seen:
                seen.add(norm)
                cleaned.append(item)
            if len(cleaned) >= max_items:
                break
        return cleaned

    def execute(
        self,
        question: str,
        advisor_context: dict[str, Any],
        conversation_history: list[dict[str, str]] | None = None,
        session_id: str = "default",
    ) -> ConversationalAdvisorOutput:
        """
        Answer a founder follow-up question from cached PipelineContext + report data.
        """
        if not isinstance(question, str):
            raise TypeError("question must be a string.")
        cleaned_question = question.strip()
        if not cleaned_question:
            raise ValueError("question cannot be empty.")

        if not isinstance(advisor_context, dict):
            raise TypeError("advisor_context must be a dictionary.")
        if not advisor_context:
            raise ValueError("advisor_context must be a non-empty dictionary.")

        start_time = time.perf_counter()
        logger.info("[AdvisorAgent] Started answering question for session '%s'", session_id)

        recent_history = (conversation_history or [])[-10:]
        user_prompt = f"""Answer the founder's question using ONLY the cached validation report context below.

CACHED VALIDATION CONTEXT:
{json.dumps(advisor_context, indent=2, ensure_ascii=False)}

CONVERSATION HISTORY:
{json.dumps(recent_history, indent=2, ensure_ascii=False)}

FOUNDER QUESTION:
{cleaned_question}
"""

        logger.info("[AdvisorAgent] Generating advisor response for session '%s'", session_id)
        result = self.llm_service.generate_structured_json_sync(
            system_prompt=CONVERSATIONAL_ADVISOR_PROMPT,
            user_prompt=user_prompt,
            temperature=0.3,
        )

        if not isinstance(result, dict):
            raise TypeError("Advisor response returned an invalid format from LLM.")
        if not result:
            raise ValueError("Advisor returned an empty response.")

        answer = str(result.get("answer") or result.get("response") or "").strip()
        if not answer:
            raise ValueError("Advisor response is missing the answer field.")

        follow_ups = self._clean_unique_list(
            result.get("follow_up_questions") or result.get("follow_up_prompts"),
            max_items=4,
        )
        output = ConversationalAdvisorOutput(
            success=True,
            answer=answer,
            referenced_sections=self._clean_unique_list(result.get("referenced_sections"), max_items=6),
            actionable_next_steps=self._clean_unique_list(result.get("actionable_next_steps"), max_items=5),
            follow_up_questions=follow_ups,
            follow_up_prompts=follow_ups,
        )

        duration = round(time.perf_counter() - start_time, 3)
        logger.info("[AdvisorAgent] Completed for session '%s' (duration=%.2fs)", session_id, duration)
        return output


# Singleton instance
advisor_agent = AdvisorAgent()
