"""
Security & Rate Limiting Utilities
===================================
Purpose:
    Provides prompt-injection / control-character sanitization, thread-safe
    in-memory sliding-window IP rate limiting, and defensive HTTP security
    response headers without modifying core multi-agent business logic.
"""

import re
import threading
import time
from collections import defaultdict, deque

# Control characters excluding tab (\x09), newline (\x0a), carriage return (\x0d)
_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# Known raw LLM special token / delimiter wrappers that should be stripped from untrusted inputs
_PROMPT_DELIM_RE = re.compile(
    r"(?:<\|im_start\|>|<\|im_end\|>|<\|endoftext\|>|<<SYS>>|<</SYS>>|\[INST\]|\[/INST\])",
    flags=re.IGNORECASE,
)


def sanitize_untrusted_text(value: str | None) -> str | None:
    """
    Strip dangerous ASCII control bytes and raw chat-template control delimiters
    from untrusted user strings while preserving ordinary punctuation and prose.
    """
    if value is None:
        return None
    cleaned = _CONTROL_CHARS_RE.sub("", str(value))
    cleaned = _PROMPT_DELIM_RE.sub(" ", cleaned)
    return cleaned.strip()


class InMemoryRateLimiter:
    """
    Thread-safe sliding-window per-key rate limiter backed by bounded deques.
    Suitable for single-instance ASGI workers (Render free/starter tier).
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str, limit: int, window_seconds: int = 60) -> tuple[bool, int]:
        """
        Record an access attempt for `key` if allowed and return
        `(allowed, retry_after_seconds)`.
        """
        if limit <= 0:
            return True, 0

        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            entries = self._buckets[key]
            while entries and entries[0] <= cutoff:
                entries.popleft()

            if len(entries) >= limit:
                oldest = entries[0]
                retry_after = max(1, int(window_seconds - (now - oldest)) + 1)
                return False, retry_after

            entries.append(now)
            return True, 0

    def reset(self) -> None:
        """Clear all recorded rate-limit windows (primarily for deterministic tests)."""
        with self._lock:
            self._buckets.clear()
