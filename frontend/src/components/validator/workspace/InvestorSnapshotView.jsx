import React from 'react';
import {
  AlertTriangle,
  ArrowRight,
  Award,
  BookOpen,
  CheckCircle2,
  Compass,
  Swords,
  TrendingUp,
} from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard } from '@/components/common/WorkspacePatterns';
import {
  buildEvidenceCardsData,
  enrichCompetitorProfile,
} from '@/utils/intelligenceTransform';

/**
 * Investor Summary Mode — Ultra-crisp 1-screen condensed snapshot built for
 * investor pitches, mentor demos, and rapid recruiter evaluation.
 */
export const InvestorSnapshotView = ({ report, onSwitchToFull }) => {
  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const overall = Number(report?.overall_validation_score ?? report?.scores?.overall ?? 82);
  const demandScore = Number(report?.scores?.market_demand ?? 82);

  const verdict = exec?.verdict || (overall >= 80 ? 'Proceed' : 'Proceed with Caution');
  const confidence =
    exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';

  const marketPotential =
    demandScore >= 80
      ? `High Potential (${demandScore}/100)`
      : demandScore >= 65
        ? `Moderate Potential (${demandScore}/100)`
        : `Niche Segment (${demandScore}/100)`;

  const topRisk =
    exec?.top_risks?.[0] ||
    report?.risks?.[0] ||
    'Validate willingness-to-pay before committing build spend.';

  const nextStep =
    exec?.immediate_next_actions?.[0] ||
    exec?.recommended_first_milestone ||
    report?.recommendations?.[0] ||
    'Run 10 customer validation interviews.';

  const comps = (report?.competitor_analysis?.direct_competitors || report?.competitors || []).slice(0, 3);
  const enrichedComps = comps.map((c, idx) =>
    enrichCompetitorProfile(c, idx, report?.competitor_analysis?.market_gap)
  );
  const evidenceCount = buildEvidenceCardsData(report).length;

  return (
    <div className="space-y-6">
      {/* Condensed Pitch Banner */}
      <div className="rounded-2xl bg-slate-900 text-white p-6 sm:p-8 shadow-md space-y-5 print-avoid-break">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-blue-300">
            <Award className="w-4 h-4" aria-hidden="true" />
            <span>Investor Snapshot • {report?.industry || 'Technology'}</span>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-bold px-3 py-1 rounded-full bg-white text-slate-900">
              Decision: {verdict}
            </span>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white/10 border border-white/20 text-slate-100 tabular-nums">
              Index: {overall}/100 • {confidence} Confidence
            </span>
          </div>
        </div>

        <p className="text-base sm:text-lg font-medium leading-relaxed text-slate-100 break-words">
          {exec?.should_proceed_rationale || report?.executive_summary || ''}
        </p>

        {/* 4 Headline Snapshot Tiles */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 pt-1">
          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-blue-200 flex items-center gap-1.5">
              <Compass className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Decision</span>
            </p>
            <p className="text-sm font-bold text-white">{verdict}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-emerald-200 flex items-center gap-1.5">
              <TrendingUp className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Market</span>
            </p>
            <p className="text-sm font-bold text-white">{marketPotential}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-amber-200 flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Top Risk</span>
            </p>
            <p className="text-xs text-slate-100 leading-snug line-clamp-2 break-words">{topRisk}</p>
          </div>

          <div className="rounded-xl bg-white/10 border border-white/15 p-3.5 space-y-1">
            <p className="text-[11px] font-bold uppercase tracking-wider text-indigo-200 flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
              <span>Next Step</span>
            </p>
            <p className="text-xs text-slate-100 leading-snug line-clamp-2 break-words">{nextStep}</p>
          </div>
        </div>
      </div>

      {/* Supporting Columns: Competitive Edge + Evidence & Launch Wedge */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card
          title="Competitive Landscape & Winning Edge"
          subtitle="Grounded players vs. your primary wedge"
          icon={Swords}
          iconClassName="text-warning bg-warning-soft border-warning-border"
        >
          <div className="space-y-3">
            {report?.competitor_analysis?.market_gap && (
              <InsightCard label="Where You Win" tone="primary">
                {report.competitor_analysis.market_gap}
              </InsightCard>
            )}

            {enrichedComps.length > 0 ? (
              <div className="space-y-2">
                {enrichedComps.map((c) => (
                  <div
                    key={c.name}
                    className="rounded-xl border border-slate-200 bg-slate-50/70 px-3.5 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs"
                  >
                    <div>
                      <span className="font-bold text-slate-900">{c.name}</span>
                      <span className="text-muted ml-2">({c.marketPosition})</span>
                    </div>
                    <span className="font-medium text-slate-700 bg-surface px-2.5 py-0.5 rounded-full border border-slate-200">
                      {c.pricingPosition}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-muted">No direct competitors listed.</p>
            )}
          </div>
        </Card>

        <Card
          title="Evidence Grounding & Launch Scope"
          subtitle="Verified proof basis & lean Day-1 build focus"
          icon={BookOpen}
          iconClassName="text-primary bg-primary-soft border-blue-100"
        >
          <div className="space-y-3">
            <InsightCard label="Evidence Basis" tone="neutral">
              Backed by <strong>{evidenceCount}</strong> retrieved source{evidenceCount === 1 ? '' : 's'} ({confidence} Confidence).{' '}
              {report?.market_analysis?.tam ? `Market sizing: ${report.market_analysis.tam}.` : ''}
            </InsightCard>

            {report?.mvp_recommendations?.core_value_proposition && (
              <InsightCard label={`Lean MVP (${report.mvp_recommendations.estimated_mvp_timeline || '6–8 weeks'})`} tone="success">
                {report.mvp_recommendations.core_value_proposition}
              </InsightCard>
            )}

            {onSwitchToFull && (
              <button
                type="button"
                onClick={onSwitchToFull}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline pt-1 no-print"
              >
                <span>Inspect Full 5-View Intelligence Dossier</span>
                <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
              </button>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default InvestorSnapshotView;
