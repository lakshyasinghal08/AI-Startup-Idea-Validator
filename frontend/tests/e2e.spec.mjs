import fs from 'node:fs';
import path from 'node:path';
import { expect, test } from '@playwright/test';

const SCREENSHOT_DIR = process.env.E2E_SCREENSHOT_DIR || '';

async function saveScreenshot(page, filename) {
  if (!SCREENSHOT_DIR) return;
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, filename), fullPage: false });
}

const MOCK_VALIDATE_RESPONSE = {
  success: true,
  message: 'Idea validated successfully via multi-agent pipeline',
  data: {
    id: 'idea_e2e_01',
    title: 'ClinicTriage AI',
    status: 'completed',
    overall_validation_score: 86.0,
    scores: {
      overall: 86.0,
      feasibility: 85.0,
      market_demand: 88.0,
      uniqueness: 82.0,
    },
    executive_summary:
      'ClinicTriage AI streamlines pre-visit outpatient symptom collection with strong buyer urgency.',
    startup_overview:
      'ClinicTriage AI automates multilingual patient intake and EHR routing for independent outpatient clinics.',
    problem_statement:
      'Front-desk staff lose 90+ minutes per day manually re-keying paper intake forms.',
    proposed_solution:
      'Conversational pre-visit symptom intake pushing structured SOAP drafts directly to clinic schedules.',
    target_customers: 'Independent outpatient medical clinics (3-15 physicians)',
    industry: 'Healthcare SaaS',
    business_model: 'Tiered B2B SaaS ($149/clinic/mo)',
    market_research:
      'Outpatient automation spend totals $7.8B globally growing at 15.2% CAGR.',
    market_trends: [
      'Clinics shifting intake workflows to mobile-first patient portals.',
      'Burnout reduction driving automation investments in front-desk triage.',
    ],
    market_analysis: {
      tam: '$7.8B Global Outpatient Workflow Market',
      sam: '$1.6B Independent US Clinics Segment',
      som: '$95M Initial Specialty Practice Wedge',
      cagr: '15.2% CAGR',
      evidence_confidence: 'High',
      evidence_note:
        'Backed by 2 retrieved market/competitor sources with published pricing and growth benchmarks.',
      source_urls: ['https://www.phreesia.com', 'https://intakeq.com'],
      missing_evidence: [
        'Primary clinic buyer willingness-to-pay interviews still needed for final $149/mo tier validation.',
      ],
      customer_segments: ['Multi-physician family clinics', 'Urgent care practices'],
    },
    competitor_analysis: {
      direct_competitors: [
        {
          name: 'Phreesia',
          offering: 'Enterprise hospital patient intake & payments',
          target_market: 'Large health systems',
          pricing: '$350/provider/mo',
          market_position: 'Enterprise Leader',
          strengths: ['Deep EHR integrations'],
          weaknesses: ['Enterprise pricing and multi-month setup deter small clinics'],
          source: 'https://www.phreesia.com',
        },
        {
          name: 'IntakeQ',
          offering: 'Configurable digital intake PDFs',
          target_market: 'Solo therapists & small practices',
          pricing: '$59/mo',
          market_position: 'SMB Tool',
          strengths: ['Fast form setup'],
          weaknesses: ['Static templates lack adaptive symptom triage'],
          source: 'https://intakeq.com',
        },
      ],
      market_gap: 'Adaptive AI symptom triage priced under $200/mo with zero IT onboarding.',
      defensive_moats: ['Clinic-tuned specialty triage templates and symptom-to-SOAP accuracy loop.'],
    },
    swot_analysis: {
      strengths: ['10-minute self-serve setup vs Phreesia enterprise rollout'],
      weaknesses: ['Requires HIPAA BAA and initial clinic trust building'],
      opportunities: ['Underserved independent clinics migrating off clipboard workflows'],
      threats: ['Incumbent EHR suites bundling basic intake modules'],
    },
    opportunities: ['Urgent care white-label partnerships'],
    risks: ['HIPAA BAAs and clinician tolerance for AI summary latency'],
    recommendations: [
      'Ship Guided CSV & Schedule Importer first to cut clinic onboarding below 15 minutes.',
    ],
    final_conclusion:
      'Proceed with pilot rollout focused on 10 multi-physician outpatient clinics before expanding EHR integrations.',
    mvp_recommendations: {
      core_value_proposition: 'Zero-IT pre-visit patient symptom intake synced cleanly to daily schedules.',
      estimated_mvp_timeline: '6 weeks',
      must_have_features: [
        {
          name: 'Adaptive SMS/Web Intake Flow',
          description: 'Collects structured symptom history on any smartphone without app download.',
          reasoning: 'Eliminates patient drop-off and paper scanning.',
          priority: 'Must Have',
          implementation_effort: 'Low',
        },
      ],
      should_have_features: [],
      could_have_features: [],
      wont_have_features: [
        {
          name: 'Custom HL7 Hospital Billing Engine',
          description: 'Full inpatient billing integration',
          reasoning: 'Deferred to avoid 6-month procurement cycles.',
          priority: "Won't Have",
          implementation_effort: 'High',
        },
      ],
      recommended_development_priority: [
        { phase: 'Weeks 1-3', focus: 'Mobile intake flow & SOAP draft output', reasoning: 'Proves time saved fastest.' },
      ],
      suggested_tech_stack: [
        { layer: 'Backend', technology: 'FastAPI + PostgreSQL', reasoning: 'Rapid HIPAA-ready delivery.' },
      ],
      validation_metrics: [
        { metric: 'Pre-visit Completion Rate', target: '>= 75%', reasoning: 'Proves patient usability.' },
      ],
      success_criteria: [
        { criterion: '>= 8 of 10 pilot clinics convert to $149/mo plan', reasoning: 'Validates willingness to pay.' },
      ],
    },
    gtm_strategy: {
      executive_gtm_summary: {
        statement: 'Launch via regional medical billing consultants to onboard first 15 outpatient clinics.',
        reasoning: 'Lowers cold-outbound friction with trusted clinic advisors.',
      },
      ideal_customer_profile: {
        persona_name: 'Clinic Practice Manager',
        demographics_and_role: 'Runs 3-15 physician clinic handling 80+ appointments/day.',
        core_pain_points: ['Staff overtime re-entering forms'],
        buying_triggers: ['Adding new physicians or reception turnover'],
        reasoning: 'Owns software budget directly.',
      },
      beachhead_market: {
        statement: 'Independent urgent care & family practices in high-volume metros.',
        reasoning: 'Fastest decision cycles without hospital boards.',
      },
      customer_segments: [
        { segment: 'Family Medicine Practices', priority: 'Primary', reasoning: 'High daily intake volume.' },
        { segment: 'Urgent Care Clinics', priority: 'Secondary', reasoning: 'Acute triage time pressure.' },
      ],
      positioning_statement: {
        statement: 'For independent clinics, ClinicTriage AI delivers adaptive pre-visit intake unlike enterprise Phreesia.',
        reasoning: 'Contrasts fast SMB setup against enterprise bloat.',
      },
      unique_selling_proposition: {
        statement: 'Save 90 minutes per front-desk staff member daily at $149/mo.',
        reasoning: 'Immediate labor-cost payback.',
      },
      pricing_strategy: {
        model: 'Flat Monthly Clinic Tier',
        recommended_tiers: ['Starter $149/mo', 'Multi-Site $299/mo'],
        reasoning: 'Undercuts $350/provider/mo Phreesia.',
      },
      customer_acquisition_channels: [
        {
          channel: 'Regional Practice Management Associations',
          tactic: 'Host live 20-minute intake time-savings audits.',
          expected_cac_profile: 'Low',
          reasoning: 'Trusted peer channel.',
        },
      ],
      marketing_strategy: [],
      sales_strategy: [],
      launch_plan: [{ phase: 'Weeks 1-4: Pilot Waitlist', objectives: ['Sign 10 clinics'], actions: ['Live demos'], reasoning: 'Syncs with MVP.' }],
      first_100_customers_strategy: [
        { step: 'Partner with 5 EHR Consultants', target_channel: 'Independent Consultants', execution_tactic: '20% referral share on Year 1.', reasoning: 'Warm introductions.' },
      ],
      growth_roadmap: [{ timeframe: 'Months 1-6', milestone: 'Reach 50 paying clinics', reasoning: 'Compounds referral loop.' }],
      key_business_kpis: [{ kpi: 'Pilot-to-Paid Conversion', target: '>= 40%', reasoning: 'Proves ROI.' }],
      risks_during_launch: [{ risk: 'HIPAA objection during demo', mitigation: 'Provide signed BAA & encrypted transit brief.', reasoning: 'Removes blocker.' }],
      success_metrics: [{ metric: 'Day-30 Clinic Retention', threshold: '>= 90%', reasoning: 'Confirms daily workflow fit.' }],
    },
    strategic_decision: {
      executive_decision: {
        verdict: 'Proceed',
        verdict_confidence: 'High',
        should_proceed_rationale:
          'Proceed: Clear economic payback ($149/mo vs $350/provider/mo Phreesia) validated across strong market demand.',
        top_opportunities: ['Independent clinics leaving manual clipboards behind'],
        top_risks: ['HIPAA BAA trust barrier for new vendors'],
        top_three_priorities: [
          'Ship smartphone intake + SOAP generator in 6 weeks.',
          'Recruit 10 regional clinics via practice consultants.',
          'Pre-prepare HIPAA BAA package before pilot onboarding.',
        ],
        immediate_next_actions: [
          'Interview 10 clinic managers using paper intake this week.',
          'Validate $149/mo pricing vs Phreesia $350/provider anchor.',
        ],
        recommended_first_milestone: 'Onboard 5 live pilot clinics generating 200 completed pre-visit intakes.',
        critical_assumptions_to_validate: [
          'Patients complete SMS intake without downloading an app.',
          'Practice managers convert after a 14-day time-saved pilot.',
        ],
      },
      business_scorecard: [
        { dimension: 'Opportunity Score', rating: 'High', tier_level: 5, explanation: '$7.8B market with clear SMB pricing wedge.' },
        { dimension: 'Market Attractiveness', rating: 'High', tier_level: 5, explanation: '15.2% CAGR category growth.' },
        { dimension: 'Competition Intensity', rating: 'Moderate', tier_level: 3, explanation: 'Enterprise players leave SMBs underserved.' },
        { dimension: 'Execution Complexity', rating: 'Moderate', tier_level: 3, explanation: 'Lean v1 avoids deep HL7 billing builds.' },
        { dimension: 'Innovation', rating: 'Moderate-High', tier_level: 4, explanation: 'Adaptive triage outpaces static PDF forms.' },
        { dimension: 'Differentiation', rating: 'Moderate-High', tier_level: 4, explanation: '10-minute setup + clinic-tuned SOAP summaries.' },
        { dimension: 'Scalability', rating: 'High', tier_level: 5, explanation: 'Repeatable SaaS margins across regional clinics.' },
        { dimension: 'Investment Readiness', rating: 'Moderate-High', tier_level: 4, explanation: 'High evidence backing and crisp ICP.' },
        { dimension: 'Go-To-Market Readiness', rating: 'Moderate-High', tier_level: 4, explanation: 'Clear consultant partner channel.' },
        { dimension: 'Launch Readiness', rating: 'Moderate-High', tier_level: 4, explanation: '6-week v1 scope with clear go/no-go metric.' },
        { dimension: 'Risk Level', rating: 'Moderate', tier_level: 3, explanation: 'Manageable compliance and onboarding risk.' },
      ],
      prioritized_decisions: [
        {
          rank: 1,
          priority: 'P0 Critical',
          recommendation: 'Build mobile SMS/Web symptom intake before deep EHR write-back.',
          evidence: 'Clinic staff spend 90 min/day copying intake answers.',
          reasoning: 'Proves time-savings without 6-month EHR certification.',
          business_impact: 'Ships 3x faster and validates patient completion.',
          risk: 'Staff copy-paste SOAP output initially.',
          confidence: 'High',
          implementation_order: 1,
          technical_complexity: 'Low',
          expected_roi: 'High',
          time_to_build: '3 weeks',
        },
        {
          rank: 2,
          priority: 'P0 Critical',
          recommendation: 'Close first 10 pilot clinics through practice consultants.',
          evidence: 'Consultants already manage clinic software selection.',
          reasoning: 'Cuts cold-outbound CAC dramatically.',
          business_impact: 'Secures rapid reference pilots.',
          risk: 'Requires clean partner enablement sheet.',
          confidence: 'High',
          implementation_order: 2,
          technical_complexity: 'Low',
          expected_roi: 'High',
          time_to_build: '2 weeks',
        },
      ],
      consistency_report: {
        is_consistent: true,
        conflicts_detected: 0,
        issues: [],
        summary: 'All pipeline stages align cleanly.',
      },
      investor_intelligence: {
        investment_readiness: 'Strong seed-explorable B2B SaaS wedge.',
        competitive_moat: 'Clinical triage telemetry & specialty templates.',
        scalability: 'High SaaS gross margins across 100k+ independent clinics.',
        defensibility: 'Workflow lock-in across daily schedule prep.',
        market_timing: 'High front-desk burnout creates acute urgency.',
        founder_execution_risk: 'HIPAA onboarding rigor.',
        monetization_potential: '$149-$299/mo clear ROI.',
        capital_efficiency: 'High efficiency by deferring inpatient HL7 integration.',
        growth_potential: 'Expand into multi-specialty clinics.',
        funding_attractiveness: 'Compelling once 10-clinic retention hits >=90%.',
      },
      founder_intelligence: {
        first_customer: 'Clinic Practice Manager at 3-15 physician clinic.',
        fastest_validation: 'Test SMS link completion across 20 patients in 1 clinic.',
        lowest_cost_mvp: 'Adaptive SMS intake + copyable SOAP draft.',
        early_traction: 'Partner with 5 regional clinic consultants.',
        early_revenue: 'Convert 14-day pilot clinics onto $149/mo plan.',
        execution_roadmap: 'Weeks 1-3: Intake Flow -> Weeks 4-6: Clinic Pilots',
        biggest_startup_risks: ['HIPAA objection handling'],
        highest_leverage_actions: ['Interview 10 clinic managers using paper intake this week.'],
        decision_tradeoffs: ['Speed vs Deep EHR: validate SOAP output before HL7 APIs.'],
      },
    },
    advisor_context: { startup_idea: { startup_name: 'ClinicTriage AI' } },
  },
};

