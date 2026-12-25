import React, { useMemo, useState } from 'react';
import { Award, ChevronDown, ChevronUp, ExternalLink, Globe, Swords, Tag, TrendingUp } from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard, MetricCard } from '@/components/common/WorkspacePatterns';
import CompetitorComparisonTable from '@/components/validator/CompetitorComparisonTable';
import {
  CompetitionPositionMap,
  MarketOpportunityIndicator,
} from '@/components/validator/workspace/DecisionVisuals';
import {
  deriveMarketInsights,
  enrichCompetitorProfile,
} from '@/utils/intelligenceTransform';

const parseMetricHeadline = (rawText) => {
  if (!rawText || typeof rawText !== 'string') {
    return { headline: 'Qualitative', detail: 'Directional signal from current search evidence.' };
  }
  const currencyMatch = rawText.match(/(\$[\d,.]+\s?(?:[BMKTbmkt]|billion|million|trillion)?)/);
  const percentMatch = rawText.match(/([\d,.]+%\s?(?:CAGR)?)/i);
  const headline = currencyMatch ? currencyMatch[1].trim() : percentMatch ? percentMatch[1].trim() : 'Qualitative';
  return { headline, detail: rawText.trim() };
};

/**
 * View 2 — Market & Competitive Intelligence:
 * Market Opportunity Indicator -> Structured Market Insight Cards (Signal/Evidence/Meaning/Opportunity)
 * -> Competition Position Map -> "Where You Can Win" -> Upgraded Competitor Cards + Toggleable Matrix.
 */
