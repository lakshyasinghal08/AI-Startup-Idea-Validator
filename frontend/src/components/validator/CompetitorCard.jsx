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

  // Handle plain domain strings like "interviewing.io" or "careerclutch.ai"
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

  return (
    <article className="bg-slate-50/70 border border-slate-200 rounded-xl p-5 flex flex-col justify-between gap-4 hover:border-slate-300 transition">
      <div className="space-y-3.5">
        {/* Header: Name + Market Position */}
        <div className="flex items-start justify-between gap-3">
          <div className="space-y-1 min-w-0">
            <h4 className="text-base font-bold text-slate-900 leading-snug">{name}</h4>
            {linkInfo ? (
              <a
                href={linkInfo.href}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-600 hover:text-blue-700 hover:underline focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-600 rounded"
              >
                <Globe className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>{linkInfo.label}</span>
                <ExternalLink className="w-3 h-3 flex-shrink-0" aria-hidden="true" />
              </a>
            ) : source ? (
              <span className="inline-flex items-center gap-1.5 text-xs text-slate-500">
                <Globe className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>{source}</span>
              </span>
            ) : null}
          </div>

          {marketPosition && (
            <span className="inline-flex items-center text-[11px] font-semibold bg-blue-50 text-blue-700 px-2.5 py-1 rounded-md border border-blue-100 flex-shrink-0">
              {marketPosition}
            </span>
          )}
        </div>

        {/* Offering */}
        {offering && (
          <p className="text-xs sm:text-sm text-slate-700 leading-relaxed">
            {offering}
          </p>
        )}

        {/* Metadata Pills: Target Market & Pricing */}
        {(targetMarket || pricing) && (
          <div className="grid grid-cols-1 gap-2 pt-1 text-xs">
            {targetMarket && (
              <div className="flex items-start gap-2 bg-white border border-slate-200/80 rounded-lg px-3 py-2">
                <Users className="w-3.5 h-3.5 text-slate-400 mt-0.5 flex-shrink-0" aria-hidden="true" />
                <div>
                  <span className="font-semibold text-slate-700">Target Market: </span>
                  <span className="text-slate-600">{targetMarket}</span>
                </div>
              </div>
            )}
            {pricing && (
              <div className="flex items-start gap-2 bg-white border border-slate-200/80 rounded-lg px-3 py-2">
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
            <div className="bg-emerald-50/70 border border-emerald-200/80 rounded-lg p-3 space-y-1.5">
              <p className="text-xs font-semibold text-emerald-800 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>Key Strengths</span>
              </p>
              <ul className="list-disc pl-4 space-y-1 text-xs text-emerald-900 leading-relaxed">
                {strengths.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </div>
          )}

          {weaknesses.length > 0 && (
            <div className="bg-amber-50/70 border border-amber-200/80 rounded-lg p-3 space-y-1.5">
              <p className="text-xs font-semibold text-amber-800 flex items-center gap-1.5">
                <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0" aria-hidden="true" />
                <span>Key Weaknesses</span>
              </p>
              <ul className="list-disc pl-4 space-y-1 text-xs text-amber-900 leading-relaxed">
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
