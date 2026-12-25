import React, { useState } from 'react';
import {
  CheckCircle2,
  ChevronDown,
  ChevronUp,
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
    title: 'Must Have (Launch v1)',
    helper: 'Essential capabilities required to validate the core value loop.',
    badgeStyle: 'bg-primary-soft text-primary border-blue-200',
    cardStyle: 'bg-primary-soft/40 border-blue-200/80',
  },
  {
    key: 'should_have_features',
    title: 'Should Have (v1.1)',
    helper: 'High-leverage additions once initial demand is confirmed.',
    badgeStyle: 'bg-success-soft text-success-ink border-success-border',
    cardStyle: 'bg-success-soft/40 border-success-border',
  },
  {
    key: 'could_have_features',
    title: 'Could Have (Later)',
    helper: 'Helpful workflows deferred until core retention stabilizes.',
    badgeStyle: 'bg-muted-soft text-slate-700 border-muted-border',
    cardStyle: 'bg-slate-50/70 border-slate-200',
  },
  {
    key: 'wont_have_features',
    title: "Won't Have (Excluded Now)",
    helper: 'Complex bloat intentionally excluded to keep MVP delivery lean.',
    badgeStyle: 'bg-warning-soft text-warning-ink border-warning-border',
    cardStyle: 'bg-warning-soft/30 border-warning-border',
  },
];

/**
 * Progressive-disclosure MVP Scope, Build Order, Tech Stack & Validation Metrics
 * without hidden nested tablists.
 */
