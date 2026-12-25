import React from 'react';
import { AlertTriangle, Gauge, Grid, ShieldAlert, TrendingUp } from 'lucide-react';
import Card from '@/components/common/Card';
import { bucketRisksForMatrix } from '@/utils/intelligenceTransform';

/**
 * 1. Decision-focused Market Opportunity Indicator gauge + readiness pill.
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
          <span>Market Opportunity Indicator</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-surface border border-slate-200 text-slate-700">
            {verifiedSourcesCount > 0 ? `${verifiedSourcesCount} Sources Verified` : 'Directional Signal'}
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
 * 2. Purposeful 2x2 SVG Competition Position Map:
 * X-Axis: Adoption Speed (Left: Complex Enterprise -> Right: Fast Self-Serve)
 * Y-Axis: AI Specialization (Bottom: Generic Tooling -> Top: Vertical AI Wedge)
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
      label: comp.pricingPosition || comp.marketPosition,
    };
  });

  return (
    <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-3 print-avoid-break">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-slate-700">
          <Grid className="w-3.5 h-3.5 text-primary" aria-hidden="true" />
          <span>Competition Position Map</span>
        </div>
        <span className="text-[11px] text-muted">Target Wedge: High Specialization + Fast Setup</span>
      </div>

      <div className="bg-surface border border-slate-200 rounded-xl p-3">
        <svg
          viewBox="0 0 440 210"
          className="w-full h-auto max-h-[210px]"
          role="img"
          aria-label={`Competitive positioning map comparing ${startupName} to ${plotted.length} competitors`}
        >
          {/* Quadrant Grid */}
          <rect x="45" y="18" width="375" height="162" fill="#f8fafc" stroke="#e2e8f0" strokeWidth="1" rx="6" />
          <line x1="232" y1="18" x2="232" y2="180" stroke="#cbd5e1" strokeDasharray="4 4" strokeWidth="1" />
          <line x1="45" y1="99" x2="420" y2="99" stroke="#cbd5e1" strokeDasharray="4 4" strokeWidth="1" />

          {/* Winning Zone Highlight */}
          <rect x="232" y="18" width="188" height="81" fill="#eff6ff" fillOpacity="0.85" />
          <text x="326" y="34" textAnchor="middle" fill="#1d4ed8" fontSize="9.5" fontWeight="700">
            OPEN WEDGE (FAST AI FIT)
          </text>

          {/* Axis Labels */}
          <text x="232" y="198" textAnchor="middle" fill="#475569" fontSize="10" fontWeight="600">
            Enterprise Setup Friction  ←   Adoption Speed   →  Fast Self-Serve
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

          {/* Grounded Competitors */}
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

          {/* User's Venture Star Dot */}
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
 * 3. Decision-Focused 2-Tier Risk Priority Matrix grouping immediate blockers vs monitored risks.
 */
export const RiskPriorityMatrix = ({ report }) => {
  const { highImmediate, moderateMonitor } = bucketRisksForMatrix(report);

  return (
    <Card
      title="Risk Priority Matrix"
      subtitle="Risks grouped by strategic impact so founders de-risk high-severity threats first"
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
            <span className="text-xs font-bold uppercase tracking-wider text-warning-ink">
              P1 Moderate • Monitor During Build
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

/**
 * 4. Compact Scorecard Strength Summary Ribbon paired with detailed bars.
 */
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
