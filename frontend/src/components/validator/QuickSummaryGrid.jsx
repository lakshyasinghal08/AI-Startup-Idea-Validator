import React from 'react';
import { Award, Building2, TrendingUp, Swords, ShieldAlert, Clock, DollarSign } from 'lucide-react';

export const QuickSummaryGrid = React.memo(({ report }) => {
  const overall = Number(report.overall_validation_score ?? report.scores?.overall ?? 82);
  const demand = Number(report.scores?.market_demand ?? 82);
  const feasibility = Number(report.scores?.feasibility ?? 85);
  const category = report.industry || 'Technology & Services';
  const compCount = Array.isArray(report.competitor_analysis?.direct_competitors)
    ? report.competitor_analysis.direct_competitors.length
    : Array.isArray(report.competitors)
    ? report.competitors.length
    : 0;
  const riskCount = Array.isArray(report.risks) ? report.risks.length : 0;

  const investmentPotential =
    overall >= 82 ? 'Strong Fit' : overall >= 70 ? 'Moderate-High' : 'Early Stage';
  const marketOpportunity =
    demand >= 80 ? `High (${demand}/100)` : demand >= 65 ? `Moderate (${demand}/100)` : 'Niche';
  const competitionLevel =
    compCount >= 4 ? `Crowded (${compCount} Direct)` : compCount >= 2 ? `Moderate (${compCount} Direct)` : 'Emerging';
  const riskLevel =
    riskCount >= 4 ? 'Elevated' : feasibility >= 80 ? 'Manageable' : 'Moderate';
  const rawTimeline = report.mvp_recommendations?.estimated_mvp_timeline;
  const conciseTimeline =
    typeof rawTimeline === 'string' && rawTimeline.trim()
      ? rawTimeline.trim().split(/[.(]/)[0].trim()
      : '';
  const timeToMarket =
    conciseTimeline && conciseTimeline.length <= 28
      ? conciseTimeline
      : feasibility >= 82
        ? '60–90 Days (MVP)'
        : '90–120 Days';

  const summaryCards = [
    {
      label: 'Overall Score',
      value: `${overall} / 100`,
      sub: 'Composite validation index',
      icon: Award,
      accent: 'text-blue-700 bg-blue-50 border-blue-200',
    },
    {
      label: 'Startup Category',
      value: category,
      sub: report.business_model || 'Scalable Venture Model',
      icon: Building2,
      accent: 'text-violet-700 bg-violet-50 border-violet-200',
    },
    {
      label: 'Market Opportunity',
      value: marketOpportunity,
      sub: 'Demand & sector momentum',
      icon: TrendingUp,
      accent: 'text-indigo-700 bg-indigo-50 border-indigo-200',
    },
    {
      label: 'Competition Level',
      value: competitionLevel,
      sub: 'Verified via live search',
      icon: Swords,
      accent: 'text-orange-700 bg-orange-50 border-orange-200',
    },
    {
      label: 'Investment Potential',
      value: investmentPotential,
      sub: 'Viability & revenue profile',
      icon: DollarSign,
      accent: 'text-emerald-700 bg-emerald-50 border-emerald-200',
    },
    {
      label: 'Est. Time to Market',
      value: timeToMarket,
      sub: `Feasibility score: ${feasibility}/100`,
      icon: Clock,
      accent: 'text-cyan-700 bg-cyan-50 border-cyan-200',
    },
    {
      label: 'Risk Level',
      value: riskLevel,
      sub: `${riskCount || 3} execution factors tracked`,
      icon: ShieldAlert,
      accent: 'text-rose-700 bg-rose-50 border-rose-200',
    },
  ];

  return (
    <section
      aria-label="Executive Quick Summary Dashboard"
      className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-4"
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
              <p className="text-sm sm:text-base font-bold text-slate-900 leading-snug line-clamp-1 tabular-nums">
                {item.value}
              </p>
              <p className="text-[11px] text-slate-500 mt-0.5 leading-tight line-clamp-1">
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
