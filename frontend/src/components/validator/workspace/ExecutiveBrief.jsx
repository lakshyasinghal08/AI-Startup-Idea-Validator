import React, { useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  Briefcase,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  Lightbulb,
  Sparkles,
  Target,
  TrendingUp,
  UserCheck,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';
import {
  FounderNextStepCallout,
  InsightCard,
  SectionInsightFrame,
} from '@/components/common/WorkspacePatterns';
import {
  BusinessHealthScore,
  ConfidenceMeter,
  ExecutionComplexityScale,
  MarketReadinessGauge,
} from '@/components/validator/workspace/DecisionVisuals';
import {
  dedupeUniqueTexts,
  distillConsultingBlock,
  extractHeadlineAndSummary,
} from '@/utils/intelligenceTransform';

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
 * Screen 1 — McKinsey/Bain Consulting Executive Decision Dashboard
 * Engineered for 15-second comprehension answering: Decision, Confidence, Why,
 * Biggest Opportunity, Biggest Risk, Market Readiness, Competition, and Next Step.
 */
export const ExecutiveBrief = ({ report }) => {
  const [showFullRationale, setShowFullRationale] = useState(false);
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

  const marketReadinessLabel =
    demandScore >= 80 ? `High (${demandScore}/100)` : demandScore >= 65 ? `Moderate (${demandScore}/100)` : `Early (${demandScore}/100)`;
  const executionDifficultyLabel =
    feasibilityScore >= 88
      ? `Low (${report?.mvp_recommendations?.estimated_mvp_timeline || '4–6w'})`
      : feasibilityScore >= 76
        ? `Manageable (${report?.mvp_recommendations?.estimated_mvp_timeline || '6–8w'})`
        : `Moderate–High (${report?.mvp_recommendations?.estimated_mvp_timeline || '8–12w'})`;
  const competitionLevel =
    compCount >= 4 ? `High (${compCount} Direct)` : compCount >= 2 ? `Moderate (${compCount} Direct)` : 'Emerging Niche';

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

  const topPriorities = dedupeUniqueTexts(
    Array.isArray(exec?.top_three_priorities) && exec.top_three_priorities.length > 0
      ? exec.top_three_priorities
      : report?.recommendations || [],
    3
  );

  const consultingOverview = distillConsultingBlock(
    report?.startup_overview || report?.idea_overview || report?.problem_solution_fit || '',
    recommendedNext
  );

  return (
    <div className="space-y-6 animate-panel-in">
      {/* 1. INTEGRATED 15-SECOND DECISION DASHBOARD (All 8 core metrics in first screen) */}
      <section
        aria-label="Executive Decision Dashboard"
        className="rounded-2xl bg-gradient-to-br from-slate-900 via-slate-900 to-slate-800 text-white p-6 sm:p-8 shadow-md space-y-6 print-avoid-break"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className={`text-xs sm:text-sm font-extrabold uppercase tracking-wider px-3.5 py-1 rounded-full border ${heroStyle.pill}`}>
              {heroStyle.headline}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/15 text-slate-200">
              Confidence: {confidence}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/15 text-slate-200">
              Market Opportunity: {marketReadinessLabel}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/15 text-slate-200">
              Execution Difficulty: {executionDifficultyLabel}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/15 text-slate-200">
              Competition: {competitionLevel}
            </span>
          </div>
          <span className="text-sm font-bold px-3.5 py-1 rounded-full bg-white text-slate-900 tabular-nums">
            Health Index: {overall}/100
          </span>
        </div>

        <div className="space-y-2">
          <p className="text-[11px] font-bold uppercase tracking-widest text-blue-300">
            Executive Verdict — Should You Build This &amp; Why?
          </p>
          <p className="text-base sm:text-lg font-medium leading-relaxed text-slate-50 break-words">
            {thesisLead || thesisRaw}
          </p>
          {(thesisExtra || (report?.final_conclusion && report.final_conclusion !== thesisRaw)) && (
            <div className="pt-1">
              {showFullRationale && (
                <p className="text-xs sm:text-sm text-slate-300 leading-relaxed break-words">
                  {[thesisExtra, report?.final_conclusion].filter(Boolean).join(' ')}
                </p>
              )}
              <button
                type="button"
                onClick={() => setShowFullRationale((prev) => !prev)}
                className="text-xs font-semibold text-blue-300 hover:text-blue-200 inline-flex items-center gap-1 mt-1 no-print"
              >
                <span>{showFullRationale ? 'Show executive summary only' : 'Read full rationale'}</span>
                {showFullRationale ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
              </button>
            </div>
          )}
        </div>

        {/* Unified 3-Pillar Consulting Matrix inside Hero (Top Opportunity / Main Risk / Recommended Next Step) */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 pt-2 border-t border-white/10">
          <div className="rounded-xl bg-emerald-500/10 border border-emerald-400/25 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-300 flex items-center gap-1.5">
              <TrendingUp className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Top Opportunity</span>
            </p>
            <p className="text-xs text-slate-100 leading-relaxed break-words">{biggestOpportunity}</p>
          </div>

          <div className="rounded-xl bg-rose-500/10 border border-rose-400/25 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-rose-300 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Main Risk</span>
            </p>
            <p className="text-xs text-slate-100 leading-relaxed break-words">{biggestRisk}</p>
          </div>

          <div className="rounded-xl bg-blue-500/15 border border-blue-400/30 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-blue-200 flex items-center gap-1.5">
              <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Recommended Next Step</span>
            </p>
            <p className="text-xs text-white font-medium leading-relaxed break-words">{recommendedNext}</p>
          </div>
        </div>
      </section>

      {/* 2. DECISION TELEMETRY GAUGES (Readiness / Confidence / Complexity / Health Score) */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MarketReadinessGauge
          demandScore={demandScore}
          cagrText={report?.market_analysis?.cagr || report?.market_analysis?.tam}
        />
        <ConfidenceMeter confidence={confidence} sourcesCount={sourcesCount} />
        <ExecutionComplexityScale
          feasibilityScore={feasibilityScore}
          timeline={report?.mvp_recommendations?.estimated_mvp_timeline}
        />
      </div>

      <BusinessHealthScore scores={report?.scores} />

      {/* 3. CONSULTING STORYLINE: PROBLEM -> CUSTOMERS -> SOLUTION -> WHY IT MATTERS -> ACTION */}
      <Card
        title="Strategic Assessment — Problem, Fit & Founder Actions"
        subtitle="Distilled key insights, strategic implications, and immediate execution priorities"
        icon={Compass}
        iconClassName="text-primary bg-primary-soft border-blue-100"
        className="print-avoid-break"
        headerAction={
          (investor || founder) && (
            <button
              type="button"
              aria-expanded={showLensDetails}
              onClick={() => setShowLensDetails((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-700 hover:text-indigo-900 px-2.5 py-1 rounded-lg bg-indigo-50/80 border border-indigo-200/70 transition no-print"
            >
              <span>{showLensDetails ? 'Hide Investor/Founder Lens' : 'Investor & Founder Lens'}</span>
              {showLensDetails ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          )
        }
      >
        <div className="space-y-5">
          <SectionInsightFrame
            title="Venture Fit & Positioning Thesis"
            executiveSummary={consultingOverview.headline}
            keyInsights={consultingOverview.keyInsights}
            businessMeaning={
              investor?.investment_readiness ||
              report?.competitor_analysis?.market_gap ||
              'Early wedge captures high-frequency buyer workflow friction with faster ROI.'
            }
            evidence={
              sourcesCount > 0
                ? `${sourcesCount} independent web source(s) plus ${compCount} benchmarked competitor(s).`
                : 'Directional internal synthesis; verify buyer pricing sensitivity via live discovery.'
            }
            recommendedAction={recommendedNext}
            confidence={confidence}
          />

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <InsightCard label="Problem Statement" icon={Target} tone="danger">
              {extractHeadlineAndSummary(report?.problem_statement || 'Target customer pain points.', 1).summary}
            </InsightCard>
            <InsightCard label="Target Buyer Profile" icon={Users} tone="primary">
              {extractHeadlineAndSummary(report?.target_customers || 'Primary buyer segments.', 1).summary}
            </InsightCard>
            <InsightCard label="Proposed Product Wedge" icon={Lightbulb} tone="warning">
              {extractHeadlineAndSummary(report?.proposed_solution || report?.problem_solution_fit || 'Proposed solution.', 1).summary}
            </InsightCard>
          </div>

          {topPriorities.length > 0 && (
            <div className="rounded-xl border border-blue-200/80 bg-primary-soft/50 p-4 space-y-2">
              <p className="text-[11px] font-bold uppercase tracking-wider text-primary flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
                <span>Core Strategic Priorities</span>
              </p>
              <ol className="space-y-1.5 text-xs sm:text-sm text-slate-800 list-decimal pl-5">
                {topPriorities.map((item, idx) => (
                  <li key={idx} className="leading-relaxed break-words font-medium">
                    {item}
                  </li>
                ))}
              </ol>
            </div>
          )}

          {/* Progressive Investor & Founder Lens */}
          {showLensDetails && (investor || founder) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-3 border-t border-slate-100 print:grid animate-panel-in">
              {investor && (
                <InsightCard label="Investor Diligence Perspective" icon={Briefcase} tone="neutral">
                  <div className="space-y-1 text-xs">
                    <p><strong>Market Timing:</strong> {investor.market_timing}</p>
                    <p><strong>Scalability:</strong> {investor.scalability}</p>
                    <p><strong>Capital Efficiency:</strong> {investor.capital_efficiency}</p>
                    <p><strong>Primary Moat:</strong> {investor.competitive_moat}</p>
                  </div>
                </InsightCard>
              )}
              {founder && (
                <InsightCard label="Founder Execution & Trade-Offs" icon={UserCheck} tone="neutral">
                  <div className="space-y-1 text-xs">
                    <p><strong>First Customer:</strong> {founder.first_customer}</p>
                    <p><strong>Fastest Test:</strong> {founder.fastest_validation}</p>
                    <p><strong>Lowest-Cost MVP:</strong> {founder.lowest_cost_mvp}</p>
                    {Array.isArray(founder.decision_tradeoffs) && founder.decision_tradeoffs.length > 0 && (
                      <p className="pt-1 flex items-start gap-1">
                        <Sparkles className="w-3.5 h-3.5 text-primary flex-shrink-0 mt-0.5" aria-hidden="true" />
                        <span>{founder.decision_tradeoffs[0]}</span>
                      </p>
                    )}
                  </div>
                </InsightCard>
              )}
            </div>
          )}

          <FounderNextStepCallout
            category="Validate Assumptions & Customer Pull"
            action={recommendedNext}
            steps={[
              founder?.fastest_validation || `Interview 10–15 target buyers (${report?.target_customers || 'early adopters'}) before expanding build scope.`,
              exec?.critical_assumptions_to_validate?.[0] || 'Confirm willingness-to-pay against incumbent friction with a clickable pilot.',
            ]}
          />
        </div>
      </Card>
    </div>
  );
};

export default ExecutiveBrief;
