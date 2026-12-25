import React from 'react';
import {
  ExecutionRoadmapTimeline,
  PriorityActionMatrix,
} from '@/components/validator/StrategicVisuals';
import MVPSection from '@/components/validator/MVPSection';
import GoToMarketSection from '@/components/validator/GoToMarketSection';

/**
 * View 4 — Unified Execution Plan presented as a single progressive vertical flow
 * with ZERO hidden nested tablists:
 * 7-30-90 Roadmap -> Priority Actions -> MVP Scope & Stack -> Go-To-Market Playbook.
 */
export const ExecutionPlanView = ({ report }) => {
  return (
    <div className="space-y-6">
      <div id="report-roadmap">
        <ExecutionRoadmapTimeline report={report} />
      </div>

      <div id="report-priority">
        <PriorityActionMatrix
          decisions={report?.strategic_decision?.prioritized_decisions}
          fallbackRecommendations={report?.recommendations}
        />
      </div>

      <div id="report-mvp">
        <MVPSection mvp={report?.mvp_recommendations} />
      </div>

      <div id="report-gtm">
        <GoToMarketSection gtm={report?.gtm_strategy} />
      </div>
    </div>
  );
};

export default ExecutionPlanView;
