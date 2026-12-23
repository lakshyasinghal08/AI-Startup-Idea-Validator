# Production Deployment & Rollback Guide (v1.2.0)

## 1. Deployment Topology

| Component | Platform | Production / Staging Endpoint | Branch | Build / Start Command |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend SPA** | Vercel | `https://ai-startup-idea-validator-zeta.vercel.app/` | `main` / `staging` | `npm install && npm run build` (`dist/`) |
| **Backend API** | Render | `https://ai-startup-idea-validator-rlfz.onrender.com` | `main` / `staging` | `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT --app-dir backend` |
| **Swagger / ReDoc** | Render | `/docs` and `/redoc` | `main` / `staging` | Auto-generated OpenAPI v3 schema |

## 2. Configuration & Verification Checklist

### Required Environment Secrets (Backend - Render)
- `ENVIRONMENT=production`
- `DEFAULT_LLM_PROVIDER=groq`
- `GROQ_MODEL=openai/gpt-oss-120b`
- `GROQ_API_KEY=<redacted>`
- `TAVILY_API_KEY=<redacted>`
- `FRONTEND_URL=https://ai-startup-idea-validator-zeta.vercel.app`
- Optional rate-limit overrides: `RATE_LIMIT_ENABLED=true`, `RATE_LIMIT_PIPELINE_PER_MINUTE=20`, `RATE_LIMIT_GENERAL_PER_MINUTE=120`

### Required Environment Variables (Frontend - Vercel)
- `VITE_API_BASE_URL=https://ai-startup-idea-validator-rlfz.onrender.com`
- `VITE_API_URL=https://ai-startup-idea-validator-rlfz.onrender.com` (verified in [`frontend/.env.production`](../frontend/.env.production))

### Verification Commands (Run Against Deployed URLs)
```bash
# 1. Verify backend health & non-sensitive readiness flags (expect HTTP 200 & version 1.2.0)
curl -i https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/

# 2. Verify CORS preflight from Vercel origin
curl -i -X OPTIONS https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/idea/validate \
  -H "Origin: https://ai-startup-idea-validator-zeta.vercel.app" \
  -H "Access-Control-Request-Method: POST"

# 3. Verify frontend SPA routing & HTTP headers
curl -I https://ai-startup-idea-validator-zeta.vercel.app/validator
```

*Note: External network checks from the sandboxed local build container are blocked by sandbox network policy; live Render/Vercel endpoint smoke checks should be run from a workstation or CI runner after deployment.*

## 3. Rollback Strategy

### Frontend Rollback (Vercel)
1. Open the Vercel project dashboard -> **Deployments**.
2. Locate the previous healthy production deployment (e.g., tag `v1.1.0` or prior commit).
3. Click **Promote to Production** (takes effect globally in < 10 seconds with zero rebuild delay), or via CLI:
   ```bash
   vercel rollback <previous-deployment-url> --yes
   ```

### Backend Rollback (Render)
1. Open Render dashboard -> **ai-startup-idea-validator-backend** -> **Events / Deploys**.
2. Trigger **Rollback to this deploy** on the last known good image (`v1.1.0` or `v1.0.0`), OR revert the release tag commit on `main`/`staging` (`git revert HEAD && git push`).
3. Verify `/api/v1/health/` returns `status: "healthy"` and verify `POST /api/v1/idea/validate` + `POST /api/v1/advisor/chat`.

### Zero-Downtime Emergency Toggles
- To disable rate limiting immediately without redeploying code, set `RATE_LIMIT_ENABLED=false` in Render Environment Settings.
- If a primary Groq model suffers upstream outage, `LLMService` automatically cascades across configured fallback models without code changes.
