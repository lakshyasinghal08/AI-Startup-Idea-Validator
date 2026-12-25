import React, { useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  Briefcase,
  Calendar,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  ExternalLink,
  Gauge,
  Layers,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  UserCheck,
} from 'lucide-react';
import Card from '@/components/common/Card';

const VERDICT_BADGES = {
  Proceed: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  'Proceed with Caution': 'bg-amber-50 text-amber-800 border-amber-200',
  'Pivot / Refine Scope': 'bg-rose-50 text-rose-800 border-rose-200',
};

const TIER_COLORS = {
  5: 'bg-emerald-500',
  4: 'bg-blue-500',
  3: 'bg-indigo-500',
  2: 'bg-amber-500',
  1: 'bg-rose-500',
};

const RATING_PILLS = {
  High: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  'Moderate-High': 'bg-blue-50 text-blue-700 border-blue-200',
  Moderate: 'bg-slate-100 text-slate-700 border-slate-200',
  'Low-Moderate': 'bg-amber-50 text-amber-800 border-amber-200',
  Low: 'bg-rose-50 text-rose-700 border-rose-200',
};

const PRIORITY_STYLES = {
  'P0 Critical': 'bg-rose-50 text-rose-700 border-rose-200',
  'P1 High': 'bg-blue-50 text-blue-700 border-blue-200',
  'P2 Medium': 'bg-slate-100 text-slate-700 border-slate-200',
};

/**
 * 1. Single-screen Executive Summary answering: Worth pursuing? Why?
 * Biggest opportunity, biggest risk, market attractiveness, next action & confidence.
 */
