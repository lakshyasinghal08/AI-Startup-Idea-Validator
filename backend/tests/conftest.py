"""Shared pytest fixtures ensuring deterministic per-test rate-limiter isolation."""

import pytest

from app.main import app


@pytest.fixture(autouse=True)
def _reset_rate_limiter_between_tests():
    """Clear in-memory rate-limit counters around each test to avoid cross-test 429 bleed."""
    app.state.rate_limiter.reset()
    yield
    app.state.rate_limiter.reset()
