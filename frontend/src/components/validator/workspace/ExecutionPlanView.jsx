import React from 'react';
import {
  FounderNextStepCallout,
  SectionInsightFrame,
} from '@/components/common/WorkspacePatterns';
import {
  ExecutionRoadmapTimeline,
  PriorityActionMatrix,
} from '@/components/validator/StrategicVisuals';
import MVPSection from '@/components/validator/MVPSection';
import GoToMarketSection from '@/components/validator/GoToMarketSection';
import { dedupeUniqueTexts } from '@/utils/intelligenceTransform';

/**
 * View 4 — Consulting Storytelling Execution Flow:
 * Execution Overview -> MVP Scope -> GTM Launch Playbook -> Ranked Recommendations -> 7-30-90 Day Immediate Actions.
 */
export const ExecutionPlanView = ({ report }) => {
  const mvp = report?.mvp_recommendations;
  const gtm = report?.gtm_strategy;
  const exec = report?.strategic_decision?.executive_decision;
  const founder = report?.strategic_decision?.founder_intelligence;
  const confidence =
    exec?.verdict_confidence || report?.market_analysis?.evidence_confidence || 'Moderate';

  const mustHaveNames = Array.isArray(mvp?.must_have_features)
    ? mvp.must_have_features
        .slice(0, 2)
        .map((f) => (typeof f === 'object' ? f.name : String(f)))
        .filter(Boolean)
    : [];

  const gtmChannel =
    gtm?.customer_acquisition_channels?.[0]?.channel ||
    gtm?.beachhead_market?.statement ||
    'Direct founder-led beachhead outreach';

  const immediateFirstAction =
    exec?.immediate_next_actions?.[0] ||
    founder?.fastest_validation ||
    (mustHaveNames.length > 0
      ? `Build only core v1 loop (${mustHaveNames.join(', ')}) within ${mvp?.estimated_mvp_timeline || '6 weeks'}.`
      : 'Launch lean v1 pilot with 5 design partners.');

  // Deduplicate fallback recommendations relative to headline priorities
  const cleanFallbacks = dedupeUniqueTexts(report?.recommendations || [], 5);

  return (
    <div className="space-y-6 animate-panel-in">
      <SectionInsightFrame
        title="Execution & Go-To-Market Blueprint"
        executiveSummary={
          mvp?.core_value_proposition ||
          gtm?.executive_gtm_summary?.statement ||
          'Sequence lean MVP build strictly ahead of broad acquisition.'
        }
        keyInsights={dedupeUniqueTexts(
          [
            mustHaveNames.length > 0
              ? `Must-Have v1 Core: ${mustHaveNames.join(' + ')} (${mvp?.estimated_mvp_timeline || '6–8 weeks'}).`
              : '',
            `Primary Launch Wedge: ${gtmChannel}.`,
            gtm?.pricing_strategy?.model
              ? `Pricing Architecture: ${gtm.pricing_strategy.model}.`
              : '',
          ],
          3
        )}
        businessMeaning="Shipping only must-have capabilities lowers engineering burn while accelerating real buyer conversion signals."
        evidence={`Aligned with ${mvp?.must_have_features?.length || 0} v1 must-have features and ${gtm?.customer_acquisition_channels?.length || 0} launch channel(s).`}
        recommendedAction={immediateFirstAction}
        confidence={confidence}
      />

      <div id="report-mvp">
        <MVPSection mvp={mvp} />
      </div>

      <div id="report-gtm">
        <GoToMarketSection gtm={gtm} />
      </div>

      <div id="report-priority">
        <PriorityActionMatrix
          decisions={report?.strategic_decision?.prioritized_decisions}
          fallbackRecommendations={cleanFallbacks}
        />
      </div>

      <div id="report-roadmap">
        <ExecutionRoadmapTimeline report={report} />
      </div>

      <FounderNextStepCallout
        category="Reduce MVP Scope & Launch First Pilot"
        action={immediateFirstAction}
        steps={[
          founder?.lowest_cost_mvp || 'Exclude Won’t-Have enterprise features until initial pilot retention exceeds 40%.',
          gtm?.first_100_customers_strategy?.[0]?.execution_tactic || `Acquire initial design partners via ${gtmChannel}.`,
        ]}
      />
    </div>
  );
};

export default ExecutionPlanView;
