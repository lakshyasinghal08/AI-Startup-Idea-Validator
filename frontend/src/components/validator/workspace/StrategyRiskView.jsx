import React from 'react';
import { Grid } from 'lucide-react';
import Card from '@/components/common/Card';
import {
  FounderNextStepCallout,
  InsightCard,
  SectionInsightFrame,
} from '@/components/common/WorkspacePatterns';
import {
  BusinessScorecardSection,
  RisksAndAssumptionsSection,
} from '@/components/validator/StrategicVisuals';
import {
  RiskPriorityMatrix,
  ScorecardDistributionBar,
} from '@/components/validator/workspace/DecisionVisuals';
import { dedupeUniqueTexts } from '@/utils/intelligenceTransform';

/**
 * View 3 — Strategy & Risks:
 * BI Frame -> Risk Priority Matrix -> SWOT Strategic Matrix -> Business Scorecard Profile -> Assumptions -> Founder Action.
 */
export const StrategyRiskView = ({ report }) => {
  const swot = report?.swot_analysis || report?.swot || {};
  const scorecard = report?.strategic_decision?.business_scorecard || [];
  const exec = report?.strategic_decision?.executive_decision;
  const confidence =
    exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';

  const topRisk =
    exec?.top_risks?.[0] ||
    report?.risks?.[0] ||
    (Array.isArray(swot.threats) ? swot.threats[0] : '') ||
    'Validate willingness-to-pay before committing full build spend.';

  const topStrength = (Array.isArray(swot.strengths) ? swot.strengths[0] : '') || 'Focused workflow value proposition.';
  const topMitigation =
    (Array.isArray(swot.risk_mitigation_recommendations) ? swot.risk_mitigation_recommendations[0] : '') ||
    exec?.immediate_next_actions?.[0] ||
    'Neutralize top adoption risk with manual design-partner onboarding.';

  return (
    <div className="space-y-6 animate-panel-in">
      <SectionInsightFrame
        title="Strategic Risk & Viability Assessment"
        executiveSummary={
          swot.overall_strategic_summary ||
          `Balances primary moat advantage (${topStrength}) against top execution risk (${topRisk}).`
        }
        keyInsights={dedupeUniqueTexts(
          [
            `Primary Leverage: ${topStrength}`,
            `Primary Blocker: ${topRisk}`,
            `Scorecard Coverage: ${scorecard.length || 11} strategic evaluation dimensions.`,
          ],
          3
        )}
        businessMeaning="Resolving P0 blockers before writing secondary features protects capital efficiency and pilot retention."
        evidence={`${scorecard.length || 11} scorecard dimensions evaluated alongside SWOT and cross-stage consistency checks.`}
        recommendedAction={topMitigation}
        confidence={confidence}
      />

      <RiskPriorityMatrix report={report} />

      <Card
        title="SWOT Strategic Matrix"
        subtitle="Internal advantages vs. external realities — why each factor changes execution priority"
        icon={Grid}
        iconClassName="text-purple-600 bg-purple-50 border-purple-100"
      >
        <div className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <InsightCard label="Strengths (Leverage First)" tone="success">
              <ul className="space-y-1.5 list-disc pl-4">
                {dedupeUniqueTexts(swot.strengths, 5).map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </InsightCard>

            <InsightCard label="Weaknesses (Mitigate Early)" tone="warning">
              <ul className="space-y-1.5 list-disc pl-4">
                {dedupeUniqueTexts(swot.weaknesses, 5).map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </InsightCard>

            <InsightCard label="Opportunities (Capture Wedge)" tone="primary">
              <ul className="space-y-1.5 list-disc pl-4">
                {dedupeUniqueTexts(swot.opportunities, 5).map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </InsightCard>

            <InsightCard label="Threats (Monitor Closely)" tone="danger">
              <ul className="space-y-1.5 list-disc pl-4">
                {dedupeUniqueTexts(swot.threats, 5).map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>
            </InsightCard>
          </div>
        </div>
      </Card>

      <div id="report-scorecard" className="space-y-4">
        <ScorecardDistributionBar scorecard={scorecard} />
        <BusinessScorecardSection scorecard={scorecard} />
      </div>

      <div id="report-risks">
        <RisksAndAssumptionsSection report={report} />
      </div>

      <FounderNextStepCallout
        category="Validate Assumptions & Risk Safeguards"
        action={topMitigation}
        steps={[
          `De-risk "${topRisk}" via narrow pilot constraints before broader rollout.`,
          exec?.critical_assumptions_to_validate?.[0] || 'Confirm critical buyer assumptions before locking annual contracts.',
        ]}
      />
    </div>
  );
};

export default StrategyRiskView;
