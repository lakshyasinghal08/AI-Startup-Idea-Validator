import React from 'react';
import { ArrowUpRight, ExternalLink, Sparkles } from 'lucide-react';

/**
 * Reusable SaaS Workspace UI Primitives ensuring consistent spacing,
 * borders, typography hierarchy, and semantic surfaces across every view.
 */

export const PageHeader = ({ badge, title, description, actions, className = '' }) => (
  <header className={`space-y-2.5 ${className}`}>
    <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
      <div className="space-y-1.5 min-w-0">
        {badge && (
          <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-primary-soft border border-blue-200/80 text-primary text-[11px] font-semibold uppercase tracking-wider">
            <Sparkles className="w-3 h-3" aria-hidden="true" />
            <span>{badge}</span>
          </div>
        )}
        <h1 className="text-2xl sm:text-3xl font-bold text-slate-900 tracking-tight break-words">
          {title}
        </h1>
        {description && (
          <p className="text-sm text-muted leading-relaxed max-w-2xl break-words">
            {description}
          </p>
        )}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2 flex-shrink-0">{actions}</div>}
    </div>
  </header>
);

export const SectionHeader = ({ title, subtitle, icon: Icon, iconClassName = 'text-primary bg-primary-soft border-blue-100', badge }) => (
  <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-slate-100">
    <div className="flex items-center gap-3 min-w-0">
      {Icon && (
        <div
          className={`w-9 h-9 rounded-lg border flex items-center justify-center flex-shrink-0 ${iconClassName}`}
          aria-hidden="true"
        >
          <Icon className="w-4 h-4" />
        </div>
      )}
      <div className="min-w-0">
        <h2 className="text-base sm:text-lg font-semibold text-slate-900 tracking-tight break-words">
          {title}
        </h2>
        {subtitle && <p className="text-xs text-muted mt-0.5">{subtitle}</p>}
      </div>
    </div>
    {badge && <div className="flex-shrink-0">{badge}</div>}
  </div>
);

const TONE_MAP = {
  neutral: 'bg-slate-50/70 border-slate-200 text-slate-800',
  primary: 'bg-primary-soft/60 border-blue-200/80 text-slate-900',
  success: 'bg-success-soft/60 border-success-border text-slate-900',
  warning: 'bg-warning-soft/60 border-warning-border text-slate-900',
  danger: 'bg-danger-soft/60 border-danger-border text-slate-900',
};

const LABEL_TONE_MAP = {
  neutral: 'text-slate-600',
  primary: 'text-primary',
  success: 'text-success-ink',
  warning: 'text-warning-ink',
  danger: 'text-danger-ink',
};

export const InsightCard = ({ label, title, children, footer, tone = 'neutral', icon: Icon, className = '' }) => (
  <article
    className={`rounded-xl border p-4 space-y-2 print-avoid-break ${TONE_MAP[tone] || TONE_MAP.neutral} ${className}`}
  >
    {(label || Icon) && (
      <div className={`flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider ${LABEL_TONE_MAP[tone] || LABEL_TONE_MAP.neutral}`}>
        {Icon && <Icon className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />}
        {label && <span>{label}</span>}
      </div>
    )}
    {title && <h3 className="text-sm font-semibold text-slate-900 break-words">{title}</h3>}
    <div className="text-xs sm:text-sm leading-relaxed text-slate-700 break-words">{children}</div>
    {footer && <div className="pt-2 border-t border-slate-200/70 text-xs text-muted">{footer}</div>}
  </article>
);

export const MetricCard = ({ label, value, caption, helper, badge, tone = 'neutral' }) => (
  <div className={`rounded-xl border p-4 space-y-1.5 print-avoid-break ${TONE_MAP[tone] || TONE_MAP.neutral}`}>
    <div className="flex items-center justify-between gap-2">
      <span className="text-[11px] font-bold uppercase tracking-wider text-muted">{label}</span>
      {badge}
    </div>
    <p className="text-xl font-bold text-slate-900 tracking-tight tabular-nums break-words">{value}</p>
    {caption && <p className="text-xs text-slate-700 leading-relaxed break-words">{caption}</p>}
    {helper && <p className="text-[11px] text-muted leading-snug">{helper}</p>}
  </div>
);

export const EvidenceCard = ({ title, url, snippet, category = 'Source' }) => {
  let host = url;
  try {
    host = new URL(url).hostname.replace(/^www\./, '');
  } catch {
    host = url;
  }

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="group block rounded-xl border border-slate-200 bg-surface p-4 hover:border-blue-300 hover:bg-primary-soft/30 transition focus:outline-none focus-visible:ring-2 focus-visible:ring-primary"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-muted-soft text-slate-700 border border-muted-border">
              {category}
            </span>
            <span className="text-xs font-medium text-primary truncate">{host}</span>
          </div>
          {title && (
            <p className="text-xs sm:text-sm font-semibold text-slate-900 group-hover:text-primary transition line-clamp-2 break-words">
              {title}
            </p>
          )}
          {snippet && (
            <p className="text-xs text-muted leading-relaxed line-clamp-2 break-words">
              {snippet}
            </p>
          )}
        </div>
        <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-primary flex-shrink-0 mt-0.5" aria-hidden="true" />
      </div>
    </a>
  );
};

