import React, { useState } from 'react';
import {
  CheckCircle2,
  Clock,
  Cpu,
  Layers,
  ListChecks,
  Target,
  Wrench,
} from 'lucide-react';
import Card from '@/components/common/Card';

const MOSCOW_BUCKETS = [
  {
    key: 'must_have_features',
    title: 'Must Have (Launch First)',
    helper: 'Essential features required to solve the core problem and test real demand.',
    badgeStyle: 'bg-blue-50 text-blue-700 border-blue-200',
    cardStyle: 'bg-blue-50/40 border-blue-200/80',
  },
  {
    key: 'should_have_features',
    title: 'Should Have (Version 1.1)',
    helper: 'High-value improvements to add right after early users validate the core flow.',
    badgeStyle: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    cardStyle: 'bg-emerald-50/40 border-emerald-200/80',
  },
  {
    key: 'could_have_features',
    title: 'Could Have (Nice-to-Have)',
    helper: 'Helpful extras to consider once retention and core usage are proven.',
    badgeStyle: 'bg-slate-100 text-slate-700 border-slate-200',
    cardStyle: 'bg-slate-50/70 border-slate-200',
  },
  {
    key: 'wont_have_features',
    title: "Won't Have (Skip For Now)",
    helper: 'Complex features intentionally deferred so you can launch faster without bloat.',
    badgeStyle: 'bg-amber-50 text-amber-800 border-amber-200',
    cardStyle: 'bg-amber-50/30 border-amber-200/80',
  },
];

/**
 * Displays the lean MVP Feature Recommendation roadmap, MoSCoW prioritization,
 * build phases, pragmatic tech stack, timeline, metrics, and go/no-go criteria.
 */
