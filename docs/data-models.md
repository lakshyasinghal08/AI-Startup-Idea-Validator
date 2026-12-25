# Data Models & Schema Specification

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Program:** Infosys Springboard Virtual Internship 7.0 — Milestones 1–3  
**Scope:** Request/Response Schemas, Agent Outputs, MVP, GTM & Conversational Advisor Contracts  

---

## 1. Overview

This document specifies the data models, Pydantic v2 request/response contracts, and schema validations implemented across Milestones 1–3 of the **AI Startup Idea Validator**.

### Strategic Database Decision (Milestone 1)
* **Zero Database Overhead**: In Milestone 1, the system does NOT use PostgreSQL or any external database.
* **In-Memory & Pure HTTP Processing**: All request validation, attribute extraction, and search result aggregation operate strictly in-memory using strongly typed **Pydantic v2** models.
* **Future Migration Ready**: The schema definitions are decoupled and structured to map directly to relational database tables in future development phases.

---

## 2. Milestone 1 Core Data Models

```mermaid
classDiagram
    class IdeaCreateRequest {
        +Optional[str] idea
        +Optional[str] title
        +Optional[str] description
        +Optional[str] target_market
        +Optional[str] target_audience
        +Optional[str] estimated_budget
        +Optional[str] monetization_model
    }

    class ExtractedIdeaModel {
        +str startup_name
        +str industry
        +str problem_statement
        +str proposed_solution
        +str target_customers
        +str business_model
        +str value_proposition
    }

    class MarketSearchRequest {
        +str query
        +int max_results
    }

    class MarketSearchResultItem {
        +str title
        +str url
        +str content
        +float score
    }

    class MarketSearchResponse {
        +str query
        +int total_results
        +List[MarketSearchResultItem] results
    }

    IdeaCreateRequest ..> ExtractedIdeaModel : Extracted by IdeaAgent
    ExtractedIdeaModel ..> MarketSearchRequest : Generates queries for SearchAgent
    MarketSearchRequest --> MarketSearchResponse : Returned by Tavily
    MarketSearchResponse *-- MarketSearchResultItem : Contains items
```

---

## 3. Schema Definitions

### 3.1 Startup Idea Models (`app/schemas/idea_schema.py`)

#### A. Submission Request Model (`IdeaCreateRequest`)
Represents the incoming founder payload. Supports both single-text submission (e.g. natural language idea description) and structured fields:
```python
class IdeaCreateRequest(BaseModel):
    idea: Optional[str] = Field(
        default=None,
        description="Raw natural language startup idea description",
        max_length=5000,
    )
    title: Optional[str] = Field(
        default=None,
        max_length=150,
        description="Optional startup title or name",
    )
    description: Optional[str] = Field(
        default=None,
        max_length=5000,
        description="Detailed startup description",
    )
    target_market: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Target industry sector",
    )
    target_audience: Optional[str] = Field(
        default=None,
        max_length=100,
        description="Intended customer profile",
    )
    estimated_budget: Optional[str] = Field(
        default=None,
        max_length=50,
        description="Initial budget range",
    )
    monetization_model: Optional[str] = Field(
        default=None,
        max_length=50,
        description="Revenue / business model",
    )
```

#### B. Extracted Idea Model (`ExtractedIdeaModel`)
The structured output produced by `IdeaAgent` via the LLM:
* `startup_name` (str): Working brand or project name.
* `industry` (str): Primary industry categorization.
* `problem_statement` (str): Core pain point identified.
* `proposed_solution` (str): Technical or operational solution.
* `target_customers` (str): Specific user persona or demographic.
* `business_model` (str): Commercial monetization strategy.
* `value_proposition` (str): Unique selling proposition (USP).

---

### 3.2 Search Result Models (`app/schemas/idea_schema.py`)

#### A. Market Search Request (`MarketSearchRequest`)
Accepts query parameters for targeted web intelligence:
```python
class MarketSearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=2,
        max_length=500,
        description="Search query string",
    )
    max_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of search results to retrieve",
    )
```

