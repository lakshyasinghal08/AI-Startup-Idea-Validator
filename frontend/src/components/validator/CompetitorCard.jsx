import React from 'react';
import { ExternalLink, Globe, Tag, Users, CheckCircle2, AlertTriangle } from 'lucide-react';

const normalizeSourceLink = (source) => {
  if (!source || typeof source !== 'string') return null;
  const trimmed = source.trim();
  if (!trimmed || trimmed.toLowerCase().includes('not available')) return null;

  if (trimmed.startsWith('http://') || trimmed.startsWith('https://')) {
    return {
      href: trimmed,
      label: trimmed.replace(/^https?:\/\/(www\.)?/, '').split('/')[0],
    };
  }

  if (/^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(\/.*)?$/.test(trimmed)) {
    return {
      href: `https://${trimmed}`,
      label: trimmed.replace(/^www\./, '').split('/')[0],
    };
  }

  return null;
};

export const CompetitorCard = React.memo(({ competitor }) => {
  const isObj = typeof competitor === 'object' && competitor !== null;
  const name = isObj ? competitor.name : String(competitor);
  const offering = isObj ? competitor.offering : null;
  const targetMarket = isObj ? competitor.target_market : null;
  const marketPosition = isObj ? competitor.market_position : null;
  const pricing = isObj ? competitor.pricing : null;
  const source = isObj ? competitor.source : null;
  const strengths = isObj && Array.isArray(competitor.strengths) ? competitor.strengths : [];
  const weaknesses =
    isObj && Array.isArray(competitor.weaknesses)
      ? competitor.weaknesses
      : competitor?.vulnerability
      ? [competitor.vulnerability]
      : [];

  const linkInfo = normalizeSourceLink(source);
  const hasExplicitPricing =
    Boolean(pricing) &&
    !String(pricing).toLowerCase().includes('not available') &&
    !String(pricing).toLowerCase().includes('unlisted');

  return (
    <article className="bg-slate-50/70 border border-slate-200 rounded-xl p-5 flex flex-col justify-between gap-4 hover:border-slate-300 transition print-avoid-break">
      <div className="space-y-3.5">
        {/* Header: Name + Market Position + Clean Pricing Pill */}
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1 min-w-0">
            <h4 className="text-base font-bold text-slate-900 leading-snug">{name}</h4>
            <div className="flex flex-wrap items-center gap-2">
              {linkInfo ? (
                <a
                  href={linkInfo.href}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-primary rounded"
                >
                  <Globe className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                  <span>{linkInfo.label}</span>
                  <ExternalLink className="w-3 h-3 flex-shrink-0" aria-hidden="true" />
                </a>
              ) : source && !String(source).toLowerCase().includes('not available') ? (
                <span className="inline-flex items-center gap-1 text-xs text-muted">
                  <Globe className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                  <span>{source}</span>
                </span>
              ) : null}

              {!hasExplicitPricing && (
                <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-muted-soft text-muted border border-muted-border">
                  <Tag className="w-3 h-3" aria-hidden="true" />
                  <span>Pricing: Unlisted</span>
                </span>
              )}
            </div>
          </div>

          {marketPosition && (
            <span className="inline-flex items-center text-[11px] font-semibold bg-primary-soft text-primary px-2.5 py-1 rounded-md border border-blue-100 flex-shrink-0">
              {marketPosition}
            </span>
          )}
        </div>

        {/* Offering */}
        {offering && (
          <p className="text-xs sm:text-sm text-slate-700 leading-relaxed break-words">
            {offering}
          </p>
        )}

        {/* Metadata Blocks: Only show verbose card when real data exists */}
        {(targetMarket || hasExplicitPricing) && (
          <div className="grid grid-cols-1 gap-2 pt-1 text-xs">
            {targetMarket && (
              <div className="flex items-start gap-2 bg-surface border border-slate-200/80 rounded-lg px-3 py-2">
                <Users className="w-3.5 h-3.5 text-slate-400 mt-0.5 flex-shrink-0" aria-hidden="true" />
                <div>
                  <span className="font-semibold text-slate-700">Target Buyer: </span>
                  <span className="text-slate-600">{targetMarket}</span>
                </div>
              </div>
            )}
            {hasExplicitPricing && (
              <div className="flex items-start gap-2 bg-surface border border-slate-200/80 rounded-lg px-3 py-2">
                <Tag className="w-3.5 h-3.5 text-slate-400 mt-0.5 flex-shrink-0" aria-hidden="true" />
                <div>
                  <span className="font-semibold text-slate-700">Pricing: </span>
                  <span className="text-slate-600">{pricing}</span>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Strengths & Weaknesses */}
        <div className="space-y-2.5 pt-1">
          {strengths.length > 0 && (
            <div className="bg-success-soft/70 border border-success-border rounded-lg p-3 space-y-1.5">
              <p className="text-xs font-semibold text-success-ink flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>Strengths</span>
              </p>
              <ul className="list-disc pl-4 space-y-1 text-xs text-slate-800 leading-relaxed">
                {strengths.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </div>
          )}

          {weaknesses.length > 0 && (
            <div className="bg-warning-soft/70 border border-warning-border rounded-lg p-3 space-y-1.5">
              <p className="text-xs font-semibold text-warning-ink flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>Gaps &amp; Weaknesses</span>
              </p>
              <ul className="list-disc pl-4 space-y-1 text-xs text-slate-800 leading-relaxed">
                {weaknesses.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </article>
  );
});

CompetitorCard.displayName = 'CompetitorCard';

export default CompetitorCard;
