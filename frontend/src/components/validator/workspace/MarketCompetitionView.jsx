import React, { useMemo, useState } from 'react';
import {
  AlertTriangle,
  Award,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  Globe,
  Swords,
  Tag,
  TrendingUp,
} from 'lucide-react';
import Card from '@/components/common/Card';
import {
  FounderNextStepCallout,
  InsightCard,
  MetricCard,
  SectionInsightFrame,
} from '@/components/common/WorkspacePatterns';
import CompetitorComparisonTable from '@/components/validator/CompetitorComparisonTable';
import {
  CompetitionPositionMap,
  MarketOpportunityIndicator,
} from '@/components/validator/workspace/DecisionVisuals';
import {
  dedupeUniqueTexts,
  deriveCompetitiveBrief,
  deriveMarketBriefing,
} from '@/utils/intelligenceTransform';

const parseMetricHeadline = (rawText) => {
  if (!rawText || typeof rawText !== 'string') {
    return { headline: 'Limited', detail: 'Current evidence is limited.' };
  }
  const currencyMatch = rawText.match(/(\$[\d,.]+\s?(?:[BMKTbmkt]|billion|million|trillion)?)/);
  const percentMatch = rawText.match(/([\d,.]+%\s?(?:CAGR)?)/i);
  const headline = currencyMatch ? currencyMatch[1].trim() : percentMatch ? percentMatch[1].trim() : 'Qualitative';
  return { headline, detail: rawText.trim() };
};

/**
 * View 2 — Market & Competitive Intelligence Redesign:
 * Translates raw search evidence into Market Insight, Opportunity, Growth Drivers,
 * Customer Demand, Business Meaning, Founder Recommendation + Competitor Storytelling
 * culminating in "So Where Is YOUR Opportunity?".
 */
