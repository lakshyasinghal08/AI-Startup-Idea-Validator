# Production Monitoring & Observability Guide (v1.2.0)

This guide documents built-in operational telemetry alongside optional drop-in integrations for external monitoring in production.

## 1. Built-In Telemetry (Active in v1.2.0)
- **Health & Readiness Probe (`GET /api/v1/health/`):** Returns `status: "healthy"`, `version: "1.2.0"`, UTC `timestamp`, and non-sensitive `checks: {api, llm_configured, search_configured}` booleans.
- **Correlation Request IDs:** Every incoming HTTP request reads or generates `X-Request-ID` (`req_<12-hex>`), binds it via `contextvars.ContextVar` inside [`logging.py`](../backend/app/core/logging.py) so every orchestrator, agent, and service log entry prints `[req_...]`, and echoes `X-Request-ID` + `X-Response-Time-Ms` response headers.
- **Debug/Info Log Separation:** `/health` probes log at `DEBUG` level to keep production stdout clean, whereas API requests log method, path, status code, and latency at `INFO` level.
- **Meaningful Client Error Envelopes:** Predictable HTTP status envelopes (`400` configuration missing, `422` schema/validation bounds, `429` rate limit + `Retry-After`, `502` upstream search failure).

---

## 2. Optional Production Monitoring Integrations

### A. UptimeRobot (Zero-Cost External Uptime & Cold-Start Mitigation)
1. Create an **HTTP(s) Monitor** targeting:
   `https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/`
2. Set interval to `5 minutes` and enable Keyword Check (`"status":"healthy"`).
3. Add a secondary monitor for the Vercel frontend root `https://ai-startup-idea-validator-zeta.vercel.app/`.

### B. Sentry (Real-Time Exception & Performance Tracing)
- **Backend (`fastapi`):** Install `sentry-sdk[fastapi]` and initialize inside [`backend/app/main.py`](../backend/app/main.py) before `create_application()` only when `SENTRY_DSN` is present:
  ```python
  if os.getenv("SENTRY_DSN"):
      sentry_sdk.init(dsn=os.getenv("SENTRY_DSN"), traces_sample_rate=0.1, send_default_pii=False)
  ```
- **Frontend (`react`):** Install `@sentry/react` cleanly in [`frontend/src/main.jsx`](../frontend/src/main.jsx) gated on `import.meta.env.VITE_SENTRY_DSN` with an ErrorBoundary wrapper.

### C. Better Stack / Logtail (Centralized Log Search by `X-Request-ID`)
- Render stdout captures `%(asctime)s [%(levelname)s] [%(request_id)s] [%(name)s:%(lineno)d]: %(message)s`.
- Connect Render's HTTP Log Stream or Better Stack syslog endpoint to filter slow runs or errors by `req_<hex>` across all 7 pipeline stages.

### D. Grafana + Prometheus / OpenTelemetry (Metrics Dashboards)
- Add `prometheus-fastapi-instrumentator` (`Instrumentator().instrument(app).expose(app)`) or OpenTelemetry OTLP exporter to visualize per-route latency (`p50`/`p95`), HTTP `429` rate-limit counts, and Groq fallback rates inside Grafana.
