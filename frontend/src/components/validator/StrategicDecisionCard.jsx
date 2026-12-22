import React, { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  Compass,
  Gauge,
  Layers,
  ShieldCheck,
} from 'lucide-react';
import Card from '@/components/common/Card';

const VERDICT_STYLES = {
  Proceed: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  'Proceed with Caution': 'bg-amber-50 text-amber-800 border-amber-200',
  'Pivot / Refine Scope': 'bg-rose-50 text-rose-800 border-rose-200',
};

const RATING_BADGES = {
  High: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  'Moderate-High': 'bg-blue-50 text-blue-700 border-blue-200',
  Moderate: 'bg-slate-100 text-slate-700 border-slate-200',
  'Low-Moderate': 'bg-amber-50 text-amber-800 border-amber-200',
  Low: 'bg-rose-50 text-rose-700 border-rose-200',
};

const PRIORITY_BADGES = {
  'P0 Critical': 'bg-rose-50 text-rose-700 border-rose-200',
  'P1 High': 'bg-blue-50 text-blue-700 border-blue-200',
  'P2 Medium': 'bg-slate-100 text-slate-700 border-slate-200',
};

/**
 * Compact, executive-grade Strategic Decision Memo, Business Scorecard, and
 * Ranked Priority Matrix rendered inside the Overview tab without clutter.
 */