export const ExecutiveSummaryBrief = ({ report }) => {
  const [showTransparency, setShowTransparency] = useState(false);
  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const verdict = exec?.verdict || (demandScore >= 80 ? 'Proceed with Caution' : 'Validate Scope First');
  const confidence = exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';
  const verdictStyle = VERDICT_BADGES[verdict] || VERDICT_BADGES['Proceed with Caution'];

  const sourceUrls = Array.isArray(report?.market_analysis?.source_urls)
    ? report.market_analysis.source_urls.filter((u) => typeof u === 'string' && u.startsWith('http'))
    : [];
  const missingEvidence = Array.isArray(report?.market_analysis?.missing_evidence)
    ? report.market_analysis.missing_evidence.filter(Boolean)
    : [];
  const criticalAssumptions = Array.isArray(exec?.critical_assumptions_to_validate)
    ? exec.critical_assumptions_to_validate.filter(Boolean)
    : [];
  const evidenceNote =
    report?.market_analysis?.evidence_note ||
    (sourceUrls.length > 0
      ? `Confidence rated "${confidence}" based on ${sourceUrls.length} retrieved market source(s) and cross-agent synthesis.`
      : `Confidence rated "${confidence}". Live web source links were limited; treat numeric projections as directional hypotheses.`);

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

  const marketAttractiveness =
    report?.market_analysis?.cagr ||
    report?.market_analysis?.tam ||
    (demandScore >= 80 ? 'Strong Demand Signal' : 'Developing Niche');

  return (
    <Card
      title="1. Executive Summary"
      subtitle="Investor-grade viability thesis and immediate strategic takeaway"
      icon={Compass}
      iconClassName="text-blue-600 bg-blue-50 border-blue-100"
      className="print-avoid-break"
      headerAction={
        <div className="flex flex-wrap items-center gap-2">
          <span className={`text-xs font-bold px-3 py-1 rounded-full border ${verdictStyle}`}>
            {verdict}
          </span>
          <span className="text-[11px] font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
            Confidence: {confidence}
          </span>
        </div>
      }
    >
      <div className="space-y-4">
        <p className="text-sm sm:text-[15px] leading-relaxed text-slate-800 font-medium break-words">
          {exec?.should_proceed_rationale || report?.executive_summary || report?.summary}
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-800">
              Biggest Opportunity
            </p>
            <p className="text-xs text-slate-800 leading-relaxed break-words">{biggestOpportunity}</p>
          </div>

          <div className="rounded-xl border border-rose-200/80 bg-rose-50/40 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-rose-800">
              Biggest Risk
            </p>
            <p className="text-xs text-slate-800 leading-relaxed break-words">{biggestRisk}</p>
          </div>

          <div className="rounded-xl border border-blue-200/80 bg-blue-50/40 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-blue-800">
              Market Attractiveness
            </p>
            <p className="text-xs text-slate-800 leading-relaxed break-words">{marketAttractiveness}</p>
          </div>

          <div className="rounded-xl border border-indigo-200/80 bg-indigo-50/40 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-indigo-800">
              Recommended Next Action
            </p>
            <p className="text-xs text-slate-800 leading-relaxed break-words">{recommendedNext}</p>
          </div>
        </div>

        {/* AI Transparency & Evidence Drawer */}
        <div className="border-t border-slate-200/80 pt-3">
          <button
            type="button"
            onClick={() => setShowTransparency((prev) => !prev)}
            aria-expanded={showTransparency}
            aria-controls="ai-transparency-panel"
            className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 hover:text-blue-700 transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 rounded-md px-1 py-0.5"
          >
            <BookOpen className="w-3.5 h-3.5 text-blue-600" aria-hidden="true" />
            <span>
              Sources, Confidence &amp; Missing Evidence
              {sourceUrls.length > 0 ? ` (${sourceUrls.length})` : ''}
            </span>
            {showTransparency ? (
              <ChevronUp className="w-3.5 h-3.5 text-slate-500 no-print" aria-hidden="true" />
            ) : (
              <ChevronDown className="w-3.5 h-3.5 text-slate-500 no-print" aria-hidden="true" />
            )}
          </button>

          <div
            id="ai-transparency-panel"
            className={`${
              showTransparency ? 'block' : 'hidden print:block'
            } mt-3 rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-3 text-xs text-slate-700`}
          >
            <div className="space-y-1">
              <p className="text-[11px] font-bold uppercase tracking-wider text-slate-600">
                Why This Confidence ({confidence})
              </p>
                <p className="leading-relaxed text-slate-700">{evidenceNote}</p>
              </div>

              {sourceUrls.length > 0 && (
                <div className="space-y-1.5">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-slate-600">
                    Supporting Web Sources
                  </p>
                  <ul className="flex flex-wrap gap-2">
                    {sourceUrls.map((url) => {
                      let label = url;
                      try {
                        label = new URL(url).hostname.replace(/^www\./, '');
                      } catch {
                        label = url;
                      }
                      return (
                        <li key={url}>
                          <a
                            href={url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-medium text-blue-700 hover:bg-blue-50 hover:border-blue-200 transition-colors"
                          >
                            <span>{label}</span>
                            <ExternalLink className="w-3 h-3" aria-hidden="true" />
                          </a>
                        </li>
                      );
                    })}
                  </ul>
                </div>
              )}

              {(missingEvidence.length > 0 || criticalAssumptions.length > 0) && (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                  {missingEvidence.length > 0 && (
                    <div className="rounded-lg border border-amber-200/80 bg-amber-50/50 p-3 space-y-1">
                      <p className="text-[11px] font-bold uppercase tracking-wider text-amber-800">
                        Missing Evidence &amp; Gaps
                      </p>
                      <ul className="list-disc pl-4 space-y-1 text-slate-700">
                        {missingEvidence.map((gap, idx) => (
                          <li key={idx}>{gap}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {criticalAssumptions.length > 0 && (
                    <div className="rounded-lg border border-slate-200 bg-white p-3 space-y-1">
                      <p className="text-[11px] font-bold uppercase tracking-wider text-slate-700">
                        Critical Assumptions to Verify
                      </p>
                      <ul className="list-disc pl-4 space-y-1 text-slate-700">
                        {criticalAssumptions.slice(0, 4).map((item, idx) => (
                          <li key={idx}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
          </div>
        </div>
      </div>
    </Card>
  );
};

/**
 * 3. Collapsible Opportunity Snapshot surfacing Investor Readiness & Founder Highlights.
 */
export const OpportunitySnapshotCard = ({ report }) => {
  const [expanded, setExpanded] = useState(false);
  const decision = report?.strategic_decision;
  const investor = decision?.investor_intelligence;
  const founder = decision?.founder_intelligence;

  if (!investor && !founder && !report?.competitor_analysis?.market_gap) {
    return null;
  }

  return (
    <Card
      title="3. Opportunity Snapshot"
      subtitle="At-a-glance Founder execution angle and Investor diligence thesis"
      icon={Sparkles}
      iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      className="print-avoid-break"
      headerAction={
        (investor || founder) && (
          <button
            type="button"
            onClick={() => setExpanded((prev) => !prev)}
            className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-700 hover:text-indigo-900 px-2.5 py-1 rounded-lg bg-indigo-50/80 border border-indigo-200/70 transition no-print"
          >
            <span>{expanded ? 'Hide Deep Dive' : 'Investor & Founder Lens'}</span>
            {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        )
      }
    >
      <div className="space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-1.5">
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-700">
              <UserCheck className="w-3.5 h-3.5 text-emerald-600" aria-hidden="true" />
              <span>Founder Path (First Customer &amp; Lean MVP)</span>
            </div>
            <p className="text-xs sm:text-sm text-slate-800 leading-relaxed break-words">
              {founder?.first_customer || report?.target_customers}
            </p>
            {founder?.lowest_cost_mvp && (
              <p className="text-xs text-slate-600 pt-1 break-words">
                <span className="font-semibold text-slate-700">Lowest-Cost MVP: </span>
                {founder.lowest_cost_mvp}
              </p>
            )}
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-1.5">
            <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-700">
              <Briefcase className="w-3.5 h-3.5 text-blue-600" aria-hidden="true" />
              <span>Investor Thesis (Moat &amp; Readiness)</span>
            </div>
            <p className="text-xs sm:text-sm text-slate-800 leading-relaxed break-words">
              {investor?.investment_readiness ||
                report?.competitor_analysis?.market_gap ||
                'Validated wedge anchored in workflow automation.'}
            </p>
            {investor?.competitive_moat && (
              <p className="text-xs text-slate-600 pt-1 break-words">
                <span className="font-semibold text-slate-700">Primary Moat: </span>
                {investor.competitive_moat}
              </p>
            )}
          </div>
        </div>

        {(expanded || false) && (investor || founder) && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-slate-100">
            {investor && (
              <div className="space-y-2 text-xs text-slate-700">
                <p className="font-bold uppercase tracking-wider text-slate-500">Venture Capital Diligence</p>
                <p className="break-words"><strong className="text-slate-800">Market Timing:</strong> {investor.market_timing}</p>
                <p className="break-words"><strong className="text-slate-800">Scalability:</strong> {investor.scalability}</p>
                <p className="break-words"><strong className="text-slate-800">Capital Efficiency:</strong> {investor.capital_efficiency}</p>
                <p className="break-words"><strong className="text-slate-800">Monetization:</strong> {investor.monetization_potential}</p>
              </div>
            )}
            {founder && (
              <div className="space-y-2 text-xs text-slate-700">
                <p className="font-bold uppercase tracking-wider text-slate-500">Key Trade-Offs &amp; Fast Validation</p>
                <p className="break-words"><strong className="text-slate-800">Fastest Test:</strong> {founder.fastest_validation}</p>
                <p className="break-words"><strong className="text-slate-800">Early Revenue:</strong> {founder.early_revenue}</p>
                {Array.isArray(founder.decision_tradeoffs) && founder.decision_tradeoffs.length > 0 && (
                  <ul className="list-disc pl-4 space-y-1">
                    {founder.decision_tradeoffs.map((t, idx) => (
                      <li key={idx} className="break-words">{t}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </Card>
  );
};

/**
 * Purposeful minimal visual bar comparing TAM -> SAM -> SOM hierarchy.
 */
export const MarketOpportunityVisual = ({ marketMetrics, demandScore }) => {
  const barWidths = ['w-full', 'w-3/5', 'w-1/4', 'w-2/3'];
  const barColors = ['bg-slate-400', 'bg-blue-500', 'bg-emerald-500', 'bg-indigo-500'];

  return (
    <div className="rounded-xl border border-slate-200/90 bg-slate-50/70 p-4 space-y-3 print-avoid-break">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-600">
          <TrendingUp className="w-3.5 h-3.5 text-emerald-600" aria-hidden="true" />
          <span>Market Opportunity Funnel Indicator</span>
        </div>
        <span className="text-xs font-semibold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 rounded-full">
          Demand Signal: {demandScore}/100
        </span>
      </div>
      <div className="space-y-2.5">
        {marketMetrics.slice(0, 3).map((metric, idx) => (
          <div key={metric.label} className="space-y-1">
            <div className="flex items-baseline justify-between gap-2 text-xs">
              <span className="font-semibold text-slate-700">{metric.label.split('•')[0].trim()}</span>
              <span className="font-bold text-slate-900 tabular-nums">
                {metric.info.headline || 'Qualitative Scale'}
              </span>
            </div>
            <div className="h-2 w-full bg-slate-200/80 rounded-full overflow-hidden">
              <div className={`h-full rounded-full ${barWidths[idx]} ${barColors[idx]}`} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * 7. Qualitative 11-Dimension Business Scorecard with visual 5-segment tier bars.
 */
export const BusinessScorecardSection = ({ scorecard = [] }) => {
  if (!Array.isArray(scorecard) || scorecard.length === 0) return null;

  return (
    <Card
      title="7. Business Scorecard"
      subtitle="Qualitative venture viability indicators backed by upstream evidence — zero fabricated precision"
      icon={Gauge}
      iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
        {scorecard.map((item, idx) => {
          const level = Math.max(1, Math.min(5, Number(item.tier_level) || 3));
          const barColor = TIER_COLORS[level] || TIER_COLORS[3];
          return (
            <div
              key={idx}
              className="rounded-xl border border-slate-200/90 bg-slate-50/60 p-4 space-y-2 print-avoid-break"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs sm:text-sm font-bold text-slate-900 break-words">
                  {item.dimension}
                </span>
                <span
                  className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border whitespace-nowrap ${
                    RATING_PILLS[item.rating] || RATING_PILLS.Moderate
                  }`}
                >
                  {item.rating}
                </span>
              </div>

              {/* Minimal 5-segment visual meter */}
              <div className="grid grid-cols-5 gap-1" aria-label={`${item.dimension}: ${level} of 5`}>
                {[1, 2, 3, 4, 5].map((seg) => (
                  <div
                    key={seg}
                    className={`h-1.5 rounded-full ${seg <= level ? barColor : 'bg-slate-200'}`}
                  />
                ))}
              </div>

              <p className="text-xs text-slate-600 leading-relaxed break-words">{item.explanation}</p>
            </div>
          );
        })}
      </div>
    </Card>
  );
};

/**
 * 11. Priority Action Plan ("What should I do first?") with ranking & visual impact tags.
 */
export const PriorityActionMatrix = ({ decisions = [], fallbackRecommendations = [] }) => {
  const hasDecisions = Array.isArray(decisions) && decisions.length > 0;

  return (
    <Card
      title="11. Priority Action Plan — What Should I Do First?"
      subtitle="Highest-leverage actions ranked by business impact, implementation difficulty, time, risk & confidence"
      icon={Layers}
      iconClassName="text-blue-600 bg-blue-50 border-blue-100"
    >
      {hasDecisions ? (
        <div className="space-y-3">
          {decisions.map((dec) => (
            <div
              key={dec.rank}
              className="rounded-xl border border-slate-200 bg-white p-4 space-y-2.5 print-avoid-break"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-slate-900 text-white text-xs font-bold">
                    {dec.rank}
                  </span>
                  <span
                    className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
                      PRIORITY_STYLES[dec.priority] || PRIORITY_STYLES['P1 High']
                    }`}
                  >
                    {dec.priority}
                  </span>
                </div>
                <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-600">
                  <span className="px-2 py-0.5 rounded bg-slate-100">
                    Difficulty: <strong>{dec.technical_complexity}</strong>
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-100">
                    Time: <strong>{dec.time_to_build}</strong>
                  </span>
                  <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-200/70">
                    Confidence: <strong>{dec.confidence}</strong>
                  </span>
                </div>
              </div>

              <p className="text-sm font-semibold text-slate-900 break-words">
                {dec.recommendation}
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-slate-600 pt-2 border-t border-slate-100">
                <p className="break-words">
                  <span className="font-semibold text-slate-700">Why &amp; Evidence: </span>
                  {dec.evidence}
                </p>
                <p className="break-words">
                  <span className="font-semibold text-emerald-800">Business Impact: </span>
                  {dec.business_impact}
                </p>
                <p className="break-words">
                  <span className="font-semibold text-slate-700">Reasoning: </span>
                  {dec.reasoning}
                </p>
                <p className="break-words">
                  <span className="font-semibold text-rose-700">Risk to Watch: </span>
                  {dec.risk}
                </p>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <ul className="space-y-2.5 text-sm text-slate-700">
          {(fallbackRecommendations || []).map((rec, idx) => (
            <li key={idx} className="rounded-lg border border-slate-200 bg-slate-50/70 p-3 break-words">
              <strong className="text-blue-700">Priority {idx + 1}:</strong> {rec}
            </li>
          ))}
        </ul>
      )}
    </Card>
  );
};

/**
 * 12. Visual Next 7 / 30 / 90 Day & Future Growth Execution Roadmap.
 */
export const ExecutionRoadmapTimeline = ({ report }) => {
  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const founder = decision?.founder_intelligence;
  const mvp = report?.mvp_recommendations;
  const gtm = report?.gtm_strategy;

  const next7Days =
    founder?.highest_leverage_actions?.[0] ||
    exec?.immediate_next_actions?.[0] ||
    exec?.critical_assumptions_to_validate?.[0] ||
    'Conduct 10 focused discovery interviews with target buyers to verify pain urgency and pricing tolerance.';

  const next30Days =
    founder?.fastest_validation ||
    mvp?.recommended_development_priority?.[0]?.focus ||
    exec?.recommended_first_milestone ||
    'Ship core MVP workflow loop and onboard initial 5-10 design-partner users.';

  const next90Days =
    gtm?.launch_plan?.[1]?.objectives?.[0] ||
    gtm?.first_100_customers_strategy?.[0]?.execution_tactic ||
    founder?.early_traction ||
    'Convert early beta cohort to recurring paid plans and hit initial retention benchmarks.';

  const futureGrowth =
    gtm?.growth_roadmap?.[0]?.milestone ||
    decision?.investor_intelligence?.growth_potential ||
    report?.opportunities?.[0] ||
    'Expand into adjacent segments and deepen data network effects once unit economics hold.';

  const milestones = [
    { window: 'Next 7 Days', label: 'Validate Demand', action: next7Days, badge: 'bg-blue-50 text-blue-700 border-blue-200' },
    { window: 'Next 30 Days', label: 'Build & Pilot MVP', action: next30Days, badge: 'bg-indigo-50 text-indigo-700 border-indigo-200' },
    { window: 'Next 90 Days', label: 'First Paying Traction', action: next90Days, badge: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
    { window: 'Future Growth', label: 'Scale & Moat', action: futureGrowth, badge: 'bg-slate-100 text-slate-700 border-slate-200' },
  ];

  return (
    <Card
      title="12. Next 7-30-90 Day Execution Roadmap"
      subtitle="Sequenced concrete milestones from rapid demand validation to scalable traction"
      icon={Calendar}
      iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
      className="print-avoid-break"
    >
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5">
        {milestones.map((step, idx) => (
          <div
            key={step.window}
            className="rounded-xl border border-slate-200/90 bg-slate-50/70 p-4 flex flex-col justify-between gap-2.5"
          >
            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className={`text-[11px] font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-full border ${step.badge}`}>
                  {step.window}
                </span>
                {idx < milestones.length - 1 && (
                  <ArrowRight className="w-3.5 h-3.5 text-slate-300 hidden lg:block" aria-hidden="true" />
                )}
              </div>
              <p className="text-xs font-bold text-slate-900">{step.label}</p>
              <p className="text-xs text-slate-700 leading-relaxed break-words">{step.action}</p>
            </div>
          </div>
        ))}
      </div>
    </Card>
  );
};

/**
 * 10. Combined Cross-Agent Consistency, Critical Assumptions & Risks Card.
 */
export const RisksAndAssumptionsSection = ({ report }) => {
  const decision = report?.strategic_decision;
  const consistency = decision?.consistency_report;
  const issues = Array.isArray(consistency?.issues) ? consistency.issues : [];
  const assumptions = decision?.executive_decision?.critical_assumptions_to_validate || [];
  const risks = report?.risks || report?.potential_risks || report?.business_risks || [];

  return (
    <Card
      title="10. Risks & Critical Assumptions"
      subtitle="Key execution hurdles, cross-agent consistency checks, and hypotheses to test before scaling"
      icon={ShieldAlert}
      iconClassName="text-rose-600 bg-rose-50 border-rose-100"
      headerAction={
        consistency && (
          <span
            className={`inline-flex items-center gap-1.5 text-[11px] font-semibold px-2.5 py-1 rounded-full border ${
              consistency.is_consistent !== false
                ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                : 'bg-amber-50 text-amber-800 border-amber-200'
            }`}
          >
            {consistency.is_consistent !== false ? (
              <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" />
            )}
            <span>
              {consistency.is_consistent !== false
                ? 'Cross-Agent Aligned'
                : `${issues.length} Consistency Check${issues.length > 1 ? 's' : ''}`}
            </span>
          </span>
        )
      }
    >
      <div className="space-y-5">
        {issues.length > 0 && (
          <div className="rounded-xl border border-amber-200 bg-amber-50/50 p-4 space-y-2.5">
            <p className="text-xs font-bold uppercase tracking-wider text-amber-900">
              Cross-Agent Consistency Notes
            </p>
            <div className="space-y-2">
              {issues.map((iss, idx) => (
                <div key={idx} className="text-xs text-slate-800 space-y-0.5 break-words">
                  <p>
                    <strong className="text-amber-950">{iss.area} ({iss.severity}):</strong> {iss.conflict_description}
                  </p>
                  <p className="text-slate-600">
                    <strong className="text-emerald-800">Recommended Alignment:</strong> {iss.resolution}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          <div className="space-y-2.5">
            <h4 className="text-xs font-bold uppercase tracking-wider text-rose-800">
              Execution &amp; Market Risks
            </h4>
            <ul className="text-xs sm:text-sm text-slate-700 space-y-2 list-disc pl-4">
              {risks.map((risk, idx) => (
                <li key={idx} className="leading-relaxed break-words">{risk}</li>
              ))}
            </ul>
          </div>

          <div className="space-y-2.5">
            <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-800">
              Critical Assumptions to Validate First
            </h4>
            <ul className="text-xs sm:text-sm text-slate-700 space-y-2 list-disc pl-4">
              {(assumptions.length > 0
                ? assumptions
                : [
                    'Verify buyers experience this problem weekly and will pay at target price.',
                    'Confirm v1 MVP delivers reliable quality with minimal onboarding.',
                  ]
              ).map((item, idx) => (
                <li key={idx} className="leading-relaxed break-words">{item}</li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </Card>
  );
};

/**
 * Purposeful competitive positioning & customer segment visual strip for Market & Competitors tab.
 */
export const CompetitivePositioningVisual = ({ competitors = [], startupName = 'Your Venture', segments = [] }) => {
  if (!Array.isArray(competitors) || competitors.length === 0) return null;

  return (
    <div className="rounded-xl border border-slate-200/90 bg-slate-50/70 p-4 space-y-3 print-avoid-break">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-xs font-bold uppercase tracking-wider text-slate-600">
          Competitive Positioning Map (Price &amp; Segment Wedge)
        </p>
        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
          {competitors.length} Grounded Player{competitors.length > 1 ? 's' : ''}
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
        {competitors.slice(0, 5).map((comp, idx) => {
          const name = typeof comp === 'string' ? comp : comp.name || `Competitor ${idx + 1}`;
          const pos = typeof comp === 'object' ? comp.market_position || 'Incumbent' : 'Market Player';
          const price = typeof comp === 'object' ? comp.pricing || 'Pricing unverified' : 'N/A';
          return (
            <div key={idx} className="rounded-lg border border-slate-200 bg-white px-3 py-2.5 space-y-1">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-slate-900 break-words">{name}</span>
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
                  {pos}
                </span>
              </div>
              <p className="text-[11px] text-slate-600 break-words">{price}</p>
            </div>
          );
        })}

        <div className="rounded-lg border border-blue-200 bg-blue-50/70 px-3 py-2.5 space-y-1">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold text-blue-900 break-words">{startupName}</span>
            <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-600 text-white">
              Target Wedge
            </span>
          </div>
          <p className="text-[11px] text-blue-900/80">Lower-friction &amp; specialized workflow fit</p>
        </div>
      </div>

      {Array.isArray(segments) && segments.length > 0 && (
        <div className="pt-2 border-t border-slate-200/70 flex flex-wrap items-center gap-1.5">
          <span className="text-[11px] font-semibold text-slate-500 mr-1">Customer Segments:</span>
          {segments.slice(0, 4).map((seg, idx) => (
            <span
              key={idx}
              className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-white text-slate-700 border border-slate-200"
            >
              {typeof seg === 'string' ? seg : seg.segment}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};