export const ActionCard = ({ rank, badge, title, metadata, evidence, impact, children }) => (
  <article className="rounded-xl border border-slate-200 bg-surface p-4 space-y-2.5 print-avoid-break">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div className="flex flex-wrap items-center gap-2">
        {rank != null && (
          <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-slate-900 text-white text-xs font-bold">
            {rank}
          </span>
        )}
        {badge}
      </div>
      {metadata && <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-muted">{metadata}</div>}
    </div>
    <h3 className="text-sm font-semibold text-slate-900 break-words flex items-start gap-1.5">
      <span>{title}</span>
      <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 flex-shrink-0 mt-0.5" aria-hidden="true" />
    </h3>
    {(evidence || impact) && (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs text-slate-600 pt-2 border-t border-slate-100">
        {evidence && (
          <p className="break-words">
            <span className="font-semibold text-slate-700">Evidence: </span>
            {evidence}
          </p>
        )}
        {impact && (
          <p className="break-words">
            <span className="font-semibold text-success-ink">Expected Impact: </span>
            {impact}
          </p>
        )}
      </div>
    )}
    {children}
  </article>
);

/**
 * Standardized 6-Part Business Intelligence Section Header Block:
 * Executive Summary -> Key Insights -> Business Meaning -> Evidence -> Recommended Action -> Confidence
 */
export const SectionInsightFrame = ({
  title,
  executiveSummary,
  keyInsights = [],
  businessMeaning,
  evidence,
  recommendedAction,
  confidence = 'Moderate',
}) => (
  <section
    aria-label={title || 'Consulting Intelligence Summary'}
    className="rounded-2xl border border-slate-200 bg-surface p-5 shadow-sm space-y-4 print-avoid-break"
  >
    <div className="flex items-start justify-between gap-3 border-b border-slate-100 pb-3">
      <div className="flex-1 min-w-0">
        {title && (
          <p className="text-[11px] font-bold uppercase tracking-wider text-primary">{title}</p>
        )}
        {executiveSummary && (
          <p className="text-sm sm:text-[15px] font-semibold text-slate-900 leading-relaxed mt-1 break-words">
            {executiveSummary}
          </p>
        )}
      </div>
      <span className="text-[11px] font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-800 border border-slate-200 flex-shrink-0 whitespace-nowrap">
        Confidence: {confidence}
      </span>
    </div>

    <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs">
      {Array.isArray(keyInsights) && keyInsights.length > 0 && (
        <div className="rounded-xl bg-slate-50/80 border border-slate-200/80 p-3.5 space-y-1.5">
          <p className="text-[10px] font-bold uppercase tracking-wider text-slate-600">
            Key Insights
          </p>
          <ul className="list-disc pl-4 space-y-1 text-slate-800">
            {keyInsights.slice(0, 3).map((item, idx) => (
              <li key={idx} className="leading-relaxed break-words">
                {item}
              </li>
            ))}
          </ul>
        </div>
      )}

      {businessMeaning && (
        <div className="rounded-xl bg-warning-soft/50 border border-warning-border p-3.5 space-y-1.5">
          <p className="text-[10px] font-bold uppercase tracking-wider text-warning-ink">
            Business Meaning (Why It Matters)
          </p>
          <p className="text-slate-800 leading-relaxed break-words">{businessMeaning}</p>
        </div>
      )}
    </div>

    {(evidence || recommendedAction) && (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs pt-1 border-t border-slate-100">
        {evidence && (
          <p className="text-slate-700 leading-relaxed break-words">
            <strong className="text-slate-900">Evidence: </strong>
            {evidence}
          </p>
        )}
        {recommendedAction && (
          <p className="text-primary font-medium leading-relaxed break-words">
            <strong className="text-slate-900">Recommended Action: </strong>
            {recommendedAction}
          </p>
        )}
      </div>
    )}
  </section>
);

/**
 * Mandatory Founder Action Closer for every major report section.
 */
export const FounderNextStepCallout = ({
  category = 'Validate Assumptions',
  action,
  steps = [],
}) => {
  const cleanSteps = Array.isArray(steps) ? steps.filter(Boolean).slice(0, 3) : [];
  if (!action && cleanSteps.length === 0) return null;

  return (
    <aside
      aria-label="What should the founder do next?"
      className="rounded-2xl border border-blue-200 bg-primary-soft/60 p-4 sm:p-5 space-y-2.5 print-avoid-break"
    >
      <div className="flex flex-wrap items-center justify-between gap-2">
        <p className="text-xs font-bold uppercase tracking-wider text-primary">
          What should the founder do next?
        </p>
        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-surface text-slate-800 border border-blue-200">
          {category}
        </span>
      </div>
      {action && (
        <p className="text-xs sm:text-sm font-semibold text-slate-900 leading-relaxed break-words">
          {action}
        </p>
      )}
      {cleanSteps.length > 0 && (
        <ul className="list-disc pl-5 space-y-1 text-xs text-slate-700">
          {cleanSteps.map((step, idx) => (
            <li key={idx} className="leading-relaxed break-words">
              {step}
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
};
