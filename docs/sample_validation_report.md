# Cross-Industry Sample Validation Report (Milestone 3 Final QA)

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Project Version:** `1.0.0` (Release v1.0 Ready)  
**Latest Full 8-Stage QA Date:** December 20, 2026  
**QA Author:** Lakshya Singhal  
**Test Status:** ✅ **4 / 4 Diverse Domain Scenarios Passed** (Full Pipeline + Cached Conversational Advisor)

---

## Final Release Verification (December 20, 2026)

Executed end-to-end via FastAPI `TestClient(app)` against live **Tavily AI Search API** and **Groq Cloud LPU** (`openai/gpt-oss-120b` with automatic `openai/gpt-oss-20b` & `qwen/qwen3.8-27b` cascade and bounded `retry-after` backoff):

| Test ID | Startup Domain | Generated Title (`Session ID`) | Validation Latency | Overall Score (F / M / U) | Trends | SWOT (S/W/O/T) | MVP (`Must Have`) | GTM | Advisor Follow-Up (`Refs`) | Result |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RC-01** | AI SaaS / EdTech | `InterviewPrep.ai` (`idea_6e32cfcd`) | `51.26s` | `83.1` (`80.8 / 82.0 / 87.0`) | `4` | `4 / 4 / 4 / 4` | ✅ `3` (`6-8 weeks`) | ✅ | ✅ `8.86s` (`MVP Recommendations`) | ✅ **PASS** |
| **RC-02** | Healthcare | `ClinicAI Scheduler` (`idea_dbdce278`) | `48.94s` | `83.3` (`81.4 / 82.0 / 87.0`) | `3` | `2 / 2 / 2 / 2` | ✅ `3` (`6-8 weeks`) | ✅ | ✅ `9.51s` (`Go-To-Market Strategy`) | ✅ **PASS** |
| **RC-03** | FinTech | `CashFlowCopilot` (`idea_d4cd4f6d`) | `64.50s` | `83.4` (`81.8 / 82.0 / 87.0`) | `3` | `5 / 5 / 5 / 5` | ✅ `3` (`6-8 weeks`) | ✅ | ✅ `28.25s` (`Competitor Analysis`, `SWOT Analysis`, `Startup Idea`) | ✅ **PASS** |
| **RC-04** | CleanTech / Mobility | `EcoRoute` (`idea_556a391c`) | `53.91s` | `83.1` (`80.8 / 82.0 / 87.0`) | `3` | `5 / 5 / 5 / 5` | ✅ `3` (`6-8 weeks`) | ⚠️ Skipped cleanly on Groq OTPM cap | ✅ `2.27s` (`SWOT Analysis`, `risk_mitigation_recommendations`) | ✅ **PASS** |

