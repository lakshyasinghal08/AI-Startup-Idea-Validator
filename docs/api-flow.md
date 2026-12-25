# API Contract & Protocol Reference (v1.2.0)

## 1. Base URL, Versioning & Middleware Behavior

- **Primary Prefix:** `/api/v1` (all routers also mounted at root `/` as backward-compatible aliases).
- **CORS:** Configured origins (`FRONTEND_URL`, localhost `5173`/`3000`, `https://ai-startup-idea-validator-zeta.vercel.app`) plus regex `https://.*\.vercel\.app`. Allowed methods: `GET`, `POST`, `DELETE`, `OPTIONS`. Exposes `X-Request-ID` and `X-Response-Time-Ms`.
- **Observability & Security Headers (Attached to Every Response):**
  - `X-Request-ID`: Echoes valid client `[A-Za-z0-9._-]{4,64}` header or generates `req_<12-hex>`.
  - `X-Response-Time-Ms`: Total request processing duration in milliseconds.
  - `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`.
- **Rate Limiting (`RATE_LIMIT_ENABLED=true`, bypassed in `ENVIRONMENT=test`):**
  - `20 req / 60s` per client IP for `/idea/validate` & `/advisor/chat`; `120 req / 60s` for general endpoints -> returns `429 Too Many Requests` with `Retry-After`.

---

## 2. Endpoint Summary

| Method | Endpoint (+ Alias) | Purpose | Success Code |
| :--- | :--- | :--- | :---: |
| `GET` | `/api/v1/health/` (`/health/`) | Service liveness & non-sensitive LLM/Tavily readiness flags | `200` |
| `POST` | `/api/v1/idea/validate` (`/idea/validate`) | Run full 7-stage pipeline + `DecisionEngine` + `ReportAgent` & cache Advisor session | `200` |
| `GET` | `/api/v1/idea/{idea_id}` (`/idea/{idea_id}`) | Retrieve cached validation dossier (`200` sample fallback for unknown non-`not_found` IDs; `404` on `not_found`) | `200` |
| `POST` | `/api/v1/search/market` (`/search/market`) | Direct live Tavily search query | `200` |
| `POST` | `/api/v1/advisor/chat` (`/advisor/chat`) | Follow-up strategic Q&A over cached `PipelineContext` (supports `report_context` fallback) | `200` |
| `GET` | `/api/v1/advisor/session/{session_id}` | Inspect cached advisor session existence & message history | `200` |
| `DELETE` | `/api/v1/advisor/session/{session_id}` | Clear advisor chat history while retaining cached dossier context | `200` |
| `POST` | `/api/v1/feedback/` (`/feedback/`) | Store optional founder report feedback, rating (1–5), and flagged sections | `201` |
| `GET` | `/api/v1/feedback/{report_id}` (`/feedback/{report_id}`) | Retrieve recorded feedback items for a report ID | `200` |

---

## 3. Sequence Diagram

```mermaid
sequenceDiagram
    autonumber
    actor Founder
    participant UI as React SPA
    participant MW as Security & Request-ID Middleware
    participant Orch as ValidationOrchestrator
    participant Agents as Idea -> Search -> Market -> Comp -> SWOT -> MVP -> GTM
    participant DE as DecisionEngine & ReportAgent
    participant Cache as AdvisorService / Report Cache
    participant FB as FeedbackService

    Founder->>UI: Submit startup idea
    UI->>MW: POST /api/v1/idea/validate
    MW->>Orch: Bind X-Request-ID, check rate limit
    Orch->>Agents: Execute 7 stages via PipelineContext
    Agents-->>DE: Market, Competitor, SWOT, MVP, GTM
    DE->>Cache: Compile verdict-aligned report & store session
    Cache-->>UI: 200 OK ApiResponse[IdeaValidationResponse] (+ X-Request-ID)

    Founder->>UI: Ask strategic follow-up
    UI->>Cache: POST /api/v1/advisor/chat { session_id, message }
    Cache-->>UI: 200 OK ConversationalAdvisorOutput (0 Tavily calls)

    Founder->>UI: Submit rating / section flag
    UI->>FB: POST /api/v1/feedback/ { report_id, helpful, ... }
    FB-->>UI: 201 Created ReportFeedbackResponse
```