export const StrategicDecisionCard = ({ decision }) => {
  const [subView, setSubView] = useState('memo');

  if (!decision?.executive_decision) {
    return null;
  }

  const exec = decision.executive_decision;
  const scorecard = Array.isArray(decision.business_scorecard) ? decision.business_scorecard : [];
  const priorities = Array.isArray(decision.prioritized_decisions) ? decision.prioritized_decisions : [];
  const consistency = decision.consistency_report || {};
  const issues = Array.isArray(consistency.issues) ? consistency.issues : [];
  const verdictStyle = VERDICT_STYLES[exec.verdict] || VERDICT_STYLES['Proceed with Caution'];

  return (
    <Card
      title="Executive Decision Brief & Scorecard"
      subtitle="Synthesized go/no-go verdict, ranked decision rationale, and cross-agent consistency check"
      icon={ClipboardCheck}
      iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
      headerAction={
        <div className="flex flex-wrap items-center gap-2">
          <span className={`text-xs font-bold px-3 py-1 rounded-full border ${verdictStyle}`}>
            Verdict: {exec.verdict}
          </span>
          {exec.verdict_confidence && (
            <span className="text-[11px] font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 border border-slate-200">
              {exec.verdict_confidence} Confidence
            </span>
          )}
        </div>
      }
    >
      <div className="space-y-4">
        {/* Compact Sub-View Toggle */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-3 no-print">
          <div className="inline-flex flex-wrap gap-1.5" role="tablist" aria-label="Decision Brief Views">
            {[
              { id: 'memo', label: 'Decision Memo' },
              { id: 'scorecard', label: `Business Scorecard (${scorecard.length})` },
              { id: 'matrix', label: `Priority Matrix (${priorities.length})` },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={subView === tab.id}
                onClick={() => setSubView(tab.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition ${
                  subView === tab.id
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200/80'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          <span
            className={`inline-flex items-center gap-1.5 text-[11px] font-medium px-2.5 py-1 rounded-full border ${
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
                ? 'Cross-Agent Consistent'
                : `${issues.length} Alignment Check${issues.length > 1 ? 's' : ''}`}
            </span>
          </span>
        </div>

        {/* 1. Executive Decision Memo */}
        <div className={subView === 'memo' ? 'space-y-4' : 'hidden print:block space-y-4'}>
          <p className="text-sm leading-relaxed text-slate-800 font-medium break-words">
            {exec.should_proceed_rationale}
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Array.isArray(exec.top_three_priorities) && exec.top_three_priorities.length > 0 && (
              <div className="rounded-xl border border-indigo-200/80 bg-indigo-50/40 p-4 space-y-2">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-indigo-900">
                  <Compass className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>Top 3 Strategic Priorities</span>
                </div>
                <ol className="text-xs sm:text-sm text-slate-800 space-y-1.5 list-decimal pl-4">
                  {exec.top_three_priorities.map((item, idx) => (
                    <li key={idx} className="leading-relaxed break-words">
                      {item}
                    </li>
                  ))}
                </ol>
              </div>
            )}

            {Array.isArray(exec.immediate_next_actions) && exec.immediate_next_actions.length > 0 && (
              <div className="rounded-xl border border-emerald-200/80 bg-emerald-50/40 p-4 space-y-2">
                <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-emerald-900">
                  <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
                  <span>Top 3 Immediate Actions</span>
                </div>
                <ul className="text-xs sm:text-sm text-slate-800 space-y-1.5 list-disc pl-4">
                  {exec.immediate_next_actions.map((act, idx) => (
                    <li key={idx} className="leading-relaxed break-words">
                      {act}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {exec.recommended_first_milestone && (
              <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-1">
                <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                  Recommended First Milestone
                </p>
                <p className="text-xs sm:text-sm text-slate-800 leading-relaxed break-words">
                  {exec.recommended_first_milestone}
                </p>
              </div>
            )}

            {Array.isArray(exec.critical_assumptions_to_validate) &&
              exec.critical_assumptions_to_validate.length > 0 && (
                <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-1.5">
                  <p className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    Critical Assumptions to Test First
                  </p>
                  <ul className="text-xs text-slate-700 space-y-1 list-disc pl-4">
                    {exec.critical_assumptions_to_validate.map((a, idx) => (
                      <li key={idx} className="break-words">{a}</li>
                    ))}
                  </ul>
                </div>
              )}
          </div>

          {issues.length > 0 && (
            <div className="rounded-xl border border-amber-200 bg-amber-50/50 p-4 space-y-2">
              <p className="text-xs font-bold uppercase tracking-wider text-amber-900">
                Cross-Agent Consistency Notes
              </p>
              <div className="space-y-2">
                {issues.map((iss, idx) => (
                  <div key={idx} className="text-xs text-slate-800 space-y-0.5 break-words">
                    <p>
                      <span className="font-semibold text-amber-950">{iss.area} ({iss.severity}): </span>
                      {iss.conflict_description}
                    </p>
                    <p className="text-slate-600">
                      <span className="font-semibold text-emerald-800">Guidance: </span>
                      {iss.resolution}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* 2. 11-Dimension Business Scorecard */}
        <div className={subView === 'scorecard' ? 'space-y-3' : 'hidden print:block space-y-3'}>
          <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Gauge className="w-3.5 h-3.5 text-indigo-600" aria-hidden="true" />
            <span>11-Factor Qualitative Business Scorecard</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {scorecard.map((item, idx) => (
              <div key={idx} className="rounded-xl border border-slate-200/90 bg-slate-50/60 p-3.5 space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-slate-900 break-words">{item.dimension}</span>
                  <span
                    className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border whitespace-nowrap ${
                      RATING_BADGES[item.rating] || RATING_BADGES.Moderate
                    }`}
                  >
                    {item.rating}
                  </span>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed break-words">{item.explanation}</p>
              </div>
            ))}
          </div>
        </div>

        {/* 3. Prioritized Decision Matrix */}
        <div className={subView === 'matrix' ? 'space-y-3' : 'hidden print:block space-y-3'}>
          <div className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-600">
            <Layers className="w-3.5 h-3.5 text-indigo-600" aria-hidden="true" />
            <span>Ranked Strategic Decision Matrix</span>
          </div>
          <div className="space-y-3">
            {priorities.map((dec) => (
              <div key={dec.rank} className="rounded-xl border border-slate-200 bg-white p-4 space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-extrabold text-slate-500">#{dec.rank}</span>
                    <span
                      className={`text-[11px] font-bold px-2 py-0.5 rounded-full border ${
                        PRIORITY_BADGES[dec.priority] || PRIORITY_BADGES['P1 High']
                      }`}
                    >
                      {dec.priority}
                    </span>
                  </div>
                  <span className="text-[11px] text-slate-500 font-medium">
                    Confidence: <strong className="text-slate-700">{dec.confidence}</strong> &bull; Build: {dec.time_to_build}
                  </span>
                </div>
                <p className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                  {dec.recommendation}
                </p>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs text-slate-600 pt-1 border-t border-slate-100">
                  <p className="break-words"><span className="font-semibold text-slate-700">Evidence: </span>{dec.evidence}</p>
                  <p className="break-words"><span className="font-semibold text-slate-700">Business Impact: </span>{dec.business_impact}</p>
                  <p className="break-words"><span className="font-semibold text-slate-700">Reasoning: </span>{dec.reasoning}</p>
                  <p className="break-words"><span className="font-semibold text-rose-700">Key Risk: </span>{dec.risk}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </Card>
  );
};

export default StrategicDecisionCard;
