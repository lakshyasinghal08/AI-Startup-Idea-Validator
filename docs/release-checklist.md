# Production Release Checklist (v1.2.0)

Use this checklist before tagging a release or deploying `staging` / `main`.

## 1. Environment & Configuration Verification
- [ ] `GROQ_API_KEY` and `TAVILY_API_KEY` are configured in hosting secrets (Render) and **never committed** to Git.
- [ ] `FRONTEND_URL` and CORS `allow_origins` match the production Vercel URL (`https://ai-startup-idea-validator-zeta.vercel.app`).
- [ ] `VITE_API_BASE_URL` on Vercel targets the live Render backend (`https://ai-startup-idea-validator-rlfz.onrender.com`).
- [ ] Version strings align across `backend/app/main.py` (`1.2.0`), `backend/app/api/routes/health.py` (`1.2.0`), and `CHANGELOG.md`.

## 2. Backend Quality, Security & Observability Gates
- [ ] `ruff check backend` reports `All checks passed!`.
- [ ] `pyright backend` reports `0 errors`.
- [ ] `pytest backend/tests -v` passes with zero failures/skips (`122` tests).
- [ ] Health check (`GET /api/v1/health/`) returns `status: healthy`, `version: 1.2.0`, and `checks.llm_configured` / `checks.search_configured`.
- [ ] Responses emit `X-Request-ID`, `X-Response-Time-Ms`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and enforce `429` throttling when `RATE_LIMIT_ENABLED=true`.
- [ ] Oversized payloads (`>5000` chars) return HTTP `422` cleanly.

## 3. Frontend & Accessibility Gates
- [ ] `npm --prefix frontend run build` succeeds cleanly with route/vendor code splitting (`react-vendor`, `ui-icons`, lazy pages).
- [ ] SEO & OpenGraph metadata tags present in `frontend/index.html`.
- [ ] End-to-end UX verification passes across Chromium/Chrome and Edge with zero console/page errors:
  - Landing -> Sample Idea guidance -> Loading sequence -> 14-section report -> AI Transparency drawer -> Keyboard (`ArrowRight`) tab switching -> Conversational Advisor -> Feedback bar submission -> Markdown export -> Mobile (`390x844`) zero horizontal overflow.
- [ ] CI Playwright workflow runs Chromium, Firefox, WebKit, and Mobile Pixel 7 suites.

## 4. Documentation & Release Readiness
- [ ] `README.md` matches the live architecture, API endpoints, environment variables, and screenshots (`docs/screenshots/`).
- [ ] `CHANGELOG.md` documents all `[1.1.0]` additions, fixes, and verification scope honestly.
- [ ] `CONTRIBUTING.md` documents contributor setup and validation commands.
- [ ] Known limitations and missing-evidence behavior are clearly documented.
