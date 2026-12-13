# Staging Deployment Guide for AI Startup Idea Validator

## Overview
This repository contains a **React 19 + Vite** frontend and a **FastAPI** backend. The staging environment is deployed on:
- **Frontend:** Vercel (branch `staging`)
- **Backend:** Render (branch `staging`)

The guide below details the exact configuration required for each platform, the environment variables that must be set, and how the two services connect.

---
### 1. Vercel (Frontend) Configuration
| Setting | Value |
|---|---|
| **Repository** | `lakshyasinghal08/AI-Startup-Idea-Validator` |
| **Branch** | `staging` |
| **Root Directory** | `frontend` |
| **Build Command** | `npm install && npm run build` |
| **Output Directory** | `dist` |
| **Framework Preset** | React (Vite) – Vercel auto‑detects |
| **Environment Variable** | `VITE_API_BASE_URL` – URL of the Render backend (`https://ai-startup-idea-validator-rlfz.onrender.com/api/v1`) |

#### Steps
1. In Vercel, create a new project and link it to the GitHub repository.
2. In **Project Settings → General**, set **Root Directory** to `frontend`.
3. Under **Environment Variables**, add `VITE_API_BASE_URL` with the Render URL (no trailing slash).
4. Deploy – Vercel will run the build command and serve the static files from the `dist` folder.

---
### 2. Render (Backend) Configuration
| Setting | Value |
|---|---|
| **Repository** | `lakshyasinghal08/AI-Startup-Idea-Validator` |
| **Branch** | `staging` |
| **Root Directory** | `backend` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT` |
| **Environment Variables** | See **Required Environment Variables** section |

#### Required Environment Variables (Render)
- `DEFAULT_LLM_PROVIDER` – Active primary provider (`groq`)
- `GROQ_MODEL` – Primary Groq model (`openai/gpt-oss-120b`)
- `GROQ_API_KEY` – Groq API key (**Required** for default provider)
- `TAVILY_API_KEY` – Tavily web-search API key (**Required**)
- `GEMINI_API_KEY` – Google Gemini API key (optional fallback)
- `OPENAI_API_KEY` – OpenAI API key (optional fallback)
- `FRONTEND_URL` – Full Vercel URL (`https://ai-startup-idea-validator-zeta.vercel.app`)
- `ENVIRONMENT=production`

> **Note:** Render automatically injects `$PORT`. Do **not** set `PORT` manually.

#### Steps
1. In Render, create a **New Web Service** linked to the GitHub repository.
2. Choose **Python** as the environment and point the **Root Directory** to `backend`.
3. Set the **Build Command** and **Start Command** as shown above.
4. Add all required environment variables (secrets).
5. Deploy – Render will install dependencies, run the health check, and expose the API at `https://<service>.onrender.com/api/v1`.

---
### 3. Required Environment Variables Summary
| Variable | Where | Description |
|---|---|---|
| `GEMINI_API_KEY` | Render (Backend) | Google Gemini model key |
| `OPENAI_API_KEY` | Render (Backend) | OpenAI key (fallback) |
| `GROQ_API_KEY` | Render (Backend) | Groq model key |
| `TAVILY_API_KEY` | Render (Backend) | Real‑time web‑search service |
| `FRONTEND_URL` | Render (Backend) | Vercel frontend origin – used for CORS |
| `VITE_API_BASE_URL` | Vercel (Frontend) | Base URL of the Render backend (no trailing slash) |
| `ENVIRONMENT` | Render (Backend) | Must be `production` for staging |
| `PORT` | Render (Backend) | Injected automatically – **do not** set manually |

---
### 4. CORS Configuration
The backend reads `FRONTEND_URL` from the environment and adds it to the allowed origins (see `backend/app/core/config.py`). Ensure the **exact Vercel URL** (including `https://`) is set; otherwise the browser will block requests.

---
### 5. Post‑Deployment Checklist
1. **Frontend** – Verify the Vercel preview URL loads without console errors.
2. **Backend** – Call `https://<render‑service>.onrender.com/api/v1/health/` – should return a JSON with `status: "healthy"`.
3. **CORS** – From the Vercel site, open the browser dev tools and confirm the health request has a `200` response and the `Access‑Control‑Allow‑Origin` header matches the Vercel domain.
4. **API Connectivity** – Use the UI to run a sample idea validation; ensure the request succeeds.
5. **Logs** – Check Render logs for any startup warnings.

---
### 6. Troubleshooting
- **CORS errors** – Double‑check `FRONTEND_URL` in Render matches the Vercel domain exactly.
- **Missing environment variables** – Render will abort the build if any required secret is absent; add them under **Environment → Secrets**.
- **Build failures** – Ensure Node 20 and Python 3.12 are used (Vercel and Render handle this automatically). Re‑run the CI pipelines for debugging.

---
**End of Document**
