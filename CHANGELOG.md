# Changelog

All notable changes to the **AI-Based Startup Idea Validator with Market Analysis Assistance** are documented in this file.

## [1.2.0] - 2026-12-23 (Public Release, Security Hardening, Observability & Showcase)

### Added
- **Security Hardening ([`security.py`](backend/app/core/security.py), [`main.py`](backend/app/main.py), [`idea_schema.py`](backend/app/schemas/idea_schema.py)):**
  - Enforced `max_length=5000` bounds on free-text startup narrative inputs and `max_length=300` on monetization/budget fields.
  - Added `sanitize_untrusted_text()` stripping ASCII control characters and raw LLM delimiter wrappers (`<|im_start|>`, `<<SYS>>`, `[INST]`).
  - Implemented thread-safe sliding-window `InMemoryRateLimiter` enforcing `429 Too Many Requests` + `Retry-After` outside test mode.
  - Added defensive HTTP headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `Permissions-Policy`) and tightened CORS HTTP methods (`GET`, `POST`, `DELETE`, `OPTIONS`).
- **Operational Observability ([`logging.py`](backend/app/core/logging.py), [`main.py`](backend/app/main.py), [`health.py`](backend/app/api/routes/health.py)):**
  - Added per-request correlation IDs (`X-Request-ID` + `ContextVar` `RequestIdFilter`) propagated automatically across all orchestrator and agent logs, plus `X-Response-Time-Ms` response headers and debug/info separation for `/health` polling.
  - Enhanced `/api/v1/health/` readiness output (`version: 1.2.0`) with non-sensitive `checks: {api, llm_configured, search_configured}` flags.
- **Portfolio, Demo & Audit Packages (`docs/assets/`, `docs/`):**
  - Generated [`project-banner.png`](docs/assets/project-banner.png), [`social-preview.png`](docs/assets/social-preview.png) (`1280x640`), [`demo-walkthrough.gif`](docs/assets/demo-walkthrough.gif), and [`architecture-overview.pdf`](docs/assets/architecture-overview.pdf).
  - Authored [`security-and-observability-audit.md`](docs/security-and-observability-audit.md), [`deployment-and-rollback-guide.md`](docs/deployment-and-rollback-guide.md), [`demo-and-mentor-package.md`](docs/demo-and-mentor-package.md), and [`portfolio-showcase.md`](docs/portfolio-showcase.md).
- **CI Alignment ([`backend.yml`](.github/workflows/backend.yml)):** Added `ruff check .` alongside syntax and `pytest` verification.
- **Milestone 4 Completion (M4.1 – M4.5):**
  - **M4.1 Report Agent Consistency:** Integrated `StrategicDecisionEngine` verdicts/conflicts into `ReportAgent`, deduplicated opportunities/risks, and mapped `"Limited"`/`"Low"` sparse-evidence caveats.
  - **M4.2 Downloadable Report & Export UX:** Formatted Markdown Competitor & Business Scorecard tables, added clickable links, prevented `[object Object]` serialization leaks, upgraded `@media print` A4/table styling and v1.2 PDF cover header, and added export status confirmation/retry UI.
  - **M4.3 E2E QA & Guardrails:** Added `InMemoryRateLimiter` pytest isolation (`tests/conftest.py`), double-submit `inFlightRef` lock, symbols-only 422 guard, and 5-domain/failure-recovery tests (`test_qa_end_to_end_and_failures.py`).
  - **M4.4 Prompt, Query & Verdict Optimization:** Added 6-step reasoning chain, trimmed duplicate `competitors` schema tokens in `COMPETITOR_ANALYSIS_PROMPT`, blocked job-board spam domains, sorted snippets by score, and added Contradiction Rule #7 + 7-factor Verdict calibration.
  - **M4.5 Engineering Knowledge Base:** Updated [`architecture.md`](docs/architecture.md), [`agent-design.md`](docs/agent-design.md), [`api-flow.md`](docs/api-flow.md), [`data-models.md`](docs/data-models.md), [`prompt-and-ai-guide.md`](docs/prompt-and-ai-guide.md), [`decision-engine-guide.md`](docs/decision-engine-guide.md), [`testing-guide.md`](docs/testing-guide.md), and [`remaining-online-validation.md`](docs/remaining-online-validation.md).

