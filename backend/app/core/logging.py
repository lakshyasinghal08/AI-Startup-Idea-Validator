"""
Structured Logging Configuration
================================
Purpose:
    Configures standardized logging format, handlers, and log levels
    across the entire application lifecycle.

Milestone Notes:
    - Milestone 1: Standard console logger with timestamp and level formatting.
    - Future Milestones: Integrate JSON log formatters for centralized monitoring
      (e.g., Datadog, CloudWatch, or Render Log Streams).
"""

import logging
import sys
from contextvars import ContextVar

from app.core.config import settings

# Request correlation ID bound per HTTP request/task for end-to-end log tracing
request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")


class RequestIdFilter(logging.Filter):
    """Inject active correlation `request_id` into every emitted log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get("-")
        return True


def setup_logging() -> logging.Logger:
    """
    Initializes and returns the root application logger.
    """
    logger = logging.getLogger("startup_validator")

    # Avoid duplicate handlers if reloaded
    if not logger.handlers:
        log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
        logger.setLevel(log_level)

        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] [%(request_id)s] [%(name)s:%(lineno)d]: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        console_handler.addFilter(RequestIdFilter())
        logger.addHandler(console_handler)

    return logger


logger = setup_logging()

if __name__ == "__main__":
    logger.info("Structured Logger Module Loaded and Initialized Successfully!")
