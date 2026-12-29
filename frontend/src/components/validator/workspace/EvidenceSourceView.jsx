import React, { useMemo } from 'react';
import { AlertTriangle, BookOpen, CheckCircle2, ExternalLink, HelpCircle } from 'lucide-react';
import Card from '@/components/common/Card';
import {
  FounderNextStepCallout,
  InsightCard,
  SectionInsightFrame,
} from '@/components/common/WorkspacePatterns';
import { ConfidenceMeter } from '@/components/validator/workspace/DecisionVisuals';
import { buildEvidenceCardsData } from '@/utils/intelligenceTransform';

/**
 * View 5 — Polished Evidence Experience:
 * Transforms external citations into consulting Evidence Cards showing:
 * Source -> Extracted Insight -> Business Impact -> Confidence -> Validation Needed.
 */
export const EvidenceSourceView = ({ report }) => {
  const decision = report?.strategic_decision;
  const exec = decision?.executive_decision;
  const market = report?.market_analysis || {};

  const confidence =
    exec?.verdict_confidence || market?.evidence_confidence || 'Moderate';

  const evidenceCards = useMemo(() => buildEvidenceCardsData(report), [report]);

  const missingEvidence = Array.isArray(market?.missing_evidence)
    ? market.missing_evidence.filter(Boolean)
    : [];

  const criticalAssumptions = Array.isArray(exec?.critical_assumptions_to_validate)
    ? exec.critical_assumptions_to_validate.filter(Boolean)
    : [];

  const evidenceNote =
    market?.evidence_note ||
    (evidenceCards.length > 0
      ? `Confidence rated "${confidence}" across ${evidenceCards.length} independent source(s) validating buyer spend and market gaps.`
      : 'Current evidence is limited. Primary buyer interviews should validate willingness-to-pay directly.');

  return (
    <div className="space-y-6 animate-panel-in">
      <Card
        title="Evidence & Verification Brief"
        subtitle="Synthesized third-party market proof translating retrieved sources into business impact"
        icon={BookOpen}
        iconClassName="text-primary bg-primary-soft border-blue-100"
        headerAction={
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1 rounded-full bg-slate-100 text-slate-800 border border-slate-200">
            <CheckCircle2 className="w-3.5 h-3.5 text-success" aria-hidden="true" />
            <span>Confidence: {confidence}</span>
          </span>
        }
      >
        <div className="space-y-6">
          <SectionInsightFrame
            title="Evidence Synthesis Brief"
            executiveSummary={evidenceNote}
            keyInsights={[
              `${evidenceCards.length} independent web source(s) distilled into actionable commercial benchmarks.`,
              missingEvidence[0] || 'All major quantitative and competitive proof vectors checked.',
            ]}
            businessMeaning={
              missingEvidence.length > 0
                ? 'Unverified evidence gaps define exactly where founder discovery calls must replace assumptions.'
                : 'Independent source diversity lowers market-timing risk ahead of initial build investment.'
            }
            evidence={`Confidence rated ${confidence} across ${evidenceCards.length} tracked reference domain(s).`}
            recommendedAction={
              criticalAssumptions[0] ||
              'Verify pricing tolerance and incumbent switching friction directly in 5–10 buyer interviews.'
            }
            confidence={confidence}
          />

          <ConfidenceMeter confidence={confidence} sourcesCount={evidenceCards.length} />

          <div className="space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
              Synthesized Intelligence Cards ({evidenceCards.length})
            </h3>

            {evidenceCards.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {evidenceCards.map((card) => (
                  <article
                    key={card.url}
                    className="rounded-xl border border-slate-200 bg-surface p-4 sm:p-5 space-y-3 shadow-sm print-avoid-break flex flex-col justify-between hover:border-slate-300 transition"
                  >
                    <div className="space-y-2.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-primary-soft text-primary border border-blue-200">
                          {card.sourceType}
                        </span>
                        <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-muted-soft text-slate-700">
                          Confidence: {card.confidence}
                        </span>
                      </div>

                      <h4 className="text-sm font-bold text-slate-900 leading-snug break-words">
                        {card.title}
                      </h4>

                      <div className="space-y-2 text-xs">
                        <p className="text-slate-700 leading-relaxed break-words">
                          <strong className="text-slate-900">Finding: </strong>
                          {card.finding}
                        </p>
                        <p className="text-slate-700 leading-relaxed break-words">
                          <strong className="text-slate-900">Interpretation: </strong>
                          {card.interpretation}
                        </p>
                        <div className="rounded-lg bg-success-soft/60 border border-success-border px-3 py-2 text-slate-800">
                          <strong className="text-success-ink block text-[10px] uppercase tracking-wider">
                            Business Impact
                          </strong>
                          <span className="mt-0.5 block break-words">{card.businessImpact}</span>
                        </div>
                        <p className="text-slate-700 leading-relaxed break-words">
                          <strong className="text-warning-ink">Validation Needed: </strong>
                          {card.recommendation}
                        </p>
                      </div>
                    </div>

                    <div className="pt-2 border-t border-slate-100">
                      <a
                        href={card.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline"
                      >
                        <span>Source: {card.host}</span>
                        <ExternalLink className="w-3 h-3" aria-hidden="true" />
                      </a>
                    </div>
                  </article>
                ))}
              </div>
            ) : (
              <p className="text-xs sm:text-sm text-muted bg-slate-50 border border-slate-200 rounded-xl p-4">
                Current evidence is limited. Conduct primary customer interviews to verify demand and pricing hypotheses.
              </p>
            )}
          </div>

          {(missingEvidence.length > 0 || criticalAssumptions.length > 0) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              {missingEvidence.length > 0 && (
                <InsightCard label="Evidence Gaps to Close" icon={AlertTriangle} tone="warning">
                  <ul className="list-disc pl-4 space-y-1.5">
                    {missingEvidence.map((gap, idx) => (
                      <li key={idx}>{gap}</li>
                    ))}
                  </ul>
                </InsightCard>
              )}

              {criticalAssumptions.length > 0 && (
                <InsightCard label="Validation Needed Before Scale" icon={HelpCircle} tone="neutral">
                  <ul className="list-disc pl-4 space-y-1.5">
                    {criticalAssumptions.map((item, idx) => (
                      <li key={idx}>{item}</li>
                    ))}
                  </ul>
                </InsightCard>
              )}
            </div>
          )}

          <FounderNextStepCallout
            category="Close Evidence Gaps"
            action="Replace unverified assumptions with primary discovery data before scaling."
            steps={[
              missingEvidence[0] || 'Confirm target pricing tolerance across 10 discovery interviews.',
              criticalAssumptions[0] || 'Validate incumbent switching triggers with live workflow demos.',
            ]}
          />
        </div>
      </Card>
    </div>
  );
};

export default EvidenceSourceView;