## [1.1.0] - 2026-12-23 (Production Readiness, AI Transparency & UX Release)

### Added
- **Strategic Decision Engine & 14-Section Report (`decision_engine.py`, `ReportView.jsx`, `StrategicVisuals.jsx`)**: Unified 14-section consulting dossier featuring an 11-dimension qualitative Business Scorecard, Cross-Agent Consistency Audit, Ranked Priority Action Plan, 7-30-90 Day Execution Roadmap, and Investor/Founder Lens.
- **AI Transparency & Evidence Drawer (`report_agent.py`, `StrategicVisuals.jsx`)**: Collapsible **Sources, Confidence & Missing Evidence** panel inside Executive Summary exposing retrieved `source_urls`, confidence rationale (`evidence_note`), `missing_evidence` gaps, and `critical_assumptions_to_validate`.
- **Optional Report Feedback Loop (`feedback.py`, `feedback_service.py`, `ReportFeedbackBar.jsx`, `ideaApi.js`)**: Additive `POST /api/v1/feedback/` (`201 Created`) and `GET /api/v1/feedback/{report_id}` endpoints backed by a thread-safe `FeedbackRepository` abstraction plus non-intrusive `Helpful?` / `Needs Improvement?`, section flagging, and comment UI.
- **Frontend Performance & SEO (`vite.config.js`, `App.jsx`, `index.html`)**: Route-level code splitting via `React.lazy` + `<Suspense>`, Rollup vendor chunking (`react-vendor`, `ui-icons`), preview `/api` proxy support, and OpenGraph / `theme-color` metadata tags.
- **WCAG Keyboard Navigation & Cross-Browser E2E (`ReportView.jsx`, `playwright.config.mjs`, `e2e.spec.mjs`, `.github/workflows/frontend.yml`)**: Full `ArrowLeft`/`ArrowRight`/`Home`/`End` keyboard tab switching, `aria-controls` / `role="tabpanel"` semantics, and multi-browser Playwright CI configuration (`chromium`, `firefox`, `webkit`, `mobile-chrome`).
- **Release & Contributor Documentation (`README.md`, `CONTRIBUTING.md`, `docs/release-checklist.md`, `docs/screenshots/`)**: Updated installation, API examples, visual screenshots, troubleshooting FAQ, contributor workflow, and production release checklist.

### Changed
- **Advisor Strategic Decision Framing (`prompt.py`, `AdvisorPanel.jsx`)**: Upgraded `CONVERSATIONAL_ADVISOR_PROMPT` and starter prompt chips to focus on Decision Trade-Offs, Alternative Strategies, Risks & Failure Modes, and Validation Questions founders should run next.
- **Service Versioning (`main.py`, `health.py`)**: Bumped API service version to `1.1.0`.

---

## [1.0.0] - 2026-12-20 (Release v1.0)