export const MVPSection = ({ mvp }) => {
  const [activeTab, setActiveTab] = useState('scope');

  if (!mvp) {
    return (
      <Card
        title="MVP Feature Roadmap"
        subtitle="Lean validation scope, tech stack & pilot metrics"
        icon={Layers}
        iconClassName="text-violet-600 bg-violet-50 border-violet-100"
      >
        <p className="text-sm text-slate-600">
          MVP recommendation data is not available for this report. Re-run validation to generate a
          tailored MoSCoW feature roadmap.
        </p>
      </Card>
    );
  }

  const phases = Array.isArray(mvp.recommended_development_priority)
    ? mvp.recommended_development_priority
    : [];
  const techStack = Array.isArray(mvp.suggested_tech_stack) ? mvp.suggested_tech_stack : [];
  const metrics = Array.isArray(mvp.validation_metrics) ? mvp.validation_metrics : [];
  const criteria = Array.isArray(mvp.success_criteria) ? mvp.success_criteria : [];

  const showScope = activeTab === 'scope' || activeTab === 'all';
  const showExecution = activeTab === 'execution' || activeTab === 'all';

  return (
    <section aria-labelledby="mvp-section-heading" className="space-y-6">
      {/* Focused Sub-view Switcher */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-slate-200 rounded-xl px-4 py-3 no-print">
        <p className="text-xs text-slate-600">
          Switch views to focus on <span className="font-semibold text-slate-800">what to build first</span> or{' '}
          <span className="font-semibold text-slate-800">how to build and measure it</span>.
        </p>
        <div className="inline-flex flex-wrap gap-1.5" role="tablist" aria-label="MVP Roadmap Views">
          {[
            { id: 'scope', label: '1. Feature Priority (MoSCoW)' },
            { id: 'execution', label: '2. Build Order, Stack & Metrics' },
            { id: 'all', label: 'View All' },
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={activeTab === tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                activeTab === tab.id
                  ? 'bg-violet-600 text-white shadow-sm'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200/80'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      <div className={showScope ? 'block' : 'hidden print:block'}>
        <Card
          title="MVP Feature Roadmap"
          subtitle="What to build first (MoSCoW method) so you can validate customer demand without overbuilding"
          icon={Layers}
          iconClassName="text-violet-600 bg-violet-50 border-violet-100"
          headerAction={
            mvp.estimated_mvp_timeline && (
              <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1 rounded-full bg-violet-50 text-violet-700 border border-violet-200">
                <Clock className="w-3.5 h-3.5" aria-hidden="true" />
                <span>{mvp.estimated_mvp_timeline}</span>
              </span>
            )
          }
        >
          <div id="mvp-section-heading" className="space-y-6">
            {mvp.core_value_proposition && (
              <div className="bg-violet-50/70 border border-violet-200/80 rounded-xl p-4 sm:p-5 space-y-1.5">
                <p className="text-[11px] font-bold uppercase tracking-wider text-violet-800">
                  Core MVP Promise (First Version Goal)
                </p>
                <p className="text-sm sm:text-base font-medium text-slate-900 leading-relaxed break-words">
                  {mvp.core_value_proposition}
                </p>
              </div>
            )}

            {/* MoSCoW Feature Prioritization Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {MOSCOW_BUCKETS.map((bucket) => {
                const items = Array.isArray(mvp[bucket.key]) ? mvp[bucket.key] : [];
                if (items.length === 0) return null;
                return (
                  <div
                    key={bucket.key}
                    className={`rounded-xl border p-4 space-y-3 ${bucket.cardStyle}`}
                  >
                    <div className="space-y-1">
                      <div className="flex items-center justify-between gap-2">
                        <h4 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                          {bucket.title}
                        </h4>
                        <span
                          className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${bucket.badgeStyle}`}
                        >
                          {items.length}
                        </span>
                      </div>
                      <p className="text-[11px] text-slate-600 leading-snug">{bucket.helper}</p>
                    </div>
                    <div className="space-y-2.5">
                      {items.map((feat, idx) => (
                        <div
                          key={idx}
                          className="bg-white rounded-lg border border-slate-200/80 p-3 space-y-1.5"
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                              {feat.name}
                            </span>
                            {feat.implementation_effort && (
                              <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-slate-100 text-slate-600">
                                Effort: {feat.implementation_effort}
                              </span>
                            )}
                          </div>
                          {feat.description && (
                            <p className="text-xs text-slate-700 leading-relaxed break-words">
                              {feat.description}
                            </p>
                          )}
                          {feat.reasoning && (
                            <p className="text-[11px] text-slate-500 border-t border-slate-100 pt-1.5 break-words">
                              <span className="font-semibold text-slate-700">Why this matters: </span>
                              {feat.reasoning}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </Card>
      </div>

      {/* Development Sequence, Tech Stack, Metrics & Criteria */}
      <div className={showExecution ? 'space-y-6' : 'hidden print:block space-y-6'}>
      {(phases.length > 0 || techStack.length > 0) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {phases.length > 0 && (
            <Card
              title="Recommended Build Order"
              subtitle="Iterative engineering phases prioritizing early validation"
              icon={ListChecks}
              iconClassName="text-blue-600 bg-blue-50 border-blue-100"
            >
              <div className="space-y-3">
                {phases.map((p, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 space-y-1.5"
                  >
                    <p className="text-xs font-bold uppercase tracking-wider text-blue-700">
                      {p.phase}
                    </p>
                    <p className="text-sm font-semibold text-slate-900 break-words">{p.focus}</p>
                    {p.reasoning && (
                      <p className="text-xs text-slate-600 leading-relaxed break-words">
                        {p.reasoning}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {techStack.length > 0 && (
            <Card
              title="Suggested MVP Tech Stack"
              subtitle="Battle-tested architecture optimized for rapid iteration"
              icon={Wrench}
              iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
            >
              <div className="space-y-3">
                {techStack.map((item, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-3.5 space-y-1"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs sm:text-sm font-bold text-slate-900 break-words">
                        {item.technology}
                      </span>
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                        {item.layer}
                      </span>
                    </div>
                    {item.reasoning && (
                      <p className="text-xs text-slate-600 leading-relaxed break-words">
                        {item.reasoning}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Validation Metrics & Go/No-Go Success Criteria */}
      {(metrics.length > 0 || criteria.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {metrics.length > 0 && (
            <Card
              title="MVP Validation Metrics"
              subtitle="Quantitative signals confirming real user pull"
              icon={Cpu}
              iconClassName="text-emerald-600 bg-emerald-50 border-emerald-100"
            >
              <div className="space-y-3">
                {metrics.map((m, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-200/80 bg-slate-50 p-3.5 space-y-1"
                  >
                    <div className="flex flex-wrap items-baseline justify-between gap-2">
                      <p className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                        {m.metric}
                      </p>
                      <span className="text-xs font-bold text-emerald-700">{m.target}</span>
                    </div>
                    {m.reasoning && (
                      <p className="text-xs text-slate-600 leading-relaxed break-words">
                        {m.reasoning}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {criteria.length > 0 && (
            <Card
              title="MVP Go / No-Go Success Criteria"
              subtitle="Decision rules before committing post-MVP expansion budget"
              icon={Target}
              iconClassName="text-teal-600 bg-teal-50 border-teal-100"
            >
              <ul className="space-y-3">
                {criteria.map((c, idx) => (
                  <li
                    key={idx}
                    className="rounded-xl border border-emerald-200/70 bg-emerald-50/40 p-3.5 space-y-1"
                  >
                    <div className="flex items-start gap-2">
                      <CheckCircle2
                        className="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5"
                        aria-hidden="true"
                      />
                      <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                        {c.criterion}
                      </span>
                    </div>
                    {c.reasoning && (
                      <p className="text-xs text-slate-600 pl-6 leading-relaxed break-words">
                        {c.reasoning}
                      </p>
                    )}
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </div>
      )}
      </div>
    </section>
  );
};

export default MVPSection;
