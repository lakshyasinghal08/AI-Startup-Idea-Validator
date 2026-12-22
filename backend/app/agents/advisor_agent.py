"""
Conversational Advisor Agent
============================
Purpose:
    Answers founder follow-up questions grounded strictly in the cached
    validation context (Startup Idea, Market, Competitor, SWOT, MVP, and GTM)
    plus prior conversation turns. Never re-runs upstream research agents.
"""

import json
import time
from typing import Any

from app.core.logging import logger
from app.prompt import CONVERSATIONAL_ADVISOR_PROMPT
from app.schemas.idea_schema import ConversationalAdvisorOutput
from app.services.llm_service import LLMService, llm_service
from app.utils.helpers import clean_unique_strings


class AdvisorAgent:
    """
    Agent responsible for conversational Q&A over a completed startup
    validation dossier without re-triggering web search or analysis stages.
    """

    def __init__(self, service: LLMService | None = None):
        self.llm_service = service or llm_service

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

        recent_history = (conversation_history or [])[-8:]
        user_prompt = (
            "Answer the founder's question concisely using ONLY the cached validation report context below. "
            "Do NOT repeat whole report sections verbatim; synthesize decision-focused advice grounded in real figures/names present.\n\n"
            f"CACHED VALIDATION CONTEXT:\n{json.dumps(advisor_context, separators=(',', ':'), ensure_ascii=False)}\n\n"
            f"CONVERSATION HISTORY:\n{json.dumps(recent_history, separators=(',', ':'), ensure_ascii=False)}\n\n"
            f"FOUNDER QUESTION:\n{cleaned_question}"
        )

        logger.info("[AdvisorAgent] Generating advisor response for session '%s'", session_id)
        result = self.llm_service.generate_structured_json_sync(
            system_prompt=CONVERSATIONAL_ADVISOR_PROMPT,
            user_prompt=user_prompt,
            temperature=0.3,
            max_tokens=1500,
        )

        if not isinstance(result, dict):
            raise TypeError("Advisor response returned an invalid format from LLM.")
        if not result:
            raise ValueError("Advisor returned an empty response.")

        raw_answer = result.get("answer") or result.get("response")
        if isinstance(raw_answer, dict):
            raw_answer = (
                raw_answer.get("summary")
                or raw_answer.get("text")
                or raw_answer.get("answer")
                or json.dumps(raw_answer, ensure_ascii=False)
            )
        elif isinstance(raw_answer, list):
            raw_answer = "\n".join(str(item).strip() for item in raw_answer if str(item).strip())
        answer = str(raw_answer or "").strip()
        if not answer:
            raise ValueError("Advisor response is missing the answer field.")

        canonical_sections = {
            "startup idea": "Startup Idea",
            "search results": "Search Results",
            "market analysis": "Market Analysis",
            "competitor analysis": "Competitor Analysis",
            "swot analysis": "SWOT Analysis",
            "swot": "SWOT Analysis",
            "mvp recommendations": "MVP Recommendations",
            "mvp roadmap": "MVP Recommendations",
            "mvp": "MVP Recommendations",
            "go-to-market strategy": "Go-To-Market Strategy",
            "go-to-market": "Go-To-Market Strategy",
            "gtm": "Go-To-Market Strategy",
        }
        raw_sections = clean_unique_strings(result.get("referenced_sections"), max_items=6)
        normalized_sections = clean_unique_strings(
            [canonical_sections.get(sec.lower(), sec) for sec in raw_sections],
            max_items=6,
        )

        follow_ups = clean_unique_strings(
            result.get("follow_up_questions") or result.get("follow_up_prompts"),
            max_items=4,
        )
        output = ConversationalAdvisorOutput(
            success=True,
            answer=answer,
            referenced_sections=normalized_sections,
            actionable_next_steps=clean_unique_strings(result.get("actionable_next_steps"), max_items=5),
            follow_up_questions=follow_ups,
            follow_up_prompts=follow_ups,
        )

        duration = round(time.perf_counter() - start_time, 3)
        logger.info("[AdvisorAgent] Completed for session '%s' (duration=%.2fs)", session_id, duration)
        return output


# Singleton instance
advisor_agent = AdvisorAgent()