#### B. Search Result Item Model (`MarketSearchResultItem`)
Represents an individual real-world market intelligence result from Tavily:
```python
class MarketSearchResultItem(BaseModel):
    title: str = Field(..., description="Title of the search result")
    url: str = Field(..., description="Verified HTTP/HTTPS URL")
    content: str = Field(..., description="Contextual snippet extracted from the web page")
    score: float = Field(default=0.0, ge=0.0, le=1.0, description="Relevance confidence score")
```

#### C. Market Search Response (`MarketSearchResponse`)
Encapsulates aggregated search intelligence:
```python
class MarketSearchResponse(BaseModel):
    query: str = Field(..., description="Original search query executed")
    total_results: int = Field(..., description="Count of returned results")
    results: List[MarketSearchResultItem] = Field(default_factory=list)
```

---

## 4. Standard API Envelope (`app/schemas/response_schema.py`)

All API responses adhere to a consistent enterprise response envelope:
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully",
  "errors": null
}
```
In the event of a configuration or validation error, the API returns:
```json
{
  "error": "GROQ_API_KEY not configured."
}
```

---

## 5. Milestone 3 Schemas & Milestone 4–5 Roadmap

Implemented in Milestone 3 (`backend/app/schemas/idea_schema.py`):
* **`SWOTRiskOutput`:** 4-quadrant SWOT arrays paired with `business_risks`, `technical_risks`, `market_risks`, `regulatory_risks`, `risk_severity`, `risk_mitigation_recommendations`, and `overall_strategic_summary`.
* **`MVPRecommendationOutput`:** `core_value_proposition`, MoSCoW feature lists (`must_have_features`, `should_have_features`, `could_have_features`, `wont_have_features`), `recommended_development_priority`, `suggested_tech_stack`, `estimated_mvp_timeline`, `validation_metrics`, and `success_criteria`.
* **`GoToMarketStrategyOutput`:** 16 strongly typed launch sections (`executive_gtm_summary`, `ideal_customer_profile`, `beachhead_market`, `customer_segments`, `positioning_statement`, `unique_selling_proposition`, `pricing_strategy`, `customer_acquisition_channels`, `marketing_strategy`, `sales_strategy`, `launch_plan`, `first_100_customers_strategy`, `growth_roadmap`, `key_business_kpis`, `risks_during_launch`, `success_metrics`).
* **`AdvisorChatRequest` & `ConversationalAdvisorOutput`:** Request (`session_id`, `message`, optional `report_context`) and response (`success`, `answer`, `referenced_sections`, `actionable_next_steps`, `follow_up_questions`, `follow_up_prompts`) for cached session Q&A.
* **`IdeaValidationResponse`:** Includes backward-compatible Milestone 1–2 fields plus optional `mvp_recommendations`, `gtm_strategy`, `strategic_decision`, and `advisor_context`.

---

## 6. Milestone 4 Schemas & Security Constraints

Added in Milestone 4 (`backend/app/schemas/idea_schema.py`):
* **Input Hardening (`IdeaCreateRequest`):** `max_length=5000` on `idea`, `description`, `problem_statement`, `solution`, `additional_info`; `max_length=300` on `monetization_model` & `estimated_budget`; `sanitize_untrusted_text()` stripping control bytes/LLM delimiters; minimum `5` alphanumeric characters enforced.
* **`StrategicDecisionBrief` (`DecisionEngine`):** Bundles `ExecutiveDecisionSummary` (`verdict`, `verdict_confidence`, `should_proceed_rationale`, priorities, critical assumptions), `list[PrioritizedDecisionItem]`, `list[BusinessScorecardItem]` (11 dimensions with `tier_level` `1..5`), `InvestorIntelligence`, `FounderPlaybookBrief`, and `ConsistencyReport` (`conflicts_detected`, `issues`).
* **`ReportFeedbackRequest` & `ReportFeedbackResponse`:** Captures optional `report_id`, `helpful`, `rating` (`1..5`), `inaccurate_sections` (`<= 14`), and `comment` (`max_length=1500`) recorded in `InMemoryFeedbackRepository`.

Planned for Milestone 5:
1. **Persistent Database Entities (PostgreSQL via SQLAlchemy 2.0):** `StartupIdeaEntity`, `SearchResultCacheEntity`, `ValidationReportEntity`, and `FeedbackRepository` SQL backing.
2. **User Authentication & Workspaces:** OAuth2 JWT accounts and persistent saved report history.
