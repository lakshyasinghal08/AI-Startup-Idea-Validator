import React from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Cpu,
  Gauge,
  Grid,
  ShieldAlert,
  ShieldCheck,
  TrendingUp,
} from 'lucide-react';
import Card from '@/components/common/Card';
import { bucketRisksForMatrix } from '@/utils/intelligenceTransform';

/**
 * 1. Market Readiness SVG Arc Gauge (0-100 demand readiness)
 */
export const MarketReadinessGauge = ({ demandScore, cagrText }) => {
  const score = Math.max(5, Math.min(100, Number(demandScore) || 75));
  const label = score >= 80 ? 'High Readiness' : score >= 65 ? 'Moderate Readiness' : 'Early Niche';
  const strokeColor = score >= 80 ? '#059669' : score >= 65 ? '#2563eb' : '#d97706';
  const arcTotal = 157; // semi-circle pi * r (r=50)
  const arcFilled = (score / 100) * arcTotal;

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-4 flex flex-col justify-between gap-2 print-avoid-break">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 flex items-center gap-1.5">
          <TrendingUp className="w-3.5 h-3.5 text-success" aria-hidden="true" />
          <span>Market Readiness</span>
        </span>
        <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-surface border border-slate-200 text-slate-700">
          {label}
        </span>
      </div>

      <div className="flex items-center gap-4">
        <svg viewBox="0 0 120 72" className="w-24 h-14 flex-shrink-0" role="img" aria-label={`Market readiness gauge: ${score} of 100`}>
          <path
            d="M 10 62 A 50 50 0 0 1 110 62"
            fill="none"
            stroke="#e2e8f0"
            strokeWidth="10"
            strokeLinecap="round"
          />
          <path
            d="M 10 62 A 50 50 0 0 1 110 62"
            fill="none"
            stroke={strokeColor}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={`${arcFilled} ${arcTotal}`}
          />
          <text x="60" y="57" textAnchor="middle" fill="#0f172a" fontSize="18" fontWeight="800">
            {score}
          </text>
        </svg>
        <p className="text-xs text-muted leading-snug break-words">
          {cagrText || 'Category adoption & buyer pull indicator.'}
        </p>
      </div>
    </div>
  );
};

/**
 * 2. Evidence Confidence Meter (Segmented visual scale: Limited / Moderate / High)
 */
export const ConfidenceMeter = ({ confidence = 'Moderate', sourcesCount = 0 }) => {
  const lower = String(confidence).toLowerCase();
  const level = lower === 'high' ? 3 : lower.includes('moderate') ? 2 : 1;
  const barColors = [
    level >= 1 ? (level === 1 ? 'bg-warning' : level === 2 ? 'bg-primary' : 'bg-success') : 'bg-slate-200',
    level >= 2 ? (level === 2 ? 'bg-primary' : 'bg-success') : 'bg-slate-200',
    level >= 3 ? 'bg-success' : 'bg-slate-200',
  ];

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-4 flex flex-col justify-between gap-2.5 print-avoid-break">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 flex items-center gap-1.5">
          <ShieldCheck className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
          <span>Confidence Meter</span>
        </span>
        <span className="text-xs font-bold text-slate-900">{confidence}</span>
      </div>

      <div className="grid grid-cols-3 gap-1.5" aria-label={`Confidence level ${confidence} (${level} of 3)`}>
        {barColors.map((cls, idx) => (
          <div key={idx} className={`h-2.5 rounded-full ${cls}`} />
        ))}
      </div>

      <p className="text-xs text-muted">
        {sourcesCount > 0
          ? `Grounded across ${sourcesCount} independent source${sourcesCount > 1 ? 's' : ''}.`
          : 'Current evidence is limited; validate assumptions directly.'}
      </p>
    </div>
  );
};

/**
 * 3. Execution Complexity Scale (1-5 engineering lift indicator)
 */
export const ExecutionComplexityScale = ({ feasibilityScore = 82, timeline = '' }) => {
  const score = Number(feasibilityScore) || 82;
  const complexityStep = score >= 88 ? 2 : score >= 76 ? 3 : score >= 62 ? 4 : 5;
  const label =
    complexityStep <= 2 ? 'Low Complexity' : complexityStep === 3 ? 'Manageable MVP' : complexityStep === 4 ? 'Moderate Lift' : 'High Technical Lift';

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-4 flex flex-col justify-between gap-2.5 print-avoid-break">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 flex items-center gap-1.5">
          <Cpu className="w-3.5 h-3.5 text-indigo-600" aria-hidden="true" />
          <span>Execution Complexity</span>
        </span>
        <span className="text-xs font-bold text-slate-900">{label}</span>
      </div>

      <div className="grid grid-cols-5 gap-1.5" aria-label={`Execution complexity ${complexityStep} of 5`}>
        {[1, 2, 3, 4, 5].map((step) => (
          <div
            key={step}
            className={`h-2.5 rounded-full ${
              step <= complexityStep
                ? complexityStep <= 3
                  ? 'bg-indigo-500'
                  : 'bg-warning'
                : 'bg-slate-200'
            }`}
          />
        ))}
      </div>

      <p className="text-xs text-muted">
        {timeline ? `Estimated initial build: ${timeline}.` : `Feasibility index ${score}/100.`}
      </p>
    </div>
  );
};

