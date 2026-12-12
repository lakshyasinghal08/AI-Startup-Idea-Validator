# AI-Startup-Idea-Validator - Frontend

Minimal, responsive React SaaS dashboard built with **React 19**, **Vite 6**, **Tailwind CSS 3.4**, and **React Router DOM 7**.

---

## Project Structure

```
frontend/
├── public/                         # Static assets (favicon.svg)
├── src/
│   ├── api/                        # Axios instance & REST clients (client.js, ideaApi.js)
│   ├── assets/                     # Brand assets (logo.svg)
│   ├── components/
│   │   ├── common/                 # UI primitives (Header, Footer, Button, Card)
│   │   └── validator/              # Milestone 3 interactive report & advisory components
│   │       ├── AdvisorPanel.jsx            # Conversational Advisor chat panel
│   │       ├── CompetitorCard.jsx          # Evidence-grounded competitor card
│   │       ├── CompetitorComparisonTable.jsx # Side-by-side competitor comparison matrix
│   │       ├── GoToMarketSection.jsx       # 16-section Go-To-Market playbook cards
│   │       ├── IdeaInputCard.jsx           # Validated idea textarea, char counter & sample prompts
│   │       ├── MVPSection.jsx              # MoSCoW MVP features, tech stack & validation metrics
│   │       ├── PipelineProgressBanner.jsx  # Completed 8-stage execution summary banner
│   │       ├── QuickSummaryGrid.jsx        # Top KPI metric cards
│   │       ├── ReportNavigation.jsx        # Sticky section jump navigation
│   │       ├── ReportView.jsx              # Full consulting report + export bar + Advisor mount
│   │       ├── ValidationLoadingState.jsx  # 8-stage pipeline status indicator
│   │       └── WritingTipsCard.jsx         # Founder input guidance card
│   ├── context/                    # Application context (`AppContext.jsx`)
│   ├── hooks/                      # Custom validation hook (`useIdeaValidation.js`)
│   ├── layouts/                    # Shell layout (`MainLayout.jsx`)
│   ├── pages/                      # Views (HomePage, ValidatorPage, AboutPage, NotFoundPage)
│   ├── styles/                     # Tailwind CSS entrypoint (`index.css`)
│   ├── utils/                      # Constants & Markdown/Copy/Print/PDF export (`exportReport.js`)
│   ├── App.jsx                     # Top-level route definitions
│   └── main.jsx                    # React 19 entrypoint
├── index.html                      # HTML shell
├── package.json                    # NPM project manifest
├── vite.config.js                  # Vite configuration & dev proxy
├── tailwind.config.js              # Tailwind configuration
├── vercel.json                     # Vercel SPA rewrite rules
├── Dockerfile                      # Multi-stage Nginx container build
└── README.md
```

---

## Features & UX

- **Input Experience**: Large textarea with live character count (`15–2000` chars), keyboard submit shortcut (`Ctrl/Cmd + Enter`), one-click sample startup ideas, and writing tips.
- **Executive Consulting Dashboard**: Quick summary cards, quantitative TAM/SAM/SOM/CAGR sizing cards, competitor cards & comparison matrix, 4-quadrant SWOT & multi-axis risks, MoSCoW MVP roadmap, 16-section Go-To-Market strategy, and interactive **Ask Your AI Startup Advisor** panel.
- **Frontend Export Suite**: Copy full report to clipboard, download Markdown (`.md`), print report, and browser Print-to-PDF (`exportReport.js`) covering all sections including MVP & GTM.
- **Sticky Navigation**: Desktop & responsive mobile smooth-scroll jump links across Overview, Market, Competitors, SWOT, MVP Roadmap, Go-To-Market, Advisor, and Conclusion.

---

## Getting Started

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # outputs production bundle to frontend/dist/
```

---

## Deployment (Vercel)

- **Framework Preset**: Vite
- **Root Directory**: `frontend` (also supported from repo root via [`vercel.json`](../vercel.json))
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Environment Variable**:
  - `VITE_API_BASE_URL`: `https://ai-startup-idea-validator-rlfz.onrender.com/api/v1` (or root URL `https://ai-startup-idea-validator-rlfz.onrender.com`, normalized automatically by `src/api/client.js`).
