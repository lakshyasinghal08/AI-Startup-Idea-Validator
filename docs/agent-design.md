# Multi-Agent System Design Specification

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Program:** Infosys Springboard Virtual Internship 7.0 — Milestone 2
**Scope:** Milestone 2 Agent Pipeline and Future System Architecture

---

## 1. Overview

The **AI Startup Idea Validator** uses specialized AI agents with strict boundaries and single responsibilities. Instead of a monolithic prompt, each agent operates over typed data schemas, ensuring verifiable data lineage, prompt isolation, and deterministic execution.

---

## 2. Milestone 2 Active Agent Pipeline

```mermaid
graph TD
    RawInput["Founder Input (Raw Startup Idea)"] --> Route["/api/v1/idea/validate Route"]
    
    subgraph ActiveAgents ["Milestone 1 Active Agents"]
        Route --> IdeaAgent["1. Idea Agent"]
        IdeaAgent --> LLMService["LLM Service (Groq / Gemini)"]
        LLMService --> ExtractedModel["Structured Idea Attributes"]
        
        ExtractedModel --> SearchAgent["2. Search Agent"]
        SearchAgent --> QueryGen["Targeted Market Query Generator"]
        QueryGen --> TavilyService["Tavily Search Service"]
        TavilyService --> LiveResults["Live Market Intelligence Snippets"]
    end

    subgraph Milestone2Agents ["Milestone 2 Active Agents"]
        LiveResults --> MarketAgent["Market Agent (TAM/SAM/SOM Sizing)"]
        LiveResults --> CompetitorAgent["Competitor Intelligence Agent"]
        MarketAgent --> SWOTAgent["SWOT Analysis Agent"]
        CompetitorAgent --> SWOTAgent
        SWOTAgent --> ReportAgent["Report Agent (16-Section Dossier)"]
    end
```

---

## 3. Milestone 1 Core Agents & Services

### 3.1 Idea Agent (`app/agents/idea_agent.py`)
* **Core Responsibility**: Deconstructs raw, unstructured founder idea text into structured, standardized venture attributes.
* **LLM Engine**: Powered by `LLMService` (Groq LPU inference with fallback to Google Gemini).
* **Input**: Unstructured string (e.g. `"I want to build an AI platform that helps students prepare for interviews"`).
* **Output Schema**:
  ```json
  {
    "startup_name": "Working title or brand name",
    "industry": "Primary industry vertical (e.g. EdTech & Career Services)",
    "problem_statement": "Core pain point identified",
    "proposed_solution": "Description of the automated solution",
    "target_customers": "Primary demographic or enterprise segment",
    "business_model": "Monetization structure (e.g. B2C Freemium / B2B SaaS)",
    "value_proposition": "Core differentiator and value proposition"
  }
  ```
* **Error Behavior**: If no valid API key is configured (`GROQ_API_KEY` or `GEMINI_API_KEY`), the agent halts execution and returns a descriptive HTTP 400 error. It strictly forbids returning placeholder or fabricated mock data.

### 3.2 Search Agent (`app/agents/search_agent.py`)
* **Core Responsibility**: Transforms extracted startup attributes into targeted, multi-angle search queries and retrieves real-world market intelligence via Tavily.
* **Search Engine**: Direct integration with Tavily AI Search API (`https://api.tavily.com/search`).
* **Query Generation Strategy**:
  Generates 5 distinct search vectors based on extracted context:
  1. `"{startup_name}" {industry} {problem} market trends industry developments`
  2. `"{startup_name}" {industry} {problem} market demand growth opportunities`
  3. `"{startup_name}" {industry} {problem} competitors competing products alternative solutions`
  4. `"{startup_name}" {industry} {problem} customer problems pain points unmet needs`
  5. `"{startup_name}" {industry} {problem} industry gaps emerging opportunities`
* **Output**:
  Deduplicated list of real-world search items:
  ```json
  {
    "title": "Article or Competitor Headline",
    "url": "https://source-url.com",
    "content": "Pre-cleaned, high-signal contextual snippet from the live web",
    "score": 0.89
  }
  ```
* **Error Behavior**: When `TAVILY_API_KEY` is missing or invalid, the agent halts and surfaces an immediate HTTP 400 error. It does not generate synthetic or fake search results.

---

## 4. Foundation Services

### 4.1 LLM Service (`app/services/llm_service.py`)
* Provides unified execution across foundation models:
  * **Groq Cloud** (`llama-3.3-70b-versatile`, `qwen/qwen3.8-27b`, `openai/gpt-oss-120b`).
  * **Google Gemini** (`gemini-2.0-flash` / `gemini-1.5-flash`).
* Guarantees strict JSON schema formatting.
* Strictly rejects unauthenticated requests with `LLMConfigurationError`.

### 4.2 Tavily Service (`app/services/tavily_service.py`)
* Connects to the official Tavily REST API with configurable search depth (`basic` or `advanced`).
* Validates URL syntax and filters out low-relevance results.
* Strictly rejects unauthenticated requests with `TavilyConfigurationError`.

---

## 5. Milestone 2 Agent Responsibilities

These agents operate downstream of the Milestone 1 idea extraction and Tavily search stages:

### 5.1 Market Agent (`market_agent.py`)
* **Milestone 2 Responsibility**: Analyze the supplied Tavily snippets for market sizing, growth, trends, demand signals, and customer segments. Extract quantitative TAM/SAM/SOM and CAGR figures only when a source quote supports them; otherwise return explicit unavailable values.
* **Evidence Handling**: Retain only supplied source URLs, require exact snippet quotes for evidence-backed findings, and label idea-derived analysis as inference. Market demand scores remain unavailable unless a transparent scoring methodology is introduced.

### 5.2 Competitor Agent (`competitor_agent.py`)
* **Responsibility**: Mapping competitor landscape, categorizing direct vs. indirect competitors, identifying incumbent vulnerabilities, and scoring competitive moats.

### 5.3 SWOT Agent (`swot_agent.py`)
* **Responsibility**: Synthesizing a 4-quadrant SWOT matrix (Strengths, Weaknesses, Opportunities, Threats) by cross-referencing internal idea feasibility against live market threats.

### 5.4 Report Agent (`report_agent.py`)
* **Responsibility**: Aggregating multi-agent findings into a 16-section management consulting brief.

### 5.5 Go-To-Market Strategy Agent (`go_to_market_agent.py`)
* **Responsibility**: Produces a startup-specific positioning, qualitative pricing, channel, acquisition, and first-customer strategy from upstream agent findings.
* **Interface**: `GoToMarketAgent.execute(extracted_idea, market_data=None, competitor_data=None, swot_data=None, mvp_data=None)`. The optional findings allow the orchestration layer to integrate the agent without changing its existing pipeline.
* **Output**: A `GoToMarketStrategyOutput`-validated dictionary containing positioning, UVP, pricing tiers, prioritized channels, acquisition and retention recommendations, a phased first-customer plan, roadmap, risks/assumptions, and supporting evidence.
* **Evidence handling**: Only market findings marked `evidence_backed` may be reported as evidence-backed, and their URL/quote pair is checked against the supplied MarketAgent output. Competitor output citations remain upstream-agent findings, not independently verified research. Missing analyses are disclosed rather than replaced with invented data.
* **Testing**: The agent accepts an injected `LLMService`-compatible object, allowing tests to mock structured JSON generation without external API calls.
