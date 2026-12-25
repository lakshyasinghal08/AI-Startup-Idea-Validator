import React, { useState } from 'react';
import {
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Lightbulb,
  Sparkles,
  Target,
  UserCheck,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard } from '@/components/common/WorkspacePatterns';
import { extractHeadlineAndSummary } from '@/utils/intelligenceTransform';

const HERO_THEMES = {
  Proceed: {
    pill: 'bg-emerald-500/20 text-emerald-200 border-emerald-400/40',
    headline: 'PROCEED',
  },
  'Proceed with Caution': {
    pill: 'bg-amber-500/20 text-amber-200 border-amber-400/40',
    headline: 'PROCEED WITH CAUTION',
  },
  'Pivot / Refine Scope': {
    pill: 'bg-rose-500/20 text-rose-200 border-rose-400/40',
    headline: 'PIVOT / REFINE SCOPE',
  },
};

/**
 * Screen 1 — Investor-Grade Executive Brief answering the 5 critical questions
 * in under 60 seconds: Worth pursuing? Why? Supporting evidence? Biggest risk? Next step?
 */
export const ExecutiveBrief = ({ report }) => {
  const [showFullNarrative, setShowFullNarrative] = useState(false);
  const [showLensDetails, setShowLensDetails] = useState(false);

  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const investor = decision?.investor_intelligence;
  const founder = decision?.founder_intelligence;

  const overall = Number(report?.overall_validation_score ?? report?.scores?.overall ?? 82);
  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const feasibilityScore = Number(report?.scores?.feasibility ?? 84);
  const compCount = Array.isArray(report?.competitor_analysis?.direct_competitors)
    ? report.competitor_analysis.direct_competitors.length
    : Array.isArray(report?.competitors)
      ? report.competitors.length
      : 0;

  const verdict = exec?.verdict || (overall >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidence =
    exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';
  const heroStyle = HERO_THEMES[verdict] || HERO_THEMES['Proceed with Caution'];

  const marketOpportunity =
    demandScore >= 80 ? `High (${demandScore}/100)` : demandScore >= 65 ? `Moderate (${demandScore}/100)` : `Niche (${demandScore}/100)`;
  const competitionLevel =
    compCount >= 4 ? `High (${compCount} Direct)` : compCount >= 2 ? `Moderate (${compCount} Direct)` : 'Emerging';
  const executionDifficulty =
    feasibilityScore >= 82 ? 'Manageable (Fast MVP)' : feasibilityScore >= 68 ? 'Moderate Complexity' : 'High Technical Lift';

  const biggestOpportunity =
    exec?.top_opportunities?.[0] ||
    report?.opportunities?.[0] ||
    report?.swot_analysis?.opportunities?.[0] ||
    'Capture underserved customers seeking simpler, outcome-focused automation.';

  const biggestRisk =
    exec?.top_risks?.[0] ||
    report?.risks?.[0] ||
    report?.swot_analysis?.threats?.[0] ||
    'Validate buyer willingness-to-pay before committing full build budget.';

  const recommendedNext =
    exec?.immediate_next_actions?.[0] ||
    exec?.recommended_first_milestone ||
    report?.recommendations?.[0] ||
    'Run focused discovery interviews and ship a lean core-loop prototype.';

  const thesisRaw = exec?.should_proceed_rationale || report?.executive_summary || report?.summary || '';
  const { summary: thesisLead, remainder: thesisExtra } = extractHeadlineAndSummary(thesisRaw, 2);

  const sourcesCount = Array.isArray(report?.market_analysis?.source_urls)
    ? report.market_analysis.source_urls.length
    : 0;

  const supportingSignals = [
    sourcesCount > 0 ? `${sourcesCount} live market source${sourcesCount > 1 ? 's' : ''} verified` : 'Qualitative directional evidence',
    report?.market_analysis?.cagr || report?.market_analysis?.tam || `Demand Index: ${demandScore}/100`,
    report?.mvp_recommendations?.estimated_mvp_timeline
      ? `Lean MVP: ${report.mvp_recommendations.estimated_mvp_timeline}`
      : `Feasibility: ${feasibilityScore}/100`,
  ];

  const topPriorities =
    Array.isArray(exec?.top_three_priorities) && exec.top_three_priorities.length > 0
      ? exec.top_three_priorities
      : (report?.recommendations || []).slice(0, 3);

  const overviewDistilled = extractHeadlineAndSummary(
    report?.startup_overview || report?.idea_overview || report?.problem_solution_fit || '',
    2
  );

  return (
    <div className="space-y-6">
      {/* 1. DECISION HERO */}
      <section
        aria-label="Executive Decision Hero"
        className="rounded-2xl bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 text-white p-6 sm:p-8 shadow-md space-y-5 print-avoid-break"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2.5">
            <span className={`text-xs sm:text-sm font-extrabold uppercase tracking-wider px-3.5 py-1 rounded-full border ${heroStyle.pill}`}>
              {heroStyle.headline}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/15 text-slate-200">
              Confidence: {confidence}
            </span>
          </div>
          <span className="text-sm font-bold px-3.5 py-1 rounded-full bg-white text-slate-900 tabular-nums">
            Viability: {overall}/100
          </span>
        </div>

        <div className="space-y-2">
          <p className="text-[11px] font-bold uppercase tracking-widest text-blue-300">
            Executive Thesis — Why This Decision?
          </p>
          <p className="text-base sm:text-lg font-medium leading-relaxed text-slate-50 break-words">
            {thesisLead || thesisRaw}
          </p>
          {(thesisExtra || (report?.final_conclusion && report.final_conclusion !== thesisRaw)) && (
            <div className="pt-1">
              {showFullNarrative ? (
                <p className="text-xs sm:text-sm text-slate-300 leading-relaxed break-words">
                  {[thesisExtra, report?.final_conclusion].filter(Boolean).join(' ')}
                </p>
              ) : null}
              <button
                type="button"
                onClick={() => setShowFullNarrative((prev) => !prev)}
                className="text-xs font-semibold text-blue-300 hover:text-blue-200 inline-flex items-center gap-1 mt-1 no-print"
              >
                <span>{showFullNarrative ? 'Show concise thesis' : 'Read full strategic rationale'}</span>
                {showFullNarrative ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
              </button>
            </div>
          )}
        </div>

        {/* Key Supporting Signals */}
        <div className="flex flex-wrap items-center gap-2 pt-1 border-t border-white/10">
          <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1">
            Supporting Signals:
          </span>
          {supportingSignals.map((sig) => (
            <span
              key={sig}
              className="inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1 rounded-lg bg-white/10 text-slate-100 border border-white/10"
            >
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" aria-hidden="true" />
              <span>{sig}</span>
            </span>
          ))}
        </div>
      </section>

      {/* 2. STARTUP EVALUATION SNAPSHOT (7-Dimension Grid) */}
      <Card
        title="Startup Evaluation Snapshot"
        subtitle="Decision summary answering market attractiveness, competition, risk & immediate action"
        icon={Compass}
        iconClassName="text-primary bg-primary-soft border-blue-100"
        className="print-avoid-break"
      >
        <div className="space-y-5">
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 space-y-1">
              <p className="text-[10px] font-bold uppercase tracking-wider text-muted">Decision</p>
              <p className="text-xs sm:text-sm font-bold text-slate-900">{verdict}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 space-y-1">
              <p className="text-[10px] font-bold uppercase tracking-wider text-muted">Confidence</p>
              <p className="text-xs sm:text-sm font-bold text-slate-900">{confidence}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 space-y-1">
              <p className="text-[10px] font-bold uppercase tracking-wider text-muted">Market Opportunity</p>
              <p className="text-xs sm:text-sm font-bold text-success-ink">{marketOpportunity}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 space-y-1">
              <p className="text-[10px] font-bold uppercase tracking-wider text-muted">Competition</p>
              <p className="text-xs sm:text-sm font-bold text-slate-900">{competitionLevel}</p>
            </div>
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 space-y-1 col-span-2 sm:col-span-1">
              <p className="text-[10px] font-bold uppercase tracking-wider text-muted">Execution Lift</p>
              <p className="text-xs sm:text-sm font-bold text-slate-900">{executionDifficulty}</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
            <InsightCard label="Main Opportunity" tone="success">
              {biggestOpportunity}
            </InsightCard>
            <InsightCard label="Main Risk" tone="danger">
              {biggestRisk}
            </InsightCard>
            <InsightCard label="Recommended Next Action" tone="primary">
              {recommendedNext}
            </InsightCard>
          </div>

          {topPriorities.length > 0 && (
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-2">
              <p className="text-[11px] font-bold uppercase tracking-wider text-slate-600">
                Top Priorities (So What Do You Do Next?)
              </p>
              <ol className="space-y-1.5 text-xs sm:text-sm text-slate-800 list-decimal pl-5">
                {topPriorities.map((item, idx) => (
                  <li key={idx} className="leading-relaxed break-words">
                    {item}
                  </li>
                ))}
              </ol>
            </div>
          )}
        </div>
      </Card>

      {/* 3. CONCISE VENTURE POSITIONING + LENS */}
      <Card
        title="Venture Positioning & Business Implications"
        subtitle="Core pain, proposed solution, target buyer, and investor/founder trade-offs"
        icon={Target}
        iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
        className="print-avoid-break"
        headerAction={
          (investor || founder) && (
            <button
              type="button"
              aria-expanded={showLensDetails}
              onClick={() => setShowLensDetails((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-700 hover:text-indigo-900 px-2.5 py-1 rounded-lg bg-indigo-50/80 border border-indigo-200/70 transition no-print"
            >
              <span>{showLensDetails ? 'Hide Deep Dive' : 'Investor & Founder Lens'}</span>
              {showLensDetails ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          )
        }
      >
        <div className="space-y-4">
          {overviewDistilled.summary && (
            <p className="text-sm leading-relaxed text-slate-700 break-words">
              {overviewDistilled.summary}
            </p>
          )}

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <InsightCard label="Problem Solved" icon={Target} tone="danger">
              {report?.problem_statement || 'Target customer pain points.'}
            </InsightCard>
            <InsightCard label="Product Wedge" icon={Lightbulb} tone="warning">
              {report?.proposed_solution || report?.problem_solution_fit || 'Proposed capability.'}
            </InsightCard>
            <InsightCard label="First Buyer" icon={Users} tone="primary">
              {report?.target_customers || 'Primary customer segments.'}
            </InsightCard>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-1">
            <InsightCard
              label="Founder Execution Angle"
              icon={UserCheck}
              tone="neutral"
              footer={
                founder?.lowest_cost_mvp ? (
                  <>
                    <strong className="text-slate-700">Lowest-Cost MVP: </strong>
                    {founder.lowest_cost_mvp}
                  </>
                ) : null
              }
            >
              {founder?.first_customer || report?.target_customers}
            </InsightCard>

            <InsightCard
              label="Investor Readiness & Moat"
              icon={Briefcase}
              tone="neutral"
              footer={
                investor?.competitive_moat ? (
                  <>
                    <strong className="text-slate-700">Primary Moat: </strong>
                    {investor.competitive_moat}
                  </>
                ) : null
              }
            >
              {investor?.investment_readiness ||
                report?.competitor_analysis?.market_gap ||
                'Validated wedge anchored in workflow automation.'}
            </InsightCard>
          </div>

          {showLensDetails && (investor || founder) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-100 print:grid">
              {investor && (
                <div className="space-y-1.5 text-xs text-slate-700">
                  <p className="font-bold uppercase tracking-wider text-slate-500 flex items-center gap-1.5">
                    <Sparkles className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
                    <span>Venture Capital Diligence</span>
                  </p>
                  <p><strong>Market Timing:</strong> {investor.market_timing}</p>
                  <p><strong>Scalability:</strong> {investor.scalability}</p>
                  <p><strong>Capital Efficiency:</strong> {investor.capital_efficiency}</p>
                  <p><strong>Monetization:</strong> {investor.monetization_potential}</p>
                </div>
              )}
              {founder && (
                <div className="space-y-1.5 text-xs text-slate-700">
                  <p className="font-bold uppercase tracking-wider text-slate-500">
                    Fastest Validation &amp; Trade-Offs
                  </p>
                  <p><strong>Fastest Test:</strong> {founder.fastest_validation}</p>
                  <p><strong>Early Revenue:</strong> {founder.early_revenue}</p>
                  {Array.isArray(founder.decision_tradeoffs) && founder.decision_tradeoffs.length > 0 && (
                    <ul className="list-disc pl-4 space-y-1">
                      {founder.decision_tradeoffs.map((t, idx) => (
                        <li key={idx}>{t}</li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default ExecutiveBrief;