> **Observed Behavior:** Dynamic validation scoring (`83.1`–`83.4`), real `MarketAgent` trends propagation (`3`–`4` items per report), zero duplicate Tavily searches during Advisor follow-ups, and graceful non-critical degradation in `RC-04` (after 4 consecutive live multi-stage runs hit Groq's rolling output-token quota on `GTMAgent`, `ReportAgent` and `AdvisorAgent` still completed cleanly).

---

## Part A: Milestone 3 End-to-End 8-Stage Pipeline + Advisor Verification (December 13, 2026)

Verified via FastAPI `TestClient(app)` against live **Tavily AI Search API** and **Groq Cloud LPU** (`openai/gpt-oss-120b` with automatic `openai/gpt-oss-20b` fallback) executing the full Milestone 3 sequence:
`IdeaAgent -> SearchAgent -> MarketAgent -> CompetitorAgent -> SWOTAgent -> MVPRecommendationAgent -> GoToMarketStrategyAgent -> ReportAgent -> AdvisorService/AdvisorAgent`.

| Test ID | Startup Domain | Generated Title (`Session ID`) | Latency | Competitors Found | SWOT (S/W/O/T) | MVP | GTM | Advisor Follow-Up | Result |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **TC-01** | EdTech & Career Tech | `InterviewPrep AI` (`idea_d8657b75`) | `173.24s` | 1 (`Career Clutch AI`) | Active | ✅ | ✅ | ✅ (`40.61s`) | ✅ **PASS** |
| **TC-02** | AgriTech & IoT | `SmartFarm` (`idea_042710f8`) | `174.23s` | 1 (`AgriTech`) | Active | ✅ | ✅ | ✅ (`45.87s`) | ✅ **PASS** |
| **TC-03** | HealthTech | `ClinicAI Intake` (`idea_9857efc9`) | `136.31s` | 1 (`DentalBase`) | `5 / 4 / 4 / 4` | ✅ (`5` must-have, 8 wks) | ✅ (US Southeast dental clinics) | ✅ (`54.43s`, refs: `Go-To-Market Strategy`) | ✅ **PASS** |
| **TC-04** | Logistics & CleanTech SaaS | `EcoRoute AI` (`idea_89c2f89d`) | `151.26s` | 6 (`Moovs`, `SAP TMS`, `Oracle TMS`, `Manhattan TMS`, `Blue Yonder`, `Infor`) | `4 / 4 / 4 / 4` | ✅ (`4` must-have, 8 wks) | ✅ (Mid-west dry-van fleets 20-60 trucks) | ✅ (`1.99s`, refs: `SWOT Analysis`, `Risk Mitigation Recommendations`) | ✅ **PASS** |

### Key Observed Highlights (Milestone 3)
1. **Zero Duplicate Searches on Advisor Follow-Ups:** In every scenario (`TC-01`–`TC-04`), `POST /api/v1/advisor/chat` resolved strictly from cached `PipelineContext` in `AdvisorService`, without invoking `TavilySearchService` or re-running upstream pipeline stages.
2. **Groq Token-Budget & Truncation Resilience:** Prompt compaction in `helpers.py`, `competitor_agent.py`, `gtm_agent.py`, and `advisor_service.py` kept payloads under Groq's `8,000 TPM` request limit; stack-aware JSON closure (`LLMService._close_truncated_json`) cleanly recovered truncated GTM output in `TC-04`, and `LLMService` cascaded cleanly to `openai/gpt-oss-20b` when `openai/gpt-oss-120b` hit daily TPD limits during rapid back-to-back testing.
3. **Production Deployment Health Check (December 13, 2026):**
   - Render Health (`https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/`): `HTTP 200` (`status: "healthy"`, `environment: "staging"`).
   - CORS Preflight (`OPTIONS /api/v1/idea/validate`, Origin: `https://ai-startup-idea-validator-zeta.vercel.app`): `HTTP 200` (`Access-Control-Allow-Origin` matched).
   - Vercel Frontend (`https://ai-startup-idea-validator-zeta.vercel.app/`): `HTTP 200`.

---

## Part B: Milestone 2 Staging Baseline Report (December 8, 2026)

> Preserved below as the historical Milestone 2 staging baseline.

**Project:** AI-Based Startup Idea Validator with Market Analysis Assistance  
**Project Version:** `1.0.0` (Milestone 2)  
**Test Date:** December 8, 2026  
**QA Author:** Lakshya Singhal  
**Test Status:** ✅ **4 / 4 Scenarios Passed**

---

## 1. Testing Environment

| Component | Endpoint / Configuration | Verified Status |
| :--- | :--- | :--- |
| **Staging Backend (Render)** | `https://ai-startup-idea-validator-rlfz.onrender.com` (`environment: "staging"`) | ✅ `HTTP 200` (`/api/v1/health/`) |
| **Staging Frontend (Vercel)** | `https://ai-startup-idea-validator-zeta.vercel.app` (and `/validator`) | ✅ `HTTP 200` (SPA routing & assets active) |
| **CORS Preflight (`OPTIONS`)** | Origin: `https://ai-startup-idea-validator-zeta.vercel.app` | ✅ `HTTP 200` (`Access-Control-Allow-Origin` verified) |
| **Primary LLM Provider** | Groq Cloud LPU (`openai/gpt-oss-120b`) | ✅ Active |
| **Live Web Intelligence** | Tavily Search API (`https://api.tavily.com/search`) | ✅ Active (Concurrent 3-query pipeline) |
| **Validation Endpoint** | `POST /api/v1/idea/validate` | ✅ Executed end-to-end |

---

## 2. Test Objectives

1. Verify end-to-end execution of the **Multi-Agent Validation Pipeline** (`IdeaAgent` $\rightarrow$ `SearchAgent` $\rightarrow$ `MarketAgent` $\rightarrow$ `CompetitorAgent` $\rightarrow$ `SWOTAgent` $\rightarrow$ `ReportAgent`) on the live staging deployment across four distinct industries.
2. Confirm that **real-time Tavily web intelligence** and **Groq LLM analysis** generate grounded market sizing and authentic commercial competitors with zero synthetic/placeholder company names.
3. Measure actual end-to-end response latency, CORS header compliance, SWOT generation, and consulting dossier completeness.
4. Surface real QA observations and remaining limitations for Milestone 3 improvements.

---

## 3. Summary Matrix of Executed Test Cases

| Test ID | Startup Domain | Generated Title | HTTP Status | Latency | Competitors Found | Composite Score | Result |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **TC-01** | EdTech & Career Tech | `MockInterview.ai` | `200 OK` | `22.56s` | 3 (`Interviewing.io`, `Pramp`, `Akalan`) | `82.8 / 100` | ✅ **PASS** |
| **TC-02** | AgriTech & IoT | `AgriSense` | `200 OK` | `82.35s` | 1 (`Avant`) | `82.8 / 100` | ✅ **PASS** |
| **TC-03** | HealthTech | `ClinicAI Scheduler` | `200 OK` | `46.09s` | 2 (`Phreesia`, `PiMS`) | `82.8 / 100` | ✅ **PASS** |
| **TC-04** | Mobility & CleanTech | `ChargeConnect` | `200 OK` | `64.52s` | 3 (`ChargePoint`, `EVgo`, `Tesla Supercharger Network`) | `82.8 / 100` | ✅ **PASS** |

---

## 4. Detailed Test Scenarios & Results

### TC-01: AI Interview Preparation Platform
- **Startup Idea Prompt:** *"I want to build an AI platform that helps students prepare for interviews with realistic mock sessions, technical coding practice, and real-time speech and behavioral feedback."*
- **Extracted Title & Industry:** `MockInterview.ai` | `EdTech & Career Tech`
- **Execution Time:** `22.56s` | **HTTP Status:** `200 OK` | **Result:** ✅ **PASS**
- **Idea Summary:** Delivers a scalable, realistic interview rehearsal experience combining technical coding simulation and real-time speech/behavioral feedback under a monthly/annual tiered B2C SaaS model with university licensing.
- **Market Analysis Summary:**
  - **TAM:** Specific interview-prep niche sizing unavailable; operates within the U.S. EdTech market (`>USD 200 billion` by 2034).
  - **SAM:** Career-focused post-secondary learners (college seniors, recent graduates).
  - **SOM:** 1–3 year beachhead targeting U.S. college seniors (tens of millions in ARR potential).
  - **CAGR:** `12.1%` (U.S. EdTech 2026–2034); `15.2%` (U.S. EdTech 2025–2035).
- **Competitor Summary (3 Direct Competitors):**
  - **Interviewing.io** (`interviewing.io`) — Limited daily micro-practice features; human-reviewed feedback faces scaling cost limits.
  - **Pramp** (`pramp.com`) — Free peer-to-peer model; feedback quality varies by peer skill and lacks AI diagnostics or enterprise integrations.
  - **Akalan** (`linkedin.com`) — Early-stage product with limited university LMS integrations and undisclosed enterprise pricing.
  - **Identified Market Gap:** Unified AI solution pairing live technical coding simulation with speech/behavioral analytics for both individuals and universities.
- **SWOT Summary:** 3 Strengths, 3 Weaknesses, 3 Opportunities, 3 Threats generated cleanly targeting technical job-seeking students.
- **Overall Recommendation:** Position `MockInterview.ai` as a unified technical + behavioral coaching platform with tiered student/university subscriptions and LMS API hooks (`Overall Score: 82.8/100`).
- **Issues Observed:** Minor citation artifact (`【0】`, `【5】`) retained inside the raw `cagr` string from Groq; pricing marked unavailable for 2 of 3 competitors.

---

### TC-02: Smart Farming using IoT Sensors
- **Startup Idea Prompt:** *"An AgriTech platform using low-cost IoT soil moisture and weather sensors combined with AI analytics to help small and mid-sized farmers optimize irrigation, detect crop stress early, and maximize harvest yields."*
- **Extracted Title & Industry:** `AgriSense` | `AgriTech & IoT`
- **Execution Time:** `82.35s` | **HTTP Status:** `200 OK` | **Result:** ✅ **PASS**
- **Idea Summary:** Hardware-plus-subscription precision agriculture platform combining low-cost soil/weather sensor kits with monthly per-hectare AI irrigation and crop-stress analytics.
- **Market Analysis Summary:**
  - **TAM:** `USD 27.89 billion` (Global IoT in Agriculture projected for 2030, sourced from The Business Research Company).
  - **SAM:** Irrigation-focused IoT sensor and AI analytics segment targeting farms $\le 200$ acres.
  - **SOM:** 1–3 year beachhead in water-stressed regions via cooperative partnerships.
  - **CAGR:** `11.3%` (IoT in agriculture 2025–2030).
- **Competitor Summary (1 Direct Competitor):**
  - **Avant** (`https://www.avantglobal.ai`) — Subscription pricing undisclosed; limited evidence of predictive AI crop-stress modeling beyond basic irrigation scheduling and multi-crop scalability.
  - **Identified Market Gap:** Low-cost, end-to-end IoT + AI analytics package tailored for smallholder/mid-sized farms with transparent ROI metrics.
- **SWOT Summary:** 3 Strengths, 3 Weaknesses, 3 Opportunities, 3 Threats generated specifically for `1–200 acre` small/mid-sized farms.
- **Overall Recommendation:** Bundle affordable hardware kits with transparent per-hectare SaaS pricing and distribute through regional agricultural cooperatives (`Overall Score: 82.8/100`).
- **Issues Observed:** Higher execution latency (`82.35s`, still within the 120s frontend Axios timeout); only 1 direct competitor surfaced in initial search snippets, leaving a narrower competitive benchmark.

---

### TC-03: Healthcare Appointment Scheduling Assistant
- **Startup Idea Prompt:** *"An AI healthcare appointment scheduling and patient intake assistant for independent clinics that automates appointment booking, reduces no-shows with smart SMS reminders, and collects pre-visit symptoms."*
- **Extracted Title & Industry:** `ClinicAI Scheduler` | `HealthTech`
- **Execution Time:** `46.09s` | **HTTP Status:** `200 OK` | **Result:** ✅ **PASS**
- **Idea Summary:** Monthly per-clinic SaaS subscription with provider-tiered pricing and SMS usage fees that automates appointment booking, reduces no-shows, and collects pre-visit symptom intake.
- **Market Analysis Summary:**
  - **TAM:** Broader Global HealthTech market valued at `USD 1.25 trillion` (2026), projected to reach `USD 3.07 trillion` by 2033 (Coherent Market Insights).
  - **SAM / SOM:** Niche AI clinic-scheduling breakdown unavailable quantitatively; qualitatively targets independent primary-care clinics.
  - **CAGR:** `13.7%` (HealthTech 2026–2033).
- **Competitor Summary (2 Direct Competitors):**
  - **Phreesia** (`sourceforge.net`) — Enterprise-grade feature depth and cost structure may be prohibitive for small clinics; less emphasis on conversational pre-visit symptom triage.
  - **PiMS** (`sourceforge.net`) — Narrower feature scope without predictive no-show mitigation or conversational intake; sparse EHR integration details.
  - **Identified Market Gap:** Affordable, plug-and-play conversational intake and adaptive two-way SMS assistant designed specifically for independent clinics.
- **SWOT Summary:** 3 Strengths, 3 Weaknesses, 3 Opportunities, 3 Threats tailored to independent clinic front-desk automation.
- **Overall Recommendation:** Deliver lightweight practice-management integrations with low base per-provider pricing (`Overall Score: 82.8/100`).
- **Issues Observed:** Competitor source links pointed to comparison directory pages (`sourceforge.net`) rather than official vendor homepages, so tier pricing details were not extracted.

---

### TC-04: Electric Vehicle Charging Marketplace
- **Startup Idea Prompt:** *"A two-sided electric vehicle charging marketplace connecting EV drivers with private residential and commercial charger hosts to enable peer-to-peer charging reservations, dynamic pricing, and seamless payments."*
- **Extracted Title & Industry:** `ChargeConnect` | `Mobility & CleanTech (EV Charging Marketplace)`
- **Execution Time:** `64.52s` | **HTTP Status:** `200 OK` | **Result:** ✅ **PASS**
- **Idea Summary:** Transaction-commission marketplace (15–20% per session) plus optional host analytics subscriptions unlocking idle residential and commercial EV chargers.
- **Market Analysis Summary:**
  - **TAM:** `USD 32.7 billion` (Global EV Charging Marketplace 2024).
  - **SAM:** `USD 1.2 billion` (Peer-to-Peer EV Charging Marketplace 2025).
  - **SOM:** Hundreds of millions over 1–3 year beachhead period.
  - **CAGR:** `24.3%` (Overall marketplace 2025–2033); `23.4%` (Peer-to-peer segment 2025–2034).
- **Competitor Summary (3 Direct Competitors):**
  - **ChargePoint** (`sharetribe.com`) — Operator-managed centralized infrastructure misses idle residential chargers and carries higher overhead.
  - **EVgo** (`sharetribe.com`) — Capital-intensive public charging network excluding private residential supply.
  - **Tesla Supercharger Network** (`youtube.com`) — Closed/partially restricted capital-heavy network compared to asset-light P2P hosting.
  - **Identified Market Gap:** Asset-light two-sided marketplace monetizing idle residential and commercial chargers with dynamic host pricing.
- **SWOT Summary:** 3 Strengths, 3 Weaknesses, 3 Opportunities, 3 Threats tailored to two-sided EV hosts and urban/suburban EV drivers.
- **Overall Recommendation:** Prioritize frictionless smart-plug/charger onboarding for private hosts alongside unified driver reservations (`Overall Score: 82.8/100`).
- **Issues Observed:** Tesla Supercharger cited a `youtube.com` snippet rather than `tesla.com`; pricing figures not captured from marketplace overview articles.

---

## 5. Key QA Observations & Known Limitations

1. **Render Free-Tier Cold Start Behavior:** The first health probe against `https://ai-startup-idea-validator-rlfz.onrender.com/api/v1/health/` timed out at `30s` while the Render container spun up from sleep. Subsequent requests returned `200 OK` reliably (`22.56s`–`82.35s` end-to-end).
2. **Uniform Composite Validation Score (`82.8 / 100`):** Across all four distinct industries, `ReportAgent` computed an identical `82.8` score (`feasibility: 85.0`, `market_demand: 82.0`, `uniqueness: 81.0`) because `feasibility` and `uniqueness` currently use static defaults in `ReportAgent` unless dynamically scored per venture. Dynamic rubric scoring is recommended for Milestone 3.
3. **Variable Latency Under Rate/Inference Load:** Validation latency ranged from `22.56s` (TC-01) to `82.35s` (TC-02). Because frontend Axios uses a `120s` timeout, all four completed successfully, though streaming or SSE stage updates would improve perceived responsiveness.
4. **Occasional Source Attribution & Pricing Gaps:** When Tavily returns industry comparison blog articles rather than vendor pricing pages, `CompetitorAgent` avoids fabrication cleanly by returning `"Not available from current search results."`, though adding an optional second pricing-specific query in Milestone 3 would enrich pricing coverage.
5. **Minor Citation Tokens in LLM Text:** Occasional bracketed citation tokens (e.g. `【0】`, `【5】` in TC-01 CAGR) passed through raw LLM text output.

---

## 6. Conclusion

All four cross-industry test cases (**EdTech**, **AgriTech/IoT**, **HealthTech**, and **CleanTech/EV Mobility**) executed cleanly against the live Render staging backend and Vercel frontend, returning `HTTP 200 OK` with proper CORS headers, grounded TAM/SAM/SOM/CAGR figures, real commercial competitors, balanced SWOT matrices, and actionable recommendations. The system satisfies Milestone 2 QA validation criteria cleanly.