---

## 4. Detailed Endpoint Contracts

### 4.1 `GET /api/v1/health/`
**Response (`200 OK`):**
```json
{
  "status": "healthy",
  "app_name": "AI-Startup-Idea-Validator",
  "environment": "production",
  "version": "1.2.0",
  "timestamp": "2026-12-25T04:30:00+00:00",
  "checks": {
    "api": "up",
    "llm_configured": true,
    "search_configured": true
  }
}
```

### 4.2 `POST /api/v1/idea/validate`
- **Validation Rules (`IdeaCreateRequest`):** `idea` / `description` / `problem_statement` / `solution` / `additional_info` bounded at `max_length=5000`; stripped of ASCII control chars and prompt delimiter tokens (`sanitize_untrusted_text`); must contain at least `5` alphanumeric characters or return `422`.
- **Request:**
```json
{
  "idea": "An AI pre-visit patient symptom intake platform for independent clinics priced at $149/clinic/mo."
}
```
- **Response (`200 OK`):** `ApiResponse[IdeaValidationResponse]` wrapping `success`, `message`, `errors: null`, and `data` containing `id`, `title`, `scores`, `executive_summary`, `startup_overview`, `problem_statement`, `proposed_solution`, `target_customers`, `market_research`, `market_trends`, `market_analysis` (with `source_urls`, `evidence_confidence`, `evidence_note`, `missing_evidence`, `uncertainty_note`), `competitor_analysis`, `swot_analysis`, `opportunities`, `risks`, `recommendations`, `mvp_recommendations`, `gtm_strategy`, `strategic_decision`, `advisor_context`, and `final_conclusion`.

### 4.3 `POST /api/v1/advisor/chat`
- **Request (`AdvisorChatRequest`):** `session_id` (`1..120` chars), `message` (`1..2000` chars), optional `report_context` dict fallback.
- **Response (`200 OK` — `ConversationalAdvisorOutput`):** `success`, `answer`, `referenced_sections`, `actionable_next_steps`, `follow_up_questions` (synced with `follow_up_prompts`).

### 4.4 `POST /api/v1/feedback/` & `GET /api/v1/feedback/{report_id}`
- **POST Request (`ReportFeedbackRequest`):**
```json
{
  "report_id": "idea_e3f89a1b",
  "helpful": true,
  "rating": 5,
  "inaccurate_sections": ["Market Analysis"],
  "comment": "Verify local clinic SAM estimate."
}
```
- **POST Response (`201 Created`):** `{"success": true, "feedback_id": "fb_a1b2c3d4", "report_id": "idea_e3f89a1b", "helpful": true, "recorded_at": "...", "message": "Feedback recorded. Thank you for helping improve validation accuracy."}`
- **GET Response (`200 OK`):** `{"success": true, "report_id": "idea_e3f89a1b", "count": 1, "items": [...]}`

---

## 5. Standard Error Responses

- **HTTP `400 Bad Request` / `404 Not Found` / `500 Internal Server Error` / `502 Bad Gateway`** (`http_exception_handler` in `main.py`):
```json
{
  "error": "GROQ_API_KEY not configured."
}
```
- **HTTP `422 Unprocessable Entity` (Pydantic Request Validation Failure):**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body"],
      "msg": "Value error, Please provide at least 5 alphanumeric characters describing your startup idea."
    }
  ]
}
```
- **HTTP `429 Too Many Requests` (Sliding-Window Rate Limit):**
```json
{
  "error": "Too many requests. Please wait before retrying."
}
```
*(Returned with `Retry-After: <seconds>` header and `X-Request-ID`.)*
