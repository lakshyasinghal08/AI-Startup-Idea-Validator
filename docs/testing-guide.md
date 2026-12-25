# Testing & Quality Assurance Guide

**Last Verified Local Baseline:** `144` pytest cases passing, `ruff` `0` errors, `pyright` `0` errors, Vite production build clean, and Chrome CDP E2E passing with `0` unexpected console/page errors.

---

## 1. Test Layers & Suites

| Layer | Suite / Tool | Scope Covered |
| :--- | :--- | :--- |
| **Unit & Agent Contract Tests** | `test_idea_agent.py`, `test_market_agent.py`, `test_competitor_agent.py`, `test_swot_agent.py`, `test_mvp_agent.py`, `test_gtm_agent.py`, `test_advisor.py` | Input validation (`TypeError`/`ValueError`), JSON parsing/coercion, prompt placeholders, fallback logic, and mock LLM/Tavily error propagation. |
| **Orchestration & Decision Engine** | `test_orchestrator.py`, `test_decision_support_suite.py`, `test_m44_prompt_and_decision_optimization.py` | Sequential 7-stage execution, fault isolation on non-critical stages, 20-industry `DecisionEngine` scorecard/consistency checks, 6-domain search filtering/ranking, and 7-factor Verdict calibration. |
| **API, Security & Report QA** | `test_health.py`, `test_feedback_and_transparency.py`, `test_security_and_observability.py`, `test_milestone4_report_quality.py`, `test_qa_end_to_end_and_failures.py` | Full HTTP journey (`/health`, `/idea/validate`, `/idea/{id}`, `/advisor/chat`, `/feedback/`), rate-limit `429`, HTTP security headers, `X-Request-ID`, symbols/oversized/empty `422` guards, `502`/`400`/`500` failures, and 5-domain dossier compilation. |
| **Multi-Domain AI Quality** | `test_ai_evaluation_suite.py` | Anti-hallucination filters (`select_diverse_evidence`, `filter_competitor_entries`, `deduplicate_across_buckets`) across 10 startup industries. |
| **Frontend Build & Export Tests** | `npm --prefix frontend run build`, `verify_exports_5domains.mjs` | Vite production bundling + vendor/route code splitting, Markdown table generation across 5 domains & 7.5KB stress report (`0` `[object Object]` leaks). |
| **Browser E2E & Accessibility** | `frontend/tests/e2e.spec.mjs` (`playwright.config.mjs`), Chrome CDP verification | Landing SEO/OG/Twitter/Favicon meta, validation errors, 502 Failure -> Retry recovery, Transparency Drawer, WCAG (`1 <h1>`, `<main>`, ARIA tabs, `ArrowRight`), Scorecard, Roadmap, Advisor, Feedback, Markdown Toast, Print Cover, Desktop/Tablet (`768x1024`)/Mobile (`390x844`) zero overflow. |

---

## 2. Running All Verification Checks

### Backend Checks (`backend/`)
```powershell
# Style & import sorting check
.\backend\.venv\Scripts\ruff.exe check backend

# Static type checking (strict pyright)
.\backend\.venv\Scripts\pyright.exe backend

# Complete pytest suite (rate limiter isolated via tests/conftest.py)
.\backend\.venv\Scripts\pytest.exe backend\tests -v
```

### Frontend & Cross-Browser Checks (`frontend/`)
```powershell
# Production Vite bundle check
npm --prefix frontend run build

# Playwright multi-browser suite (requires @playwright/test + browser binaries; runs in GitHub Actions)
npx --prefix frontend playwright test
```

---

## 3. Continuous Integration Pipelines
- **[`.github/workflows/backend.yml`](../.github/workflows/backend.yml):** Runs `python -m compileall app tests`, `ruff check .`, and `pytest -v --durations=10` on pushes and PRs to `main` / `staging`.
- **[`.github/workflows/frontend.yml`](../.github/workflows/frontend.yml):** Runs `npm ci` + `npm run build`, followed by `e2e-cross-browser` installing Chromium, Firefox, and WebKit and running `npx playwright test` across Desktop Chrome, Firefox, Safari/WebKit, and Mobile Pixel 7 (`390x844`).
