import React from 'react';
import { ArrowRight, CheckCircle2 } from 'lucide-react';

/**
 * Displays the complete 8-stage Milestone 3 AI validation pipeline progression
 * directly above the report dashboard so founders can inspect completed stages.
 */
export const PipelineProgressBanner = ({ report }) => {
  const hasMarket = Boolean(report?.market_analysis?.tam || report?.market_research);
  const hasCompetitors = Boolean(
    report?.competitor_analysis?.direct_competitors?.length > 0 || report?.competitors?.length > 0
  );
  const hasSwot = Boolean(report?.swot_analysis?.strengths?.length > 0);
  const hasMvp = Boolean(report?.mvp_recommendations?.core_value_proposition);
  const hasGtm = Boolean(report?.gtm_strategy?.executive_gtm_summary?.statement);

  const stages = [
    { key: 'idea', label: 'Idea', completed: Boolean(report?.title) },
    { key: 'search', label: 'Search', completed: Boolean(report?.market_research || hasCompetitors) },
    { key: 'market', label: 'Market', completed: hasMarket },
    { key: 'competitor', label: 'Competitor', completed: hasCompetitors },
    { key: 'swot', label: 'SWOT', completed: hasSwot },
    { key: 'mvp', label: 'MVP', completed: hasMvp },
    { key: 'gtm', label: 'Go-To-Market', completed: hasGtm },
    { key: 'advisor', label: 'Conversational Advisor', completed: Boolean(report?.id) },
  ];

  return (
    <div
      aria-label="Completed Multi-Agent Pipeline Stages"
      className="bg-white border border-slate-200/90 rounded-xl px-4 py-3 shadow-sm overflow-x-auto"
    >
      <div className="flex items-center gap-1.5 sm:gap-2 min-w-max">
        <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mr-1">
          Pipeline:
        </span>
        {stages.map((stage, idx) => (
          <React.Fragment key={stage.key}>
            <span
              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium border ${
                stage.completed
                  ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                  : 'bg-slate-50 text-slate-500 border-slate-200'
              }`}
            >
              <CheckCircle2
                className={`w-3.5 h-3.5 ${
                  stage.completed ? 'text-emerald-600' : 'text-slate-400'
                }`}
                aria-hidden="true"
              />
              <span>{stage.label}</span>
            </span>
            {idx < stages.length - 1 && (
              <ArrowRight className="w-3.5 h-3.5 text-slate-300 flex-shrink-0" aria-hidden="true" />
            )}
          </React.Fragment>
        ))}
      </div>
    </div>
  );
};

export default PipelineProgressBanner;
