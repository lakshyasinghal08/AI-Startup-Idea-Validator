import React, { useMemo } from 'react';
import { AlertTriangle, BookOpen, CheckCircle2, ExternalLink, HelpCircle } from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard } from '@/components/common/WorkspacePatterns';
import { buildEvidenceCardsData } from '@/utils/intelligenceTransform';

/**
 * View 5 — Evidence & Sources: Transforms raw search URLs into curated
 * Evidence Cards containing Title, Type, Key Extracted Insight, Business Impact & Confidence.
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
      ? `Confidence rated "${confidence}" across ${evidenceCards.length} curated web evidence source(s) and cross-stage synthesis.`
      : `Confidence rated "${confidence}". Live web sources were limited; treat numeric projections as directional hypotheses.`);

  return (
    <div className="space-y-6">
      <Card
        title="Evidence & Verification Audit"
        subtitle="Curated third-party evidence translating retrieved web data into business implications"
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
          <InsightCard label={`Confidence Rationale (${confidence})`} tone="primary">
            {evidenceNote}
          </InsightCard>

          <div className="space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-600">
              Evidence Cards ({evidenceCards.length})
            </h3>

            {evidenceCards.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {evidenceCards.map((card) => (
                  <article
                    key={card.url}
                    className="rounded-xl border border-slate-200 bg-surface p-4 space-y-2.5 shadow-sm print-avoid-break flex flex-col justify-between"
                  >
                    <div className="space-y-2">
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

                      <div className="text-xs space-y-1.5">
                        <p className="text-slate-700 leading-relaxed break-words">
                          <strong className="text-slate-900">Key Insight: </strong>
                          {card.insight}
                        </p>
                        <p className="text-slate-600 leading-relaxed break-words">
                          <strong className="text-success-ink">Business Impact: </strong>
                          {card.impact}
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
                        <span>Open {card.host}</span>
                        <ExternalLink className="w-3 h-3" aria-hidden="true" />
                      </a>
                    </div>
                  </article>
                ))}
              </div>
            ) : (
              <p className="text-xs sm:text-sm text-muted bg-slate-50 border border-slate-200 rounded-xl p-4">
                No direct external URLs were returned for this query; validate buyer assumptions directly through customer interviews.
              </p>
            )}
          </div>

          {(missingEvidence.length > 0 || criticalAssumptions.length > 0) && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
              {missingEvidence.length > 0 && (
                <InsightCard label="Missing Evidence & Unverified Gaps" icon={AlertTriangle} tone="warning">
                  <ul className="list-disc pl-4 space-y-1.5">
                    {missingEvidence.map((gap, idx) => (
                      <li key={idx}>{gap}</li>
                    ))}
                  </ul>
                </InsightCard>
              )}

              {criticalAssumptions.length > 0 && (
                <InsightCard label="Critical Assumptions to Validate First" icon={HelpCircle} tone="neutral">
                  <ul className="list-disc pl-4 space-y-1.5">
                    {criticalAssumptions.map((item, idx) => (
                      <li key={idx}>{item}</li>
                    ))}
                  </ul>
                </InsightCard>
              )}
            </div>
          )}
        </div>
      </Card>
    </div>
  );
};

export default EvidenceSourceView;
