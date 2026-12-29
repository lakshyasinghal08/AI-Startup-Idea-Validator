import React from 'react';
import {
  AlertTriangle,
  ArrowRight,
  Award,
  BookOpen,
  Calendar,
  Compass,
  Cpu,
  ShieldCheck,
  TrendingUp,
  Users,
} from 'lucide-react';
import Card from '@/components/common/Card';
import {
  FounderNextStepCallout,
  InsightCard,
} from '@/components/common/WorkspacePatterns';
import {
  BusinessHealthScore,
  ConfidenceMeter,
  ExecutionComplexityScale,
  MarketReadinessGauge,
} from '@/components/validator/workspace/DecisionVisuals';
import {
  buildEvidenceCardsData,
  deriveCompetitiveBrief,
} from '@/utils/intelligenceTransform';

/**
 * One-Page Investor & Founder Summary built for Recruiters, Mentors,
 * Demo Presentations, and Investor Diligence Reviews covering all 8 required items.
 */
export const InvestorSnapshotView = ({ report, onSwitchToFull }) => {
  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const founder = decision?.founder_intelligence;

  const overall = Number(report?.overall_validation_score ?? report?.scores?.overall ?? 82);
  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const feasibilityScore = Number(report?.scores?.feasibility ?? 84);

  const startupDecision = exec?.verdict || (overall >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidence =
    exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';

  const topOpportunity =
    exec?.top_opportunities?.[0] ||
    report?.competitor_analysis?.market_gap ||
    report?.opportunities?.[0] ||
    'Capture underserved workflow buyers with a focused product wedge.';

  const topRisk =
    exec?.top_risks?.[0] ||
    report?.risks?.[0] ||
    'Validate willingness-to-pay directly before committing engineering spend.';

  const marketPotential =
    report?.market_analysis?.tam && !String(report.market_analysis.tam).toLowerCase().includes('not available')
      ? `${report.market_analysis.tam}${report.market_analysis?.cagr ? ` (${report.market_analysis.cagr})` : ''}`
      : `High Demand Signal (${demandScore}/100)`;

  const executionDifficulty =
    feasibilityScore >= 82
      ? `Low–Moderate (${report?.mvp_recommendations?.estimated_mvp_timeline || '6–8 weeks MVP'})`
      : feasibilityScore >= 68
        ? `Moderate (${report?.mvp_recommendations?.estimated_mvp_timeline || '8–12 weeks MVP'})`
        : 'High Technical Lift';

  const firstCustomer =
    founder?.first_customer ||
    report?.gtm_strategy?.ideal_customer_profile?.persona_name ||
    report?.target_customers ||
    'Early adopter SMB segment';

  const ninetyDayRec =
    report?.gtm_strategy?.launch_plan?.[1]?.objectives?.[0] ||
    report?.gtm_strategy?.first_100_customers_strategy?.[0]?.execution_tactic ||
    founder?.early_traction ||
    exec?.immediate_next_actions?.[0] ||
    'Convert pilot cohort to initial recurring contracts and validate retention benchmarks.';

  const compBrief = deriveCompetitiveBrief(report);
  const evidenceCount = buildEvidenceCardsData(report).length;

  return (
    <div className="space-y-6 animate-panel-in">
      {/* One-Page Executive Pitch Header */}
      <div className="rounded-2xl bg-slate-900 text-white p-6 sm:p-8 shadow-md space-y-5 print-avoid-break">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-blue-300">
            <Award className="w-4 h-4" aria-hidden="true" />
            <span>One-Page Investor Snapshot • {report?.industry || 'Technology'}</span>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-bold px-3 py-1 rounded-full bg-white text-slate-900">
              Startup Decision: {startupDecision}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/20 text-slate-100 tabular-nums">
              Confidence: {confidence} • Index: {overall}/100
            </span>
          </div>
        </div>

        <p className="text-base sm:text-lg font-medium leading-relaxed text-slate-100 break-words">
          {exec?.should_proceed_rationale || report?.executive_summary || ''}
        </p>

        {/* Required 8 Investor Snapshot Dimensions */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 pt-2 border-t border-white/10">
          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-blue-200 flex items-center gap-1.5">
              <Compass className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Startup Decision</span>
            </p>
            <p className="text-sm font-bold text-white">{startupDecision}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-200 flex items-center gap-1.5">
              <ShieldCheck className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Confidence</span>
            </p>
            <p className="text-sm font-bold text-white">{confidence} ({evidenceCount} sources)</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-200 flex items-center gap-1.5">
              <TrendingUp className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Market Potential</span>
            </p>
            <p className="text-xs font-semibold text-white leading-snug break-words">{marketPotential}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-indigo-200 flex items-center gap-1.5">
              <Cpu className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Execution Complexity</span>
            </p>
            <p className="text-xs font-semibold text-white leading-snug break-words">{executionDifficulty}</p>
          </div>

          <div className="rounded-xl bg-emerald-500/15 border border-emerald-400/25 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-200">
              Top Opportunity
            </p>
            <p className="text-xs text-slate-100 leading-snug break-words">{topOpportunity}</p>
          </div>

          <div className="rounded-xl bg-rose-500/15 border border-rose-400/25 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-rose-200 flex items-center gap-1">
              <AlertTriangle className="w-3 h-3" aria-hidden="true" />
              <span>Biggest Risk</span>
            </p>
            <p className="text-xs text-slate-100 leading-snug break-words">{topRisk}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-blue-200 flex items-center gap-1">
              <Users className="w-3 h-3" aria-hidden="true" />
              <span>First Customer</span>
            </p>
            <p className="text-xs text-slate-100 leading-snug break-words">{firstCustomer}</p>
          </div>

          <div className="rounded-xl bg-blue-500/20 border border-blue-400/30 p-3.5 space-y-1">
            <p className="text-[10px] font-bold uppercase tracking-wider text-blue-200 flex items-center gap-1">
              <Calendar className="w-3 h-3" aria-hidden="true" />
              <span>Recommended Next Step (90-Day Recommendation)</span>
            </p>
            <p className="text-xs text-white font-medium leading-snug break-words">{ninetyDayRec}</p>
          </div>
        </div>
      </div>

      {/* Supporting Decision Gauges */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <MarketReadinessGauge demandScore={demandScore} cagrText={report?.market_analysis?.cagr} />
        <ConfidenceMeter confidence={confidence} sourcesCount={evidenceCount} />
        <ExecutionComplexityScale
          feasibilityScore={feasibilityScore}
          timeline={report?.mvp_recommendations?.estimated_mvp_timeline}
        />
      </div>

      <BusinessHealthScore scores={report?.scores} />

      {/* Competitive Wedge & Full Dossier Action */}
      <Card
        title="Competitive Wedge & Strategic Positioning"
        subtitle="Grounded landscape differentiation"
        icon={BookOpen}
        iconClassName="text-primary bg-primary-soft border-blue-100"
      >
        <div className="space-y-4">
          <InsightCard label="So Where Is YOUR Opportunity?" tone="primary">
            {compBrief.whereIsYourOpportunity}
          </InsightCard>

          <FounderNextStepCallout
            category="Investor & Execution Diligence"
            action={ninetyDayRec}
            steps={[
              founder?.fastest_validation || `Secure 5 design-partner commitments from ${firstCustomer}.`,
              exec?.immediate_next_actions?.[0] || 'Keep MVP scope focused strictly on must-have core workflow proof.',
            ]}
          />

          {onSwitchToFull && (
            <button
              type="button"
              onClick={onSwitchToFull}
              className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline no-print"
            >
              <span>Inspect Full Consulting Dossier</span>
              <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
            </button>
          )}
        </div>
      </Card>
    </div>
  );
};

export default InvestorSnapshotView;
