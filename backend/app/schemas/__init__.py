"""
Schemas Module
==============
Pydantic v2 data transfer objects (DTOs) and validation contracts.
"""

from app.schemas.idea_schema import (
    IdeaCreateRequest,
    IdeaValidationResponse,
    MarketSearchRequest,
    MarketSearchResponse,
)
from app.schemas.response_schema import ApiResponse, ErrorDetail
from app.schemas.go_to_market_schema import GoToMarketStrategyOutput

__all__ = [
    "ApiResponse",
    "ErrorDetail",
    "GoToMarketStrategyOutput",
    "IdeaCreateRequest",
    "IdeaValidationResponse",
    "MarketSearchRequest",
    "MarketSearchResponse",
]