/**
 * 4. Business Health Score Summary Card (Overall + Feasibility + Demand + Uniqueness)
 */
export const BusinessHealthScore = ({ scores = {} }) => {
  const overall = Number(scores.overall ?? 82);
  const items = [
    { label: 'Feasibility', val: Number(scores.feasibility ?? 84), tone: 'bg-indigo-500' },
    { label: 'Market Demand', val: Number(scores.market_demand ?? 82), tone: 'bg-success' },
    { label: 'Differentiation', val: Number(scores.uniqueness ?? 80), tone: 'bg-primary' },
  ];

  return (
    <div className="rounded-xl border border-slate-200 bg-surface p-4 space-y-3 print-avoid-break">
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-600 flex items-center gap-1.5">
          <Gauge className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
          <span>Business Health Score</span>
        </span>
        <span className="text-sm font-extrabold text-slate-900 tabular-nums">{overall}/100</span>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {items.map((it) => (
          <div key={it.label} className="space-y-1">
            <div className="flex items-center justify-between text-[11px]">
              <span className="font-medium text-muted">{it.label}</span>
              <span className="font-bold text-slate-800 tabular-nums">{it.val}</span>
            </div>
            <div className="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden">
              <div className={`h-full rounded-full ${it.tone}`} style={{ width: `${Math.min(100, it.val)}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

/**
 * 5. Opportunity Indicator Strip
 */
export const MarketOpportunityIndicator = ({ demandScore, verifiedSourcesCount, cagrText }) => {
  const pct = Math.max(10, Math.min(100, Number(demandScore) || 75));
  const tierLabel = pct >= 80 ? 'Strong Tailwind' : pct >= 65 ? 'Moderate Opportunity' : 'Niche Validation Needed';
  const barTone = pct >= 80 ? 'bg-success' : pct >= 65 ? 'bg-primary' : 'bg-warning';

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-4 space-y-2.5 print-avoid-break">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-700">
          <TrendingUp className="w-3.5 h-3.5 text-success" aria-hidden="true" />
          <span>Opportunity Indicator</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-surface border border-slate-200 text-slate-700">
            {verifiedSourcesCount > 0 ? `${verifiedSourcesCount} Sources Verified` : 'Limited Evidence'}
          </span>
          <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-success-soft text-success-ink border border-success-border tabular-nums">
            {tierLabel} ({pct}/100)
          </span>
        </div>
      </div>

      <div className="h-2.5 w-full bg-slate-200 rounded-full overflow-hidden" aria-label={`Market demand score ${pct} of 100`}>
        <div className={`h-full rounded-full ${barTone}`} style={{ width: `${pct}%` }} />
      </div>

      {cagrText && (
        <p className="text-xs text-muted">
          <strong className="text-slate-700">Trajectory Signal: </strong>
          {cagrText}
        </p>
      )}
    </div>
  );
};

/**
 * 6. 2x2 SVG Competition Position Map
 */
export const CompetitionPositionMap = ({ competitors = [], startupName = 'Your Venture' }) => {
  if (!Array.isArray(competitors) || competitors.length === 0) return null;

  const plotted = competitors.slice(0, 5).map((comp, idx) => {
    const pos = String(comp.marketPosition || comp.market_position || '').toLowerCase();
    const isEnterprise = pos.includes('enterprise') || pos.includes('legacy') || pos.includes('leader');
    const isAI = String(comp.offering || '').toLowerCase().includes('ai') || String(comp.strength || '').toLowerCase().includes('ai');

    const baseX = isEnterprise ? 24 + (idx % 2) * 14 : 58 + (idx % 3) * 10;
    const baseY = isAI ? 36 + (idx % 2) * 14 : 64 + (idx % 2) * 12;
    return {
      name: comp.name,
      x: Math.min(82, Math.max(16, baseX)),
      y: Math.min(82, Math.max(22, baseY)),
    };
  });

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-3 print-avoid-break">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-700">
          <Grid className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
          <span>Competition Position Map</span>
        </div>
        <span className="text-[11px] text-muted">Open Strategic Wedge: High Specialization + Fast Setup</span>
      </div>

      <div className="bg-surface border border-slate-200 rounded-xl p-3">
        <svg
          viewBox="0 0 440 210"
          className="w-full h-auto max-h-[210px]"
          role="img"
          aria-label={`Competitive positioning map comparing ${startupName} to ${plotted.length} competitors`}
        >
          <rect x="45" y="18" width="375" height="162" fill="#f8fafc" stroke="#e2e8f0" strokeWidth="1" rx="6" />
          <line x1="232" y1="18" x2="232" y2="180" stroke="#cbd5e1" strokeDasharray="4 4" strokeWidth="1" />
          <line x1="45" y1="99" x2="420" y2="99" stroke="#cbd5e1" strokeDasharray="4 4" strokeWidth="1" />

          <rect x="232" y="18" width="188" height="81" fill="#eff6ff" fillOpacity="0.85" />
          <text x="326" y="34" textAnchor="middle" fill="#1d4ed8" fontSize="9.5" fontWeight="700">
            OPEN WEDGE (FAST AI FIT)
          </text>

          <text x="232" y="198" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="600">
            Enterprise Friction  ←   Adoption Speed   →  Fast Self-Serve
          </text>
          <text
            x="16"
            y="99"
            textAnchor="middle"
            fill="#475569"
            fontSize="10"
            fontWeight="600"
            transform="rotate(-90 16 99)"
          >
            Vertical AI Depth
          </text>

          {plotted.map((pt, idx) => {
            const cx = 45 + (pt.x / 100) * 375;
            const cy = 18 + (pt.y / 100) * 162;
            const shortName = pt.name.length > 16 ? `${pt.name.slice(0, 15)}…` : pt.name;
            return (
              <g key={pt.name + idx}>
                <circle cx={cx} cy={cy} r="5.5" fill="#64748b" stroke="#ffffff" strokeWidth="1.5" />
                <text x={cx} y={cy - 9} textAnchor="middle" fill="#1e293b" fontSize="9.5" fontWeight="600">
                  {shortName}
                </text>
              </g>
            );
          })}

          <circle cx="348" cy="54" r="7.5" fill="#2563eb" stroke="#ffffff" strokeWidth="2" />
          <text x="348" y="74" textAnchor="middle" fill="#1e3a8a" fontSize="10" fontWeight="700">
            {startupName.length > 18 ? `${startupName.slice(0, 17)}…` : startupName}
          </text>
        </svg>
      </div>
    </div>
  );
};

/**
 * 7. Risk Priority Matrix
 */
export const RiskPriorityMatrix = ({ report }) => {
  const { highImmediate, moderateMonitor } = bucketRisksForMatrix(report);

  return (
    <Card
      title="Risk Priority Matrix"
      subtitle="Risks ranked by urgency so founders neutralize blockers prior to scaling build spend"
      icon={ShieldAlert}
      iconClassName="text-danger bg-danger-soft border-danger-border"
      className="print-avoid-break"
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="rounded-xl border border-danger-border bg-danger-soft/50 p-4 space-y-2.5">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-danger-ink flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5" aria-hidden="true" />
              <span>P0 High Impact • Validate First</span>
            </span>
            <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-surface text-danger-ink border border-danger-border">
              {highImmediate.length}
            </span>
          </div>
          {highImmediate.length > 0 ? (
            <ul className="space-y-2 text-xs text-slate-800">
              {highImmediate.map((r, idx) => (
                <li key={idx} className="bg-surface/90 rounded-lg border border-danger-border/60 p-2.5 space-y-1">
                  <p className="font-medium break-words">{r.label}</p>
                  {r.mitigation && (
                    <p className="text-[11px] text-success-ink break-words">
                      <strong>Mitigation:</strong> {r.mitigation}
                    </p>
                  )}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-muted">No critical blocker risks surfaced.</p>
          )}
        </div>

        <div className="rounded-xl border border-warning-border bg-warning-soft/40 p-4 space-y-2.5">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-bold uppercase tracking-wider text-warning-ink flex items-center gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
              <span>P1 Moderate • Monitor During Build</span>
            </span>
            <span className="text-[11px] font-bold px-2 py-0.5 rounded-full bg-surface text-warning-ink border border-warning-border">
              {moderateMonitor.length}
            </span>
          </div>
          {moderateMonitor.length > 0 ? (
            <ul className="space-y-2 text-xs text-slate-800 list-disc pl-4">
              {moderateMonitor.map((r, idx) => (
                <li key={idx} className="leading-relaxed break-words">
                  {r.label}
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-xs text-muted">No secondary execution risks flagged.</p>
          )}
        </div>
      </div>
    </Card>
  );
};

export const ScorecardDistributionBar = ({ scorecard = [] }) => {
  if (!Array.isArray(scorecard) || scorecard.length === 0) return null;

  const strongCount = scorecard.filter((s) => Number(s.tier_level) >= 4).length;
  const moderateCount = scorecard.filter((s) => Number(s.tier_level) === 3).length;
  const weakCount = scorecard.filter((s) => Number(s.tier_level) <= 2).length;

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-3.5 flex flex-wrap items-center justify-between gap-3 text-xs print-avoid-break">
      <div className="flex items-center gap-2 font-semibold text-slate-800">
        <Gauge className="w-4 h-4 text-primary" aria-hidden="true" />
        <span>Scorecard Profile ({scorecard.length} Dimensions)</span>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <span className="px-2.5 py-0.5 rounded-full bg-success-soft text-success-ink border border-success-border font-semibold">
          {strongCount} Strong (4–5/5)
        </span>
        <span className="px-2.5 py-0.5 rounded-full bg-muted-soft text-slate-700 border border-muted-border font-semibold">
          {moderateCount} Neutral (3/5)
        </span>
        {weakCount > 0 && (
          <span className="px-2.5 py-0.5 rounded-full bg-danger-soft text-danger-ink border border-danger-border font-semibold">
            {weakCount} Watchout (1–2/5)
          </span>
        )}
      </div>
    </div>
  );
};