export const MarketCompetitionView = ({ report }) => {
  const [showRawSizing, setShowRawSizing] = useState(false);
  const [showMatrixTable, setShowMatrixTable] = useState(false);

  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const market = report?.market_analysis || report?.market_potential || {};
  const verifiedSourcesCount = Array.isArray(market?.source_urls) ? market.source_urls.length : 0;

  const marketInsights = useMemo(() => deriveMarketInsights(report), [report]);
  const trends = useMemo(
    () =>
      Array.isArray(report?.market_trends)
        ? report.market_trends
        : Array.isArray(market?.trends)
          ? market.trends
          : [],
    [report, market]
  );

  const rawGap =
    report?.competitor_analysis?.market_gap ||
    (Array.isArray(report?.competitor_analysis?.market_gaps)
      ? report.competitor_analysis.market_gaps[0]
      : '');
  const marketGapText =
    rawGap && typeof rawGap === 'object'
      ? rawGap.gap || rawGap.opportunity || rawGap.unmet_customer_need
      : rawGap || 'Clear opportunity exists for vertical-specific automated workflow intelligence.';

  const rawCompetitors = useMemo(() => {
    if (report?.competitor_analysis?.direct_competitors?.length > 0) {
      return report.competitor_analysis.direct_competitors;
    }
    return Array.isArray(report?.competitors) ? report.competitors : [];
  }, [report]);

  const enrichedCompetitors = useMemo(
    () => rawCompetitors.map((c, idx) => enrichCompetitorProfile(c, idx, marketGapText)),
    [rawCompetitors, marketGapText]
  );

  const sizingCards = useMemo(
    () => [
      { label: 'TAM (Total Market)', ...parseMetricHeadline(market?.tam), tone: 'neutral' },
      { label: 'SAM (Serviceable)', ...parseMetricHeadline(market?.sam), tone: 'primary' },
      { label: 'SOM (Near-Term Wedge)', ...parseMetricHeadline(market?.som), tone: 'success' },
      { label: 'CAGR (Growth Rate)', ...parseMetricHeadline(market?.cagr), tone: 'neutral' },
    ],
    [market]
  );

  const moats = Array.isArray(report?.competitor_analysis?.defensive_moats)
    ? report.competitor_analysis.defensive_moats
    : ['Proprietary workflow feedback loops compounding fit over time.'];

  return (
    <div className="space-y-6">
      {/* 1. MARKET INTELLIGENCE REDESIGN */}
      <Card
        title="Market Intelligence & Buyer Implications"
        subtitle="Verified market signals translated into buyer meaning and commercial opportunity"
        icon={TrendingUp}
        iconClassName="text-success bg-success-soft border-success-border"
        headerAction={
          <button
            type="button"
            onClick={() => setShowRawSizing((prev) => !prev)}
            className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-2.5 py-1 rounded-lg bg-muted-soft border border-muted-border transition no-print"
          >
            <span>{showRawSizing ? 'Hide Sizing Figures' : 'Inspect Sizing Details'}</span>
            {showRawSizing ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        }
      >
        <div className="space-y-5">
          <MarketOpportunityIndicator
            demandScore={demandScore}
            verifiedSourcesCount={verifiedSourcesCount}
            cagrText={market?.cagr || market?.tam}
          />

          {/* Structured Market Insight Cards */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {marketInsights.map((ins) => (
              <div
                key={ins.id}
                className="rounded-xl border border-slate-200 bg-surface p-4 sm:p-5 space-y-3 print-avoid-break shadow-sm"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-2.5">
                  <div>
                    <p className="text-[10px] font-bold uppercase tracking-wider text-muted">
                      Market Signal
                    </p>
                    <h3 className="text-sm font-bold text-slate-900">{ins.signal}</h3>
                  </div>
                  <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-primary-soft text-primary border border-blue-200">
                    {ins.evidence}
                  </span>
                </div>

                <div className="space-y-2 text-xs leading-relaxed">
                  <div>
                    <span className="font-bold uppercase tracking-wider text-slate-500 text-[10px] block">
                      Business Meaning (So What?)
                    </span>
                    <p className="text-slate-800 break-words mt-0.5">{ins.meaning}</p>
                  </div>
                  <div className="rounded-lg bg-success-soft/60 border border-success-border p-2.5">
                    <span className="font-bold uppercase tracking-wider text-success-ink text-[10px] block">
                      Commercial Opportunity
                    </span>
                    <p className="text-slate-900 font-medium break-words mt-0.5">{ins.opportunity}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Expandable Detailed Sizing Breakdown (TAM/SAM/SOM/CAGR + All Trends) */}
          <div className={showRawSizing ? 'space-y-4 pt-2 border-t border-slate-100' : 'hidden print:block space-y-4 pt-2 border-t border-slate-100'}>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
              {sizingCards.map((m) => (
                <MetricCard
                  key={m.label}
                  label={m.label}
                  value={m.headline}
                  caption={m.headline === m.detail ? '' : m.detail}
                  tone={m.tone}
                />
              ))}
            </div>

            {trends.length > 0 && (
              <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-2">
                <p className="text-xs font-bold uppercase tracking-wider text-slate-600">
                  Industry Drivers &amp; Adoption Signals
                </p>
                <ul className="text-xs sm:text-sm text-slate-700 space-y-1.5 list-disc pl-5">
                  {trends.map((t, idx) => (
                    <li key={idx} className="leading-relaxed break-words">
                      {t}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      </Card>

      {/* 2. COMPETITIVE INTELLIGENCE & "WHERE YOU CAN WIN" */}
      <Card
        title="Competitive Intelligence"
        subtitle="Grounded landscape analysis highlighting competitor vulnerabilities and your wedge"
        icon={Swords}
        iconClassName="text-warning bg-warning-soft border-warning-border"
        headerAction={
          enrichedCompetitors.length > 0 && (
            <button
              type="button"
              onClick={() => setShowMatrixTable((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-2.5 py-1 rounded-lg bg-muted-soft border border-muted-border transition no-print"
            >
              <span>{showMatrixTable ? 'Hide Comparison Table' : 'View Comparison Table'}</span>
              {showMatrixTable ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          )
        }
      >
        <div className="space-y-6">
          {/* Purposeful 2x2 Visual Map */}
          <CompetitionPositionMap competitors={enrichedCompetitors} startupName={report?.title} />

          {/* "Where You Can Win" Strategic Wedge Highlight */}
          <div className="rounded-xl border border-blue-200 bg-primary-soft/60 p-4 sm:p-5 space-y-3 print-avoid-break">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-primary">
              <Award className="w-4 h-4" aria-hidden="true" />
              <span>Where You Can Win</span>
            </div>
            <p className="text-sm font-semibold text-slate-900 leading-relaxed break-words">
              {marketGapText}
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 pt-1">
              {moats.map((moat, idx) => (
                <div key={idx} className="rounded-lg bg-surface border border-blue-100 px-3 py-2 text-xs text-slate-700">
                  <strong className="text-slate-900">Defensible Moat: </strong>
                  {moat}
                </div>
              ))}
            </div>
          </div>

          {/* Upgraded Competitor Cards */}
          {enrichedCompetitors.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {enrichedCompetitors.map((comp) => {
                let host = '';
                if (comp.source && /^https?:\/\//.test(comp.source)) {
                  try {
                    host = new URL(comp.source).hostname.replace(/^www\./, '');
                  } catch {
                    host = '';
                  }
                }
                return (
                  <article
                    key={comp.name}
                    className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 sm:p-5 space-y-3 print-avoid-break flex flex-col justify-between"
                  >
                    <div className="space-y-3">
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0">
                          <h3 className="text-base font-bold text-slate-900">{comp.name}</h3>
                          <div className="flex flex-wrap items-center gap-2 mt-1">
                            {host && (
                              <a
                                href={comp.source}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center gap-1 text-xs font-medium text-primary hover:underline"
                              >
                                <Globe className="w-3 h-3" aria-hidden="true" />
                                <span>{host}</span>
                                <ExternalLink className="w-3 h-3" aria-hidden="true" />
                              </a>
                            )}
                            <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-surface text-slate-700 border border-slate-200">
                              <Tag className="w-3 h-3 text-muted" aria-hidden="true" />
                              <span>{comp.pricingPosition}</span>
                            </span>
                          </div>
                        </div>
                        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-primary-soft text-primary border border-blue-100 flex-shrink-0">
                          {comp.marketPosition}
                        </span>
                      </div>

                      <div className="space-y-2 text-xs">
                        <p className="text-slate-700 break-words">
                          <strong className="text-slate-900">Who they serve: </strong>
                          {comp.whoTheyServe}
                        </p>
                        <div className="grid grid-cols-1 gap-2">
                          <div className="rounded-lg bg-success-soft/60 border border-success-border px-3 py-2 text-slate-800">
                            <strong className="text-success-ink">Strength: </strong>
                            {comp.strength}
                          </div>
                          <div className="rounded-lg bg-warning-soft/60 border border-warning-border px-3 py-2 text-slate-800">
                            <strong className="text-warning-ink">Weakness: </strong>
                            {comp.weakness}
                          </div>
                        </div>
                      </div>
                    </div>

                    <InsightCard label="Your Differentiation Edge" tone="primary" className="p-3">
                      <span className="text-xs font-medium text-slate-900">{comp.differentiation}</span>
                    </InsightCard>
                  </article>
                );
              })}
            </div>
          ) : (
            <p className="text-sm text-muted bg-slate-50 border border-slate-200 rounded-xl p-4">
              No direct competitors identified in current search evidence.
            </p>
          )}

          {/* Expandable Full Comparison Table */}
          <div className={showMatrixTable ? 'block' : 'hidden print:block'}>
            <CompetitorComparisonTable competitors={rawCompetitors} />
          </div>
        </div>
      </Card>
    </div>
  );
};

export default MarketCompetitionView;