export const MVPSection = ({ mvp }) => {
  const [showFullScope, setShowFullScope] = useState(false);

  if (!mvp) {
    return (
      <Card
        title="MVP Scope & Build Architecture"
        subtitle="Lean validation scope, tech stack & pilot metrics"
        icon={Layers}
        iconClassName="text-violet-600 bg-violet-50 border-violet-100"
      >
        <p className="text-sm text-muted">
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

  const primaryBuckets = MOSCOW_BUCKETS.slice(0, 2);
  const secondaryBuckets = MOSCOW_BUCKETS.slice(2);

  return (
    <section aria-labelledby="mvp-section-heading" className="space-y-6">
      <Card
        title="MVP Scope & Feature Prioritization"
        subtitle="Launch-critical features first, followed by build sequence and stack choices"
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
        <div id="mvp-section-heading" className="space-y-5">
          {mvp.core_value_proposition && (
            <div className="bg-violet-50/70 border border-violet-200/80 rounded-xl p-4 sm:p-5 space-y-1.5">
              <p className="text-[11px] font-bold uppercase tracking-wider text-violet-800">
                Core MVP Goal
              </p>
              <p className="text-sm sm:text-base font-medium text-slate-900 leading-relaxed break-words">
                {mvp.core_value_proposition}
              </p>
            </div>
          )}

          {/* Must Have & Should Have immediately visible */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {primaryBuckets.map((bucket) => {
              const items = Array.isArray(mvp[bucket.key]) ? mvp[bucket.key] : [];
              if (items.length === 0) return null;
              return (
                <div key={bucket.key} className={`rounded-xl border p-4 space-y-3 ${bucket.cardStyle}`}>
                  <div className="space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                        {bucket.title}
                      </h3>
                      <span
                        className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${bucket.badgeStyle}`}
                      >
                        {items.length}
                      </span>
                    </div>
                    <p className="text-[11px] text-muted leading-snug">{bucket.helper}</p>
                  </div>
                  <div className="space-y-2.5">
                    {items.map((feat, idx) => (
                      <div key={idx} className="bg-surface rounded-lg border border-slate-200/80 p-3 space-y-1.5">
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                            {feat.name}
                          </span>
                          {feat.implementation_effort && (
                            <span className="text-[11px] font-medium px-2 py-0.5 rounded bg-muted-soft text-slate-600">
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
                          <p className="text-[11px] text-muted border-t border-slate-100 pt-1.5 break-words">
                            <span className="font-semibold text-slate-700">Rationale: </span>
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

          {/* Progressive Disclosure for Could/Won't Have */}
          {secondaryBuckets.some((b) => Array.isArray(mvp[b.key]) && mvp[b.key].length > 0) && (
            <div className="space-y-4">
              <button
                type="button"
                aria-expanded={showFullScope}
                onClick={() => setShowFullScope((prev) => !prev)}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 hover:text-slate-900 px-3 py-1.5 rounded-lg bg-muted-soft border border-muted-border transition no-print"
              >
                <span>
                  {showFullScope
                    ? 'Hide Deferred & Secondary Features'
                    : 'Show Deferred (Could / Won\'t Have) Scope'}
                </span>
                {showFullScope ? (
                  <ChevronUp className="w-3.5 h-3.5" aria-hidden="true" />
                ) : (
                  <ChevronDown className="w-3.5 h-3.5" aria-hidden="true" />
                )}
              </button>

              <div className={showFullScope ? 'grid grid-cols-1 md:grid-cols-2 gap-4' : 'hidden print:grid grid-cols-1 md:grid-cols-2 gap-4'}>
                {secondaryBuckets.map((bucket) => {
                  const items = Array.isArray(mvp[bucket.key]) ? mvp[bucket.key] : [];
                  if (items.length === 0) return null;
                  return (
                    <div key={bucket.key} className={`rounded-xl border p-4 space-y-3 ${bucket.cardStyle}`}>
                      <div className="space-y-1">
                        <div className="flex items-center justify-between gap-2">
                          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                            {bucket.title}
                          </h3>
                          <span
                            className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${bucket.badgeStyle}`}
                          >
                            {items.length}
                          </span>
                        </div>
                        <p className="text-[11px] text-muted leading-snug">{bucket.helper}</p>
                      </div>
                      <div className="space-y-2">
                        {items.map((feat, idx) => (
                          <div key={idx} className="bg-surface rounded-lg border border-slate-200/80 p-3 space-y-1">
                            <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words block">
                              {feat.name}
                            </span>
                            {feat.description && (
                              <p className="text-xs text-slate-700 leading-relaxed break-words">
                                {feat.description}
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
          )}
        </div>
      </Card>

      {/* Progressive Build Order & Tech Stack (always accessible inline) */}
      {(phases.length > 0 || techStack.length > 0) && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {phases.length > 0 && (
            <Card
              title="Build Sequence"
              subtitle="Iterative phases prioritizing early user feedback"
              icon={ListChecks}
              iconClassName="text-primary bg-primary-soft border-blue-100"
            >
              <div className="space-y-3">
                {phases.map((p, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 space-y-1.5">
                    <p className="text-xs font-bold uppercase tracking-wider text-primary">{p.phase}</p>
                    <p className="text-sm font-semibold text-slate-900 break-words">{p.focus}</p>
                    {p.reasoning && <p className="text-xs text-muted leading-relaxed break-words">{p.reasoning}</p>}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {techStack.length > 0 && (
            <Card
              title="Technical Stack"
              subtitle="Pragmatic stack chosen for build speed and low overhead"
              icon={Wrench}
              iconClassName="text-indigo-600 bg-indigo-50 border-indigo-100"
            >
              <div className="space-y-3">
                {techStack.map((item, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-3.5 space-y-1">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="text-xs sm:text-sm font-bold text-slate-900 break-words">
                        {item.technology}
                      </span>
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                        {item.layer}
                      </span>
                    </div>
                    {item.reasoning && (
                      <p className="text-xs text-muted leading-relaxed break-words">{item.reasoning}</p>
                    )}
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Validation Metrics & Success Criteria */}
      {(metrics.length > 0 || criteria.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {metrics.length > 0 && (
            <Card
              title="MVP Validation Metrics"
              subtitle="Quantitative signals confirming real user pull"
              icon={Cpu}
              iconClassName="text-success bg-success-soft border-success-border"
            >
              <div className="space-y-3">
                {metrics.map((m, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-200/80 bg-slate-50 p-3.5 space-y-1">
                    <div className="flex flex-wrap items-baseline justify-between gap-2">
                      <p className="text-xs sm:text-sm font-semibold text-slate-900 break-words">{m.metric}</p>
                      <span className="text-xs font-bold text-success-ink">{m.target}</span>
                    </div>
                    {m.reasoning && <p className="text-xs text-muted leading-relaxed break-words">{m.reasoning}</p>}
                  </div>
                ))}
              </div>
            </Card>
          )}

          {criteria.length > 0 && (
            <Card
              title="MVP Go / No-Go Criteria"
              subtitle="Decision gates before scaling engineering spend"
              icon={Target}
              iconClassName="text-teal-600 bg-teal-50 border-teal-100"
            >
              <ul className="space-y-3">
                {criteria.map((c, idx) => (
                  <li key={idx} className="rounded-xl border border-success-border bg-success-soft/40 p-3.5 space-y-1">
                    <div className="flex items-start gap-2">
                      <CheckCircle2 className="w-4 h-4 text-success flex-shrink-0 mt-0.5" aria-hidden="true" />
                      <span className="text-xs sm:text-sm font-semibold text-slate-900 break-words">
                        {c.criterion}
                      </span>
                    </div>
                    {c.reasoning && (
                      <p className="text-xs text-muted pl-6 leading-relaxed break-words">{c.reasoning}</p>
                    )}
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </div>
      )}
    </section>
  );
};

export default MVPSection;
