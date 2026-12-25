"""
Report Feedback Service
=======================
Purpose:
    Thread-safe, storage-extensible service collecting optional user feedback
    (helpful/not helpful, inaccurate sections, improvement suggestions) on
    generated validation dossiers without affecting existing API contracts.
"""

import threading
from collections import OrderedDict
from datetime import UTC, datetime
from typing import Any, Protocol

from app.core.logging import logger
from app.schemas.idea_schema import ReportFeedbackRequest, ReportFeedbackResponse
from app.utils.helpers import generate_short_id


class FeedbackRepository(Protocol):
    """Storage abstraction enabling drop-in SQLAlchemy/PostgreSQL backing in Milestone 5."""

    def save(self, record: dict[str, Any]) -> None: ...
    def list_for_report(self, report_id: str) -> list[dict[str, Any]]: ...


class InMemoryFeedbackRepository:
    """Bounded thread-safe in-memory feedback repository."""

    def __init__(self, max_entries: int = 500):
        self._max_entries = max_entries
        self._lock = threading.RLock()
        self._entries: OrderedDict[str, dict[str, Any]] = OrderedDict()

    def save(self, record: dict[str, Any]) -> None:
        fid = str(record["feedback_id"])
        with self._lock:
            self._entries[fid] = dict(record)
            self._entries.move_to_end(fid)
            while len(self._entries) > self._max_entries:
                self._entries.popitem(last=False)

    def list_for_report(self, report_id: str) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(item) for item in self._entries.values() if item.get("report_id") == report_id]


class FeedbackService:
    """Coordinates validation feedback capture and summary analytics."""

    def __init__(self, repository: FeedbackRepository | None = None):
        self._repo = repository or InMemoryFeedbackRepository()

    def submit_feedback(self, payload: ReportFeedbackRequest) -> ReportFeedbackResponse:
        """Persist validated user feedback for a generated report."""
        feedback_id = generate_short_id(prefix="fb")
        recorded_at = datetime.now(UTC).isoformat()
        record = {
            "feedback_id": feedback_id,
            "report_id": payload.report_id,
            "helpful": payload.helpful,
            "rating": payload.rating,
            "inaccurate_sections": list(payload.inaccurate_sections),
            "comment": payload.comment,
            "recorded_at": recorded_at,
        }
        self._repo.save(record)
        logger.info(
            "[FeedbackService] Recorded %s feedback '%s' for report '%s' (flagged=%s)",
            "helpful" if payload.helpful else "needs_improvement",
            feedback_id,
            payload.report_id,
            len(payload.inaccurate_sections),
        )
        return ReportFeedbackResponse(
            success=True,
            feedback_id=feedback_id,
            report_id=payload.report_id,
            helpful=payload.helpful,
            recorded_at=recorded_at,
        )

    def get_feedback_for_report(self, report_id: str) -> list[dict[str, Any]]:
        """Retrieve recorded feedback entries for a specific report_id."""
        clean_id = (report_id or "").strip()
        if not clean_id:
            return []
        return self._repo.list_for_report(clean_id)


feedback_service = FeedbackService()