### Added
- **Multi-Agent Orchestrator & Shared Context (`ValidationOrchestrator`, `PipelineContext`)**: Sequential execution across Idea Extraction, Live Tavily Search, Market Sizing, Competitor Analysis, SWOT & Risk Analysis, MVP Feature Recommendation, and Go-To-Market Strategy (`POST /api/v1/idea/validate`).
- **SWOT & Risk Analysis Agent (`SWOTAgent`)**: Evidence-grounded 4-quadrant matrix plus categorized business, technical, market, and regulatory risks with mitigations.
- **MVP Feature Recommendation Agent (`MVPRecommendationAgent`) + UI (`MVPSection.jsx`)**: MoSCoW feature prioritization, development phases, pragmatic tech stack, timeline, and pilot validation metrics.
- **Go-To-Market Strategy Agent (`GoToMarketStrategyAgent`) + UI (`GoToMarketSection.jsx`)**: 16-section early-stage launch playbook covering ICP, beachhead wedge, pricing tiers, acquisition channels, launch plan, and First 100 Customers roadmap.
- **Conversational Advisor (`AdvisorService`, `AdvisorAgent`, `/api/v1/advisor/*`, `AdvisorPanel.jsx`)**: Interactive multi-turn follow-up Q&A grounded strictly in cached `PipelineContext` without re-running Tavily or upstream agents, including session history inspection/clearing (`GET`/`DELETE /api/v1/advisor/session/{session_id}`) and client `report_context` fallback.
- **Executive Dashboard & Export Suite**: Interactive dashboard cards, sticky section navigation (`ReportNavigation.jsx`), 8-stage pipeline banner (`PipelineProgressBanner.jsx`), dark/light Advisor styling parity, and full Copy, Markdown, Print, and Print-to-PDF exports (`exportReport.js`).

### Fixed (Mentor Review & RC1 Hardening)
- **Cached Report Lookup on `GET /api/v1/idea/{idea_id}`**: Populated a bounded in-memory report cache (`OrderedDict`, max 200 reports) so retrieving a freshly validated report ID returns the actual generated dossier instead of a static placeholder, while retaining sample ID compatibility.
- **Token Budget & JSON Truncation Resilience**: Bounded upstream context payloads across `helpers.py`, `competitor_agent.py`, `gtm_agent.py`, `advisor_service.py`, and `GTM_STRATEGY_PROMPT` to stay within Groq `8,000 TPM` caps, and added stack-aware `_close_truncated_json` recovery in `LLMService`.
- **Client Timeout Safety**: Increased Axios request timeout in `frontend/src/api/client.js` to `240s` to accommodate full 7-stage live orchestration pipelines cleanly.
- **Evidence-Grounded Report Synthesis & Resilience**: Updated `ReportAgent` to propagate real `MarketAgent` trends, compute dynamic evidence-grounded validation scores, and normalize dict-wrapped `market_gap` / `indirect_competitors`; hardened `MarketAgent` demand score/indicator parsing and added `MVPRecommendationAgent` effort sorting + 5-item `Must Have` scope guardrails.
- **Groq Rate-Limit Cascade & Advisor Completeness**: Added instant `429` cascade + 2-pass `retry-after` backoff (`LLMService`), right-sized per-stage `max_tokens`, preserved rich assistant metadata in `AdvisorService` session history, hydrated sessions on `GET /api/v1/idea/{idea_id}` and `AdvisorPanel.jsx` mount, aligned `AdvisorPanel` to light-theme styling (`darkMode: 'class'`), added an **Ask Advisor** jump button + **Retry** flow, and included Advisor session context in Markdown exports (`exportReport.js`).
- **Print/PDF Chat History Clipping**: Added `.print-expand` under `@media print` in `frontend/src/styles/index.css` so full Advisor transcripts print cleanly without `460px` scroll truncation.
- **Schema & Code Hygiene**: Exposed `advisor_context` on `IdeaValidationResponse`, removed unused `genai_types` import in `llm_service.py`, eliminated redundant `sys.path` boilerplate in `backend/app/`, fixed strict Pyright & Ruff lint rules (`pyproject.toml`, `test_market_agent.py`, `test_mvp_agent.py`), and resolved trailing whitespace/EOF newline lint issues.

### Verification
- `pytest -v`: 78 passed, 0 failed across unit, orchestrator, schema, and route integration suites.
- `ruff check backend` (and inside `backend/`) and `pyright backend`: 0 errors.
- `npm --prefix frontend run build`: Clean Vite production bundle build.
- Cross-industry live E2E verification (`AI SaaS / EdTech`, `Healthcare`, `FinTech`, `CleanTech / Mobility`) verified end-to-end with Conversational Advisor.
