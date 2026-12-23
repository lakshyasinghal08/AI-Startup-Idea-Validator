import React from 'react';
import { Award, TrendingUp, Swords, Clock } from 'lucide-react';

export const QuickSummaryGrid = React.memo(({ report }) => {
  const overall = Number(report.overall_validation_score ?? report.scores?.overall ?? 82);
  const demand = Number(report.scores?.market_demand ?? 82);
  const feasibility = Number(report.scores?.feasibility ?? 85);
  const compCount = Array.isArray(report.competitor_analysis?.direct_competitors)
    ? report.competitor_analysis.direct_competitors.length
    : Array.isArray(report.competitors)
    ? report.competitors.length
    : 0;

  const marketOpportunity =
    demand >= 80 ? `High (${demand}/100)` : demand >= 65 ? `Moderate (${demand}/100)` : 'Niche';
  const competitionLevel =
    compCount >= 4 ? `High (${compCount} Direct)` : compCount >= 2 ? `Moderate (${compCount} Direct)` : 'Emerging';
  const verdictLabel =
    report?.strategic_decision?.executive_decision?.verdict ||
    (overall >= 80 ? 'Proceed' : 'Proceed with Caution');
  const rawTimeline = report.mvp_recommendations?.estimated_mvp_timeline;
  const timeToMarket =
    typeof rawTimeline === 'string' && rawTimeline.trim()
      ? rawTimeline.trim()
      : feasibility >= 82
        ? '60–90 Days (MVP)'
        : '90–120 Days';

  const summaryCards = [
    {
      label: 'Decision & Score',
      value: `${overall}/100`,
      sub: verdictLabel,
      icon: Award,
      accent: 'text-blue-700 bg-blue-50 border-blue-200',
    },
    {
      label: 'Market Opportunity',
      value: marketOpportunity,
      sub: report.industry || 'Target sector momentum',
      icon: TrendingUp,
      accent: 'text-emerald-700 bg-emerald-50 border-emerald-200',
    },
    {
      label: 'Competition',
      value: competitionLevel,
      sub: 'Grounded in search evidence',
      icon: Swords,
      accent: 'text-orange-700 bg-orange-50 border-orange-200',
    },
    {
      label: 'MVP Timeline',
      value: timeToMarket,
      sub: report.business_model || 'Lean first launch',
      icon: Clock,
      accent: 'text-violet-700 bg-violet-50 border-violet-200',
    },
  ];

  return (
    <section
      aria-label="Key Validation Snapshot"
      className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4"
    >
      {summaryCards.map((item, idx) => {
        const Icon = item.icon;
        const isFirst = idx === 0;
        return (
          <div
            key={item.label}
            className={`border rounded-xl p-4 shadow-sm flex flex-col justify-between gap-2 ${
              isFirst
                ? 'bg-gradient-to-br from-blue-50/90 to-white border-blue-200'
                : 'bg-white border-slate-200/90'
            }`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider leading-tight">
                {item.label}
              </span>
              <span
                className={`w-7 h-7 rounded-lg border flex items-center justify-center flex-shrink-0 ${item.accent}`}
                aria-hidden="true"
              >
                <Icon className="w-3.5 h-3.5" />
              </span>
            </div>
            <div>
              <p className="text-sm sm:text-base font-bold text-slate-900 leading-snug break-words tabular-nums">
                {item.value}
              </p>
              <p className="text-[11px] text-slate-500 mt-0.5 leading-relaxed break-words">
                {item.sub}
              </p>
            </div>
          </div>
        );
      })}
    </section>
  );
});

QuickSummaryGrid.displayName = 'QuickSummaryGrid';

export default QuickSummaryGrid;
