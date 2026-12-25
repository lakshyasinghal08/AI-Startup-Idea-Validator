import React from 'react';
import { Grid } from 'lucide-react';
import Card from '@/components/common/Card';
import { InsightCard } from '@/components/common/WorkspacePatterns';
import {
  BusinessScorecardSection,
  RisksAndAssumptionsSection,
} from '@/components/validator/StrategicVisuals';
import {
  RiskPriorityMatrix,
  ScorecardDistributionBar,
} from '@/components/validator/workspace/DecisionVisuals';

/**
 * View 3 — Strategy & Risks:
 * Risk Priority Matrix (high vs moderate blockers) -> SWOT 2x2 -> Scorecard Distribution + Bars -> Assumptions.
 */
export const StrategyRiskView = ({ report }) => {
  const swot = report?.swot_analysis || report?.swot || {};
  const scorecard = report?.strategic_decision?.business_scorecard || [];

  return (
    <div className="space-y-6">
      <RiskPriorityMatrix report={report} />

      <Card
        title="SWOT Strategic Matrix"
        subtitle="Internal execution advantages paired against external market forces"
        icon={Grid}
        iconClassName="text-purple-600 bg-purple-50 border-purple-100"
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <InsightCard label="Strengths (Internal)" tone="success">
            <ul className="space-y-1.5 list-disc pl-4">
              {(swot.strengths || []).map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </InsightCard>

          <InsightCard label="Weaknesses (Internal)" tone="warning">
            <ul className="space-y-1.5 list-disc pl-4">
              {(swot.weaknesses || []).map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </InsightCard>

          <InsightCard label="Opportunities (External)" tone="primary">
            <ul className="space-y-1.5 list-disc pl-4">
              {(swot.opportunities || []).map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </InsightCard>

          <InsightCard label="Threats (External)" tone="danger">
            <ul className="space-y-1.5 list-disc pl-4">
              {(swot.threats || []).map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </InsightCard>
        </div>
      </Card>

      <div id="report-scorecard" className="space-y-4">
        <ScorecardDistributionBar scorecard={scorecard} />
        <BusinessScorecardSection scorecard={scorecard} />
      </div>

      <div id="report-risks">
        <RisksAndAssumptionsSection report={report} />
      </div>
    </div>
  );
};

export default StrategyRiskView;