export const MarketCompetitionView = ({ report }) => {
  const [showRawSizing, setShowRawSizing] = useState(false);
  const [showMatrixTable, setShowMatrixTable] = useState(false);

  const demandScore = Number(report?.scores?.market_demand ?? 82);
  const market = report?.market_analysis || report?.market_potential || {};

  const briefing = useMemo(() => deriveMarketBriefing(report), [report]);
  const compBrief = useMemo(() => deriveCompetitiveBrief(report), [report]);

  const sizingCards = useMemo(
    () => [
      { label: 'TAM (Total Market)', ...parseMetricHeadline(market?.tam), tone: 'neutral' },
      { label: 'SAM (Serviceable)', ...parseMetricHeadline(market?.sam), tone: 'primary' },
      { label: 'SOM (Near-Term Wedge)', ...parseMetricHeadline(market?.som), tone: 'success' },
      { label: 'CAGR (Growth Rate)', ...parseMetricHeadline(market?.cagr), tone: 'neutral' },
    ],
    [market]
  );

  return (
    <div className="space-y-6 animate-panel-in">
      {/* 1. MARKET INTELLIGENCE TRANSFORMATION (No raw search dump) */}
      <Card
        title="Market Intelligence"
        subtitle="Commercial demand, growth drivers, business meaning, and market-entry recommendation"
        icon={TrendingUp}
        iconClassName="text-success bg-success-soft border-success-border"
        headerAction={
          <button
            type="button"
            onClick={() => setShowRawSizing((prev) => !prev)}
            className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-2.5 py-1 rounded-lg bg-muted-soft border border-muted-border transition no-print"
          >
            <span>{showRawSizing ? 'Hide Sizing Breakdown' : 'View Sizing Figures'}</span>
            {showRawSizing ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        }
      >
      <div className="space-y-5">
          {briefing.isLimitedEvidence && (
            <div
              role="note"
              className="rounded-xl border border-warning-border bg-warning-soft/70 px-4 py-3 text-xs text-warning-ink flex items-center gap-2.5"
            >
              <AlertTriangle className="w-4 h-4 text-warning flex-shrink-0" aria-hidden="true" />
              <span>{briefing.limitedNotice}</span>
            </div>
          )}

          <SectionInsightFrame
            title="Market Assessment Brief"
            executiveSummary={briefing.marketInsight}
            keyInsights={dedupeUniqueTexts(
              [
                briefing.marketOpportunity,
                briefing.customerDemand,
                briefing.growthDrivers[0],
              ],
              3
            )}
            businessMeaning={briefing.businessMeaning}
            evidence={`${briefing.sourcesCount} market source(s) • TAM: ${market?.tam || 'Qualitative demand signal'}`}
            recommendedAction={briefing.founderRecommendation}
            confidence={briefing.confidence}
          />

          <MarketOpportunityIndicator
            demandScore={demandScore}
            verifiedSourcesCount={briefing.sourcesCount}
            cagrText={market?.cagr || market?.tam}
          />

          {/* Distilled Consulting Market Blocks (no repetitive summary dump) */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <InsightCard label="Market Insight" tone="neutral">
              {briefing.customerDemand}
            </InsightCard>

            <InsightCard label="Growth Drivers" tone="success">
              <ul className="list-disc pl-4 space-y-1">
                {dedupeUniqueTexts(briefing.growthDrivers, 4).map((driver, idx) => (
                  <li key={idx}>{driver}</li>
                ))}
              </ul>
            </InsightCard>
          </div>

          {/* Expandable Detailed Sizing Figures */}
          <div className={showRawSizing ? 'grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 pt-2 border-t border-slate-100' : 'hidden print:grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5 pt-2 border-t border-slate-100'}>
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
        </div>
      </Card>

      {/* 2. COMPETITOR INTELLIGENCE REDESIGN */}
      <Card
        title="Competitive Intelligence & Opportunity Wedge"
        subtitle="Who serves this market, what they solve, where they fail, and how your startup wins"
        icon={Swords}
        iconClassName="text-warning bg-warning-soft border-warning-border"
        headerAction={
          compBrief.rawCompetitors.length > 0 && (
            <button
              type="button"
              onClick={() => setShowMatrixTable((prev) => !prev)}
              className="inline-flex items-center gap-1 text-xs font-semibold text-slate-700 hover:text-slate-900 px-2.5 py-1 rounded-lg bg-muted-soft border border-muted-border transition no-print"
            >
              <span>{showMatrixTable ? 'Hide Comparison Table' : 'Compare Matrix Table'}</span>
              {showMatrixTable ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          )
        }
      >
        <div className="space-y-6">
          {/* Who serves this market summary */}
          <InsightCard label="Who Serves This Market?" tone="neutral">
            {compBrief.whoServesMarket}
          </InsightCard>

          <CompetitionPositionMap competitors={compBrief.profiles} startupName={report?.title} />

          {/* Redesigned Competitor Intelligence Cards */}
          {compBrief.profiles.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {compBrief.profiles.map((comp) => {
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
                    className="rounded-xl border border-slate-200 bg-surface p-4 sm:p-5 space-y-3 shadow-sm print-avoid-break flex flex-col justify-between hover:border-slate-300 transition"
                  >
                    <div className="space-y-3">
                      <div className="flex items-start justify-between gap-2 border-b border-slate-100 pb-2.5">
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
                            <span className="inline-flex items-center gap-1 text-[11px] font-medium px-2 py-0.5 rounded-full bg-muted-soft text-slate-700 border border-muted-border">
                              <Tag className="w-3 h-3 text-muted" aria-hidden="true" />
                              <span>{comp.pricingPosition}</span>
                            </span>
                          </div>
                        </div>
                        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-primary-soft text-primary border border-blue-100 flex-shrink-0">
                          {comp.marketPosition}
                        </span>
                      </div>

                      <dl className="space-y-2 text-xs">
                        <div>
                          <dt className="font-bold text-slate-900 inline">Who they serve: </dt>
                          <dd className="text-slate-700 inline break-words">{comp.whoTheyServe}</dd>
                        </div>
                        <div>
                          <dt className="font-bold text-slate-900 inline">Problem they solve: </dt>
                          <dd className="text-slate-700 inline break-words">{comp.problemSolved}</dd>
                        </div>
                        <div className="rounded-lg bg-warning-soft/60 border border-warning-border px-3 py-2">
                          <dt className="font-bold text-warning-ink block text-[10px] uppercase tracking-wider">
                            Where They Are Weak
                          </dt>
                          <dd className="text-slate-800 mt-0.5 break-words">{comp.weakness}</dd>
                        </div>
                        <div className="rounded-lg bg-success-soft/60 border border-success-border px-3 py-2">
                          <dt className="font-bold text-success-ink block text-[10px] uppercase tracking-wider">
                            Where Your Startup Wins
                          </dt>
                          <dd className="text-slate-900 font-medium mt-0.5 break-words">{comp.whereYouWin}</dd>
                        </div>
                      </dl>
                    </div>

                    <p className="text-[11px] text-muted border-t border-slate-100 pt-2 break-words">
                      <strong className="text-slate-800">Differentiation Strategy: </strong>
                      {comp.differentiationStrategy}
                    </p>
                  </article>
                );
              })}
            </div>
          ) : (
            <p className="text-sm text-muted bg-slate-50 border border-slate-200 rounded-xl p-4">
              Current evidence is limited. No entrenched competitors matched the current search terms.
            </p>
          )}

          {/* Expandable Comparison Matrix */}
          <div className={showMatrixTable ? 'block' : 'hidden print:block'}>
            <CompetitorComparisonTable competitors={compBrief.rawCompetitors} />
          </div>

          {/* Mandatory Closer: "So Where Is YOUR Opportunity?" */}
          <div className="rounded-2xl bg-slate-900 text-white p-5 sm:p-6 space-y-3 shadow-sm print-avoid-break">
            <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-emerald-300">
              <Award className="w-4 h-4" aria-hidden="true" />
              <span>So Where Is YOUR Opportunity?</span>
            </div>
            <p className="text-sm sm:text-base font-medium text-slate-50 leading-relaxed break-words">
              {compBrief.whereIsYourOpportunity}
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1 border-t border-white/10 text-xs text-slate-200">
              <p className="break-words">
                <strong className="text-blue-300">Differentiation Strategy: </strong>
                {compBrief.differentiationStrategy}
              </p>
              <p className="break-words">
                <strong className="text-emerald-300">Defensible Moat: </strong>
                {compBrief.moats[0]}
              </p>
            </div>
          </div>

          <FounderNextStepCallout
            category="Improve Differentiation & Pricing Experiments"
            action={
              report?.competitor_analysis?.recommendation ||
              briefing.founderRecommendation
            }
            steps={[
              compBrief.profiles[0]?.hasExplicitPricing
                ? `Run pricing interviews anchoring directly against ${compBrief.profiles[0].name} (${compBrief.profiles[0].pricingPosition}).`
                : 'Test starter vs team pricing willingness with 5–10 prospective buyers.',
              `Lead demos with your primary differentiation wedge: ${compBrief.whereIsYourOpportunity}`,
            ]}
          />
        </div>
      </Card>
    </div>
  );
};

export default MarketCompetitionView;