const MOCK_ADVISOR_REPLY = {
  success: true,
  answer:
    'Start with **Adaptive SMS/Web Intake Flow** (Priority #1, `Low` difficulty, `3 weeks`). Test patient completion across 5 pilot clinics at **$149/mo** before touching HL7 EHR write-back.',
  referenced_sections: ['MVP Recommendations', 'Go-To-Market Strategy'],
  actionable_next_steps: [
    'Ship clickable SMS intake link to 1 friendly clinic this Friday.',
    'Confirm >= 75% pre-visit patient completion before building EHR integrations.',
  ],
  follow_up_questions: ['Who is my first customer?', 'What should I avoid?'],
};

test.describe('AI Startup Idea Validator End-to-End UX & Responsive Verification', () => {
  test('Full journey: Landing -> Input Guidance -> Loading -> 14-Section Report -> Advisor -> Export', async ({ page }) => {
    const consoleErrors = [];
    page.on('console', (msg) => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    page.on('pageerror', (err) => consoleErrors.push(String(err)));

    await page.route('**/api/v1/idea/validate', async (route) => {
      await new Promise((r) => setTimeout(r, 900));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(MOCK_VALIDATE_RESPONSE) });
    });
    await page.route('**/api/v1/advisor/session/**', async (route) => {
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, data: { history: [] } }) });
    });
    await page.route('**/api/v1/advisor/chat', async (route) => {
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(MOCK_ADVISOR_REPLY) });
    });
    await page.route('**/api/v1/feedback/**', async (route) => {
      await route.fulfill({
        status: 201,
        contentType: 'application/json',
        body: JSON.stringify({
          success: true,
          feedback_id: 'fb_e2e_01',
          report_id: 'idea_e2e_01',
          helpful: true,
          recorded_at: '2026-12-23T00:00:00+00:00',
        }),
      });
    });

    // 1. Landing Page Desktop
    await page.goto('/');
    await expect(page.getByRole('heading', { name: /Validate Your Startup Idea/i })).toBeVisible();
    await expect(page.getByText('Example Output Preview')).toBeVisible();
    await saveScreenshot(page, '01-landing-desktop.png');
    if (process.env.PLAYWRIGHT_VISUAL === '1') {
      await expect(page).toHaveScreenshot('landing-desktop.png');
    }

    // Navigate via sample pill on /validator
    await page.goto('/validator');
    const shortBtn = page.getByRole('button', { name: /Validate Startup Idea/i });
    const textarea = page.locator('#startupIdeaInput');
    await textarea.fill('Short idea');
    await expect(shortBtn).toBeDisabled();
    await expect(page.getByText(/Please write at least 15 characters/i)).toBeVisible();

    await page.getByRole('button', { name: 'Automated Clinic Triage' }).click();
    await expect(page.getByText('Ready', { exact: true }).first()).toBeVisible();
    await expect(shortBtn).toBeEnabled();

    // 2. Submit & Verify Honest Loading UI
    await shortBtn.click();
    await expect(page.getByText(/Live multi-agent analysis running/i)).toBeVisible();
    await expect(page.getByText(/Research & Synthesis Stages/i)).toBeVisible();
    await saveScreenshot(page, '02-loading-state.png');

    // 3. View 1: 15-Second Decision Dashboard + Gauges + Investor Snapshot Mode
    await expect(page.getByRole('heading', { name: 'ClinicTriage AI' })).toBeVisible({ timeout: 20_000 });
    await expect(page.locator('#view-brief').getByText('PROCEED')).toBeVisible();
    await expect(page.locator('#view-brief').getByText(/Market Readiness/i).first()).toBeVisible();
    await expect(page.locator('#view-brief').getByText(/Confidence Meter/i)).toBeVisible();
    await expect(page.locator('#view-brief').getByText(/Execution Complexity/i)).toBeVisible();
    await expect(page.locator('#view-brief').getByText(/Business Health Score/i)).toBeVisible();
    await saveScreenshot(page, '03-report-overview-desktop.png');

    await page.getByRole('button', { name: /Investor Snapshot/i }).click();
    await expect(page.getByText(/One-Page Investor Snapshot/i)).toBeVisible();
    await expect(page.getByText(/90-Day Recommendation/i)).toBeVisible();
    await page.getByRole('button', { name: /Inspect Full Consulting Dossier/i }).click();

    await page.getByRole('button', { name: /Investor & Founder Lens/i }).click();
    await expect(page.getByText(/Investor Diligence Perspective/i).first()).toBeVisible();

    // Verify SINGLE Tablist Navigation + Zero Nested Sub-Tablists
    await expect(page.getByRole('tablist')).toHaveCount(1);

    // WCAG Keyboard Navigation (ArrowRight -> View 2: Market & Competition)
    const firstTab = page.getByRole('tab', { name: '1. Executive Brief' });
    await firstTab.focus();
    await page.keyboard.press('ArrowRight');
    await expect(page.getByRole('tab', { name: '2. Market & Competition' })).toHaveAttribute(
      'aria-selected',
      'true'
    );
    await expect(page.getByText('Market Insight').first()).toBeVisible();
    await expect(page.getByText('Competition Position Map').first()).toBeVisible();
    await expect(page.getByText(/So Where Is YOUR Opportunity\?/i).first()).toBeVisible();
    await expect(page.getByText('Phreesia').first()).toBeVisible();

    // 5. View 3: Strategy & Risks
    await page.getByRole('tab', { name: '3. Strategy & Risks' }).click();
    await expect(page.locator('#view-strategy').getByText('Risk Priority Matrix')).toBeVisible();
    await expect(page.locator('#view-strategy').getByText('SWOT Strategic Matrix')).toBeVisible();
    await expect(page.locator('#report-scorecard').getByText('7. Business Scorecard')).toBeVisible();
    await saveScreenshot(page, '04-report-scorecard-swot.png');

    // 6. View 4: Execution Plan (Progressive disclosure, zero nested tablists)
    await page.getByRole('tab', { name: '4. Execution Plan' }).click();
    await expect(page.locator('#view-execution').getByRole('tablist')).toHaveCount(0);
    await expect(page.locator('#report-roadmap').getByText(/12\. Next 7-30-90 Day Execution Roadmap/i)).toBeVisible();
    await expect(page.locator('#report-priority').getByText(/11\. Priority Action Plan/i)).toBeVisible();
    await expect(page.getByText(/MVP Scope & Feature Prioritization/i)).toBeVisible();
    await expect(page.getByText(/Go-To-Market Strategy/i)).toBeVisible();
    await saveScreenshot(page, '05-report-execution-roadmap.png');

    // 7. View 5: Evidence & Sources
    await page.getByRole('tab', { name: '5. Evidence & Sources' }).click();
    await expect(page.locator('#view-evidence').getByText(/Evidence & Verification Brief/i)).toBeVisible();
    await expect(page.locator('#view-evidence').getByText('Source: phreesia.com').first()).toBeVisible();
    await expect(page.locator('#view-evidence').getByText(/Validation Needed:/i).first()).toBeVisible();

    // 8. Persistent Slide-Over Advisor Drawer + Feedback Loop
    await page.getByRole('button', { name: /Ask AI Startup Advisor/i }).click();
    await expect(page.getByRole('dialog', { name: /AI Startup Advisor Co-pilot Drawer/i })).toBeVisible();
    await page.getByRole('button', { name: 'What should I build first?' }).click();
    await expect(page.getByText(/Adaptive SMS\/Web Intake Flow/i)).toBeVisible();
    await saveScreenshot(page, '06-advisor-panel.png');
    await page.getByRole('button', { name: /Close Advisor Drawer/i }).click();

    await page.getByRole('button', { name: 'Helpful', exact: true }).click();
    await page.getByLabel('What should improve? (Optional)').fill('Clear wedge and actionable 6-week MVP plan.');
    await page.getByRole('button', { name: 'Submit Feedback' }).click();
    await expect(page.getByText(/Thank you! Your feedback has been recorded/i)).toBeVisible();

    // 9. Single Export Menu Verification (Markdown Download)
    await page.getByRole('button', { name: /Export validation report/i }).click();
    const [download] = await Promise.all([
      page.waitForEvent('download', { timeout: 15_000 }),
      page.getByRole('menuitem', { name: /Download Markdown/i }).click(),
    ]);
    expect(download.suggestedFilename()).toContain('clinictriage-ai-report.md');
    const downloadedPath = await download.path();
    if (downloadedPath) {
      const mdText = fs.readFileSync(downloadedPath, 'utf-8');
      expect(mdText).toContain('## Table of Contents');
      expect(mdText).toContain('## 1. Executive Summary');
      expect(mdText).toContain('## 14. Final Verdict');
    }
    await expect(page.getByText(/Markdown export completed/i)).toBeVisible();

    // 10. Mobile Responsiveness Check (390x844 & 375x812)
    await page.setViewportSize({ width: 390, height: 844 });
    await page.getByRole('tab', { name: '1. Executive Brief' }).click();
    const hasOverflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
    expect(hasOverflow).toBe(false);
    await saveScreenshot(page, '07-report-mobile.png');

    await page.setViewportSize({ width: 375, height: 812 });
    const hasOverflowSmall = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 2);
    expect(hasOverflowSmall).toBe(false);

    expect(consoleErrors).toEqual([]);
  });
});
